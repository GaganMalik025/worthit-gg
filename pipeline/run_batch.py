"""
WorthIt.gg - the overnight catalog batch (BUILD_PLAN 4.3)

Reads data/catalog.json and generates the titles on it, one worker per slot,
paced and budgeted so an unattended overnight run cannot overspend, cannot
starve live generation, and cannot lose its place.

IT DOES NOT REIMPLEMENT THE PIPELINE. Every title goes through
generate_one.generate(), which is the same code path live generation uses. That
is deliberate and it is what closes BUILD_PLAN 2.6: the QR-4 gate, the
artifact-removal-on-failure, and the quota charge are inherited rather than
copied, so there is no second ordering of the stages to keep in sync. A change
to the gate applies to both paths or to neither.

FOUR THINGS PROTECT AN UNATTENDED RUN
-------------------------------------
1. Budget stop. Before each title, live_quota.can_batch() is asked whether the
   worst case (EST_COST) still fits in the daily budget MINUS the live reserve.
   When it does not, the run stops cleanly with the remainder still on the
   manifest. Title counts are a guess; the counter is not.
2. Rate pacing. model_pacer enforces a shared per-minute ceiling across every
   worker process (see that module for why it cannot be in-process).
3. Resumability. A title with a verdict on disk is skipped. Below that,
   extraction responses are cached per exact prompt, so an interrupted title
   resumes from its finished cohorts at zero Gemini cost.
4. The measured segmentation gate, applied after the free ingest stage and
   before the first paid one - so a title whose real cohort structure cannot
   support a split costs nothing to reject.

Usage:
    .venv/bin/python pipeline/run_batch.py --dry-run
    .venv/bin/python pipeline/run_batch.py --limit 3          # the dry run
    .venv/bin/python pipeline/run_batch.py --night 1 --concurrency 2
"""

import argparse
import json
import os
import re
import signal
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import generate_one  # noqa: E402
import live_quota    # noqa: E402
import model_pacer   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "data/catalog.json"
STATE = ROOT / "data/batch_state.json"
VERDICTS = ROOT / "site/public/verdicts"

_lock = threading.Lock()


def load_state():
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except ValueError:
            pass
    return {"runs": [], "titles": {}}


def save_state(state):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False),
                     encoding="utf-8")


def record(state, appid, entry):
    with _lock:
        state["titles"][str(appid)] = entry
        save_state(state)


def pending(catalog, state, night, limit, skip_flash_tier=False, only=None):
    """Titles still to do, in manifest order.

    A title already generated is skipped rather than regenerated - the point of
    a resumed run is to cost nothing for work already paid for. Terminal
    non-success outcomes are also skipped: a title the segmentation gate
    rejected does not get re-litigated on every restart.
    """
    TERMINAL = {"ok", "thin_segmentation", "qr4_failed"}
    # Flash-tier titles are held back so they are generated ONCE, on flash, on
    # their scheduled day. Generating them on flash-lite today and re-synthesing
    # tomorrow would spend a call to produce a verdict we then overwrite.
    tier = generate_one.flash_tier_ids() if skip_flash_tier else set()
    out = []
    for row in catalog["titles"]:
        if night and row.get("night") != night:
            continue
        appid = row["appid"]
        if only is not None and appid not in only:
            continue
        if appid in tier:
            continue
        if (VERDICTS / ("%d.json" % appid)).exists():
            continue
        prev = state["titles"].get(str(appid))
        if prev and prev.get("outcome") in TERMINAL:
            continue
        out.append(row)
        if limit and len(out) >= limit:
            break
    return out


REFRESH_DIR = ROOT / "data/refresh"
# The eval baseline. Several committed tests pin these five pages' exact numbers
# (Kenshi's "based on 47 reviews"), and the July claims under data/ are what the
# eval harness reproduces. A refresh skips them unless asked by name.
SEED_APPIDS = {553850, 1091500, 233860, 413150, 1190460}
# A refresh that failed the safety gate is not retried every night; the old page
# stays up. thin_segmentation is not here because a refresh skips that gate
# (owner, 2026-11-16): the title is already published, and a fresh pool drifting
# just past the limit (Baldur's Gate 3, 60.9% veteran against 60%) would otherwise
# keep its unverified page for good.
REFRESH_TERMINAL = {"qr4_failed"}


def refresh_pending(state, limit, only=None, include_seeds=False, verdicts=None):
    """Published titles whose verdict predates the meaning check, oldest first.

    Selected on the verdict's own `claims_verified` marker (synthesize.assemble),
    so a refreshed title drops out by construction and a resumed run costs
    nothing for titles already done.
    """
    rows = []
    for p in sorted(Path(verdicts or VERDICTS).glob("*.json")):
        try:
            v = json.loads(p.read_text(encoding="utf-8"))
            appid = int(v["appid"])
        except (ValueError, KeyError, TypeError):
            continue
        if v.get("claims_verified"):
            continue
        if appid in SEED_APPIDS and not include_seeds:
            continue
        if only is not None and appid not in only:
            continue
        prev = state["titles"].get(str(appid)) or {}
        if prev.get("refresh") and prev.get("outcome") in REFRESH_TERMINAL:
            continue
        rows.append({"appid": appid, "title": v.get("game_name") or str(appid),
                     "class": "refresh", "_at": v.get("generated_at") or ""})
    rows.sort(key=lambda r: (r["_at"], r["appid"]))
    return rows[:limit] if limit else rows


# THE IN-FLIGHT RESERVATION (refresh night 4, 2026-11-21). generate() checks the
# ledger before it starts, but the ledger only counts calls already SENT. With two
# workers, a title could start on 16 calls left while the other title still had
# most of its calls to come; both finished, and the night spent 404 of 400
# (BACKLOG 2026-11-21). So a title now starts only if it AND every title already
# running can each still reach TITLE_RESERVE calls inside what is left.
#
# 18 is the most any title has ever cost: max model_calls over all 528 published
# records in data/batch_state.json on 2026-11-21, reached by 4 refresh titles. It
# is a measurement, not a ceiling. A title above 18 can still overshoot by its
# excess, and the true worst case is unbounded because the pacer charges every
# attempt, transient retries included. If a night records a title above 18, raise
# this to the new maximum.
TITLE_RESERVE = 18
_inflight_lock = threading.Lock()
_inflight = {}  # appid -> calls_for(appid) when it was admitted


def fits(left, inflight_spent, per_title=TITLE_RESERVE):
    """Can one more title start? `left` is batch headroom from the ledger;
    `inflight_spent` is what each running title has spent since it started."""
    owed = sum(max(0, per_title - s) for s in inflight_spent)
    return left - owed >= per_title


def admit(appid, reserve):
    """Reserve a slot for this title, or return the refusal detail."""
    with _inflight_lock:
        left = live_quota.batch_remaining(live_quota.load(), reserve)
        spent = [model_pacer.calls_for(a) - base for a, base in _inflight.items()]
        if not fits(left, spent):
            return {"remaining": left, "in_flight": len(spent),
                    "in_flight_spent": spent, "per_title": TITLE_RESERVE}
        _inflight[appid] = model_pacer.calls_for(appid)
        return None


def release(appid):
    with _inflight_lock:
        _inflight.pop(appid, None)


# A failed stage's error text, kept (owner, 2026-11-25). Night 5 lost 16 titles and
# the cause could not be proven, because generate() returned the stage's stderr and
# this function dropped it (BACKLOG 2026-11-25). data/batch_state.json is COMMITTED,
# so the text is redacted before it is stored or printed: every key-shaped token, and
# the exact value of every KEY/TOKEN/SECRET in .env and the environment.
STDERR_KEEP = 1500
_KEY_SHAPES = re.compile(r"AQ\.[A-Za-z0-9_\-]{8,}|AIza[0-9A-Za-z_\-]{20,}")


def _secrets():
    pairs = list(generate_one._dotenv().items()) + list(os.environ.items())
    return [v for k, v in pairs
            if v and len(v) >= 8 and any(w in k.upper() for w in ("KEY", "TOKEN", "SECRET"))]


def redact(text, secrets=None):
    for value in (_secrets() if secrets is None else secrets):
        text = text.replace(value, "[REDACTED]")
    return _KEY_SHAPES.sub("[REDACTED]", text)


def last_error_line(stderr):
    lines = [ln.strip() for ln in (stderr or "").splitlines() if ln.strip()]
    return lines[-1] if lines else ""


_REJECTED = re.compile(r"^attempt \d+ rejected:\s*(.*)$")


def failure_reason(stderr, stdout):
    """The one line the batch log shows for a failed stage.

    stderr wins when it has anything - a traceback's last line is the cause.
    Otherwise the stage failed ON PURPOSE and said why on stdout: synthesize
    exits 1 with an empty stderr after its checks reject every attempt, and
    prints the reasons as "attempt N rejected:" followed by "! reason" lines.
    The LAST attempt's reasons are the ones that ended the title. Rivals of
    Aether's failure (2026-12-13) printed nothing here before this existed."""
    line = last_error_line(stderr)
    if line:
        return line
    lines = [ln.strip() for ln in (stdout or "").splitlines() if ln.strip()]
    starts = [i for i, ln in enumerate(lines) if _REJECTED.match(ln)]
    if starts:
        i = starts[-1]
        inline = _REJECTED.match(lines[i]).group(1).strip()
        if inline:
            return inline
        reasons = []
        for ln in lines[i + 1:]:
            if not ln.startswith("!"):
                break
            reasons.append(ln[1:].strip())
        if reasons:
            return "; ".join(reasons)
    for ln in reversed(lines):
        if "REFUSED" in ln or "FAILED" in ln:
            return ln
    return lines[-1] if lines else ""


def run_title(row, state, args):
    appid, title = row["appid"], row["title"]
    t0 = time.time()
    refresh = getattr(args, "refresh", False)
    workdir = REFRESH_DIR / str(appid) if refresh else None
    refusal = admit(appid, args.reserve)
    if refusal is not None:
        # Same contract as a refusal inside generate(): nothing ran, nothing was
        # spent, nothing is recorded.
        return {"title": title, "outcome": "batch_budget_reserved",
                "published": False, "model_calls": 0, "refused": True,
                "detail": refusal}
    try:
        published, result = generate_one.generate(
            appid, reserve=args.reserve, quiet=True,
            ledger="batch", segmentation_gate=not args.no_gate and not refresh,
            workdir=workdir)
    finally:
        release(appid)
    if refresh and published:
        # Keep the fresh raw/filtered/claims for audit; the page and response
        # caches are the bulk and are never read again once the title is done.
        import shutil
        shutil.rmtree(workdir / "data/cache", ignore_errors=True)
    entry = {
        "title": title,
        "outcome": result.get("outcome"),
        "published": published,
        "model_calls": result.get("model_calls", 0),
        "seconds": round(time.time() - t0, 1),
        "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    for key in ("reason", "structure", "stage", "detail"):
        if key in result:
            entry[key] = result[key]
    if result.get("stderr"):
        entry["stderr"] = redact(result["stderr"])[-STDERR_KEEP:]
    # A failed stage's stdout too, under the same redaction (2026-12-13): a stage
    # that rejects its own output says why on stdout, not stderr.
    if result.get("stdout"):
        entry["stdout"] = redact(result["stdout"])[-STDERR_KEEP:]
    if refresh:
        # make_audit_sample.py scopes a night by `at` and `published`, so a
        # refreshed title joins that night's audit like any new one
        entry["refresh"] = True
    if result.get("refused"):
        # Refused at the budget check: nothing ran, nothing was spent. Recording
        # it would overwrite the title's real history - refresh night 1 did that
        # to 518 published titles (BACKLOG 2026-11-16). Counted, never recorded.
        entry["refused"] = True
        return entry
    record(state, appid, entry)

    mark = {"ok": "ok  ", "thin_segmentation": "thin", "qr4_failed": "QR4!",
            "stage_failed": "FAIL"}.get(result.get("outcome"), "----")
    print("  [%s] %-38s %5.0fs  %2d calls  %s"
          % (mark, title[:38], entry["seconds"], entry["model_calls"],
             entry.get("reason", "")[:44]), flush=True)
    if entry.get("stderr") or entry.get("stdout"):
        # Both inputs are the REDACTED entry fields, never the raw result.
        why = failure_reason(entry.get("stderr"), entry.get("stdout"))
        if why:
            print("         %s: %s" % (entry.get("stage"), why[:200]), flush=True)
    return entry


def main():
    ap = argparse.ArgumentParser(description="Overnight catalog batch")
    ap.add_argument("--night", type=int, default=0, help="1, 2, or 0 for all")
    ap.add_argument("--limit", type=int, default=0, help="stop after N titles")
    ap.add_argument("--concurrency", type=int, default=2)
    ap.add_argument("--reserve", type=int, default=live_quota.LIVE_RESERVE)
    ap.add_argument("--appids", default=None,
                    help="restrict the run to these appids (comma/space list "
                         "or a file path). Keeps every guard - budget stop, "
                         "pacer, state, interrupt - unlike looping by hand.")
    ap.add_argument("--skip-flash-tier", action="store_true",
                    help="hold back titles scheduled for a flash day")
    ap.add_argument("--no-gate", action="store_true",
                    help="disable the measured segmentation gate")
    ap.add_argument("--dry-run", action="store_true",
                    help="show what would run, spend nothing")
    ap.add_argument("--refresh", action="store_true",
                    help="regenerate PUBLISHED titles whose verdict predates the "
                         "meaning check, from fresh reviews, each in its own work "
                         "dir under data/refresh/. The live page is replaced only "
                         "by a candidate that passes QR-4. Seeds are skipped.")
    ap.add_argument("--include-seeds", action="store_true",
                    help="with --refresh: also refresh the 5 seed games")
    ap.add_argument("--skip-remote-check", action="store_true",
                    help="start even if the live ledger cannot be read. "
                         "Runs on local live_used, which may OVERSTATE batch "
                         "headroom - deliberate escape hatch, not a default")
    args = ap.parse_args()

    if not CATALOG.exists():
        sys.exit("no data/catalog.json - run pipeline/build_catalog.py first")
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    state = load_state()
    only = None
    if args.appids:
        raw = Path(args.appids).read_text() if Path(args.appids).exists() \
            else args.appids
        only = {int(x) for x in raw.replace(",", " ").split() if x.strip().isdigit()}
        print("restricted to %d appids" % len(only))
    if args.refresh:
        todo = refresh_pending(state, args.limit, only, args.include_seeds)
    else:
        todo = pending(catalog, state, args.night, args.limit,
                       args.skip_flash_tier, only)

    q = live_quota.load()

    # Read the live ledger ONCE, before anything is spent. batch_remaining()
    # charges live spend against batch headroom but reads a local live_used the
    # live path never writes, so without this the batch can believe headroom it
    # does not have. Read-only and one-directional on purpose: batch spend never
    # needs to reach LIVE_QUOTA, because can_generate() walls the reserve off
    # from batch_used entirely.
    try:
        remote_live, detail = live_quota.fetch_remote_live_used()
    except live_quota.RemoteQuotaUnavailable as exc:
        if not args.skip_remote_check:
            sys.exit(
                "REFUSING TO START: could not read the live ledger (%s).\n"
                "  Live spend counts against batch headroom, so proceeding on\n"
                "  local numbers alone would assume live_used=0 - the one\n"
                "  direction that is unsafe. Fix `gh auth`/network, or pass\n"
                "  --skip-remote-check to run on local numbers deliberately."
                % exc)
        print("!! remote live ledger UNREAD (%s)" % exc)
        print("!! --skip-remote-check: proceeding on local live_used=%d, which "
              "may overstate headroom" % q.get("live_used", 0))
    else:
        before = q.get("live_used", 0)
        # PERSIST it, do not just merge in memory. The per-title stop below
        # calls can_batch(live_quota.load(), ...) - a fresh read of the file on
        # every iteration - so an in-memory merge would reach this banner and
        # leave the actual stop condition unprotected. Written once, before any
        # worker starts, through the same locked path charges use.
        q = live_quota.sync_live_used(remote_live)
        print("live ledger: remote live_used=%d (%s), local=%d -> using %d "
              "(persisted, so the per-title stop sees it too)"
              % (remote_live, detail.get("note", "same quota day"),
                 before, q.get("live_used", 0)))

    budget = live_quota.batch_remaining(q, args.reserve)
    print("catalog %s | night %s | %d titles pending%s"
          % (catalog["generated_at"], args.night or "all", len(todo),
             " (REFRESH: published titles, fresh reviews)" if args.refresh else ""))
    print("batch budget %d of %d remaining (live reserve %d untouched, "
          "live used %d today)"
          % (budget, live_quota.batch_budget(args.reserve), args.reserve,
             q.get("live_used", 0)))
    print("pacer %s" % json.dumps(model_pacer.status()))
    print("worst-case fit: %d titles at %d calls each"
          % (budget // live_quota.EST_COST, live_quota.EST_COST))

    if args.dry_run:
        for row in todo[:20]:
            print("  would run  %-9d %-42s (%s)"
                  % (row["appid"], row["title"][:42], row["class"]))
        if len(todo) > 20:
            print("  ... and %d more" % (len(todo) - 20))
        print("\n(dry run - nothing spent)")
        return

    state["runs"].append({
        "started": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "night": args.night, "pending": len(todo),
        "concurrency": args.concurrency, "refresh": bool(args.refresh)})
    save_state(state)

    t0, done, stopped = time.time(), [], None

    # SIGINT must actually stop this. It did not: every future was submitted up
    # front, and `with ThreadPoolExecutor(...)` calls shutdown(wait=True) on the
    # way out, so KeyboardInterrupt landed in the main thread and the pool then
    # calmly drained all 131 queued titles anyway. Stopping the run took SIGTERM.
    #
    # Now a handler sets a flag, queued futures are cancelled, and only the
    # titles already in flight are allowed to finish - which is what keeps state
    # consistent, because run_title records each title AFTER its verdict is
    # written. Cancelling a queued title loses nothing; killing an in-flight one
    # mid-write is what we are avoiding.
    interrupted = {"flag": False}

    def _on_interrupt(signum, _frame):
        if interrupted["flag"]:                     # second Ctrl-C: give up now
            print("\nsecond interrupt - exiting immediately", flush=True)
            raise KeyboardInterrupt
        interrupted["flag"] = True
        print("\ninterrupt received: cancelling queued titles. Titles already "
              "running will finish and record, then this exits.", flush=True)

    prev_handler = signal.signal(signal.SIGINT, _on_interrupt)
    pool = ThreadPoolExecutor(max_workers=args.concurrency)
    try:
        futures = []
        for row in todo:
            if interrupted["flag"]:
                stopped = ("interrupted", {"submitted": len(futures)})
                break
            allowed, reason, detail = live_quota.can_batch(
                live_quota.load(), reserve=args.reserve)
            if not allowed:
                stopped = (reason, detail)
                print("\nBUDGET STOP: %s\n  %s" % (reason, json.dumps(detail)))
                break
            futures.append(pool.submit(run_title, row, state, args))
        for f in futures:
            if interrupted["flag"]:
                break
            try:
                done.append(f.result())
            except Exception as exc:  # noqa: BLE001 - one title must not end the run
                print("  [ERR ] %s" % exc, flush=True)
        if interrupted["flag"]:
            # cancel what has not started; wait only for the in-flight titles
            pool.shutdown(wait=True, cancel_futures=True)
            # Collect ONLY futures not already collected above. Extending with
            # every finished future re-added the ones the loop had already
            # appended, so an interrupted run reported more titles attempted
            # than exist and more calls than the day had - 112 titles and 614
            # calls against 104 titles and 506 requests.
            already = len(done)
            remaining = [f for f in futures[already:]
                         if f.done() and not f.cancelled() and not f.exception()]
            done.extend(f.result() for f in remaining)
            if stopped is None:
                stopped = ("interrupted", {"submitted": len(futures)})
            print("stopped: %d titles recorded, %d cancelled before starting"
                  % (len(done), sum(1 for f in futures if f.cancelled())))
        else:
            pool.shutdown(wait=True)
    finally:
        signal.signal(signal.SIGINT, prev_handler)

    wall = time.time() - t0
    refused = sum(1 for d in done if d.get("refused"))
    done = [d for d in done if not d.get("refused")]
    if refused:
        print("\n%d titles queued past the budget were refused before starting "
              "(0 calls, not recorded); they stay pending" % refused)
    ok = sum(1 for d in done if d["published"])
    calls = sum(d["model_calls"] for d in done)
    by = {}
    for d in done:
        by[d["outcome"]] = by.get(d["outcome"], 0) + 1

    print("\n%d attempted in %.1f min: %s" % (len(done), wall / 60, json.dumps(by)))
    print("  published     : %d" % ok)
    print("  model calls   : %d (mean %.1f per attempted title)"
          % (calls, calls / max(1, len(done))))
    print("  wall clock    : %.1fs mean per title" % (wall / max(1, len(done))))
    if done:
        rate = calls / (wall / 60) if wall else 0
        print("  effective rate: %.1f requests/min" % rate)
    q = live_quota.load()
    print("  batch budget  : %d of %d left, live reserve %d untouched"
          % (live_quota.batch_remaining(q, args.reserve),
             live_quota.batch_budget(args.reserve), args.reserve))
    if stopped:
        print("\nremaining titles stay on the manifest; rerun to continue")
    sys.exit(1 if any(d["outcome"] == "stage_failed" for d in done) else 0)


if __name__ == "__main__":
    main()
