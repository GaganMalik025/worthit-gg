"""Replay a title's cached synthesis answers through synthesize's own checks.

Written 2026-12-13 for Rivals of Aether (383980), which ended `stage_failed` at
the verdict stage on refresh night 14 with an EMPTY error: generate_one keeps a
failed stage's stderr and drops its stdout, and synthesize prints its rejection
reasons to stdout. The three answers the model gave are still cached in the
title's refresh workdir, so the rejections can be re-derived with no request.

How: copy data/refresh/<appid>/ to a temp dir and run synthesize.synthesize_one
there, exactly as the batch did (cwd = workdir). Two seams are patched:
  * synthesize.call_model returns the cached answers in the order they were
    written (attempt 0, 1, 2); it never touches the network, and the client is
    None, so a real call would raise instead of spending.
  * synthesize.cache_path points into the temp dir, so attempt 0 reaches the
    stub too and nothing in the repo's caches is read or written.
The ledger and pacer files are hashed before and after; any change is restored
and reported, and the run exits 2.

    PYTHONDONTWRITEBYTECODE=1 .venv/bin/python evals/replay_synthesis_rejections_2026-12-13.py 383980 \
        > evals/replay-synthesis-383980-2026-12-13.txt
"""
import argparse, hashlib, json, os, shutil, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
ap.add_argument("appid")
appid = ap.parse_args().appid

GUARDED = [ROOT / "data/live_quota.json", ROOT / "data/model_pacer.json"]
before = {p: (p.read_bytes() if p.exists() else None) for p in GUARDED}

src = ROOT / "data/refresh" / appid
cached = sorted((src / "data/cache/extract" / appid).glob("synthesis_*.json"),
                key=lambda p: p.stat().st_mtime)
texts = [json.loads(p.read_text(encoding="utf-8"))["text"] for p in cached]
print("cached synthesis answers, in write order:")
for p in cached:
    print("  %s  %s" % (time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(p.stat().st_mtime)), p.name))

tmp = Path(tempfile.mkdtemp(prefix="replay-%s-" % appid))
work = tmp / "work"
shutil.copytree(src, work)
os.chdir(work)

import synthesize  # noqa: E402  (imported after chdir, as the batch's subprocess is)

served = []


def fake_call_model(client, model, system, prompt, **kw):
    if client is not None:
        raise SystemExit("replay refuses a real client")
    i = len(served)
    if i >= len(texts):
        raise SystemExit("asked for attempt %d; only %d answers are cached" % (i, len(texts)))
    served.append(model)
    return texts[i]


synthesize.call_model = fake_call_model
synthesize.response_text = lambda resp: (resp, None)
synthesize.cache_path = lambda *a, **k: tmp / "nocache" / ("%s.json" % hashlib.sha256(
    repr((a, sorted(k.items()))).encode()).hexdigest()[:16])
time.sleep = lambda s: None

args = argparse.Namespace(
    model=None, model_override=None, force_lite=False, flash_day=None,
    flash_fallback=False, retries=2, allow_unverified=False, force=False,
    dry_run=False, show_prompt=False,
    claims=str(work / "data/claims"), filtered=str(work / "data/filtered"),
    out=str(tmp / "out"))

result = synthesize.synthesize_one(None, args, appid)
print("\nanswers served: %d of %d cached (model %s)" % (len(served), len(texts),
                                                        ",".join(sorted(set(served)))))
print("RESULT: %s" % ("verdict assembled - the cached answers PASS today's checks"
                      if result else "no verdict - every cached answer rejected"))

changed = []
for p, b in before.items():
    now = p.read_bytes() if p.exists() else None
    if now != b:
        changed.append(p.name)
        if b is None:
            p.unlink()
        else:
            p.write_bytes(b)
shutil.rmtree(tmp, ignore_errors=True)
if changed:
    print("GUARD: replay changed %s - restored" % ", ".join(changed))
    sys.exit(2)
print("guard: live_quota.json and model_pacer.json unchanged")
