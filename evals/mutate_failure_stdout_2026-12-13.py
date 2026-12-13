"""Break-then-confirm for keeping a failed stage's stdout (2026-12-13).

The change: generate_one.generate() returns a failed stage's stdout tail beside its
stderr; run_batch.run_title() stores it redacted as `stdout` in the title's record,
and the log line under FAIL falls back to run_batch.failure_reason() - the LAST
attempt's "! reason" lines - when stderr is empty. Each mutation undoes one piece,
and the named checks in pipeline/test_refresh.py must fail, by name.

Verdicts per mutation: CAUGHT (exactly the expected checks failed), CAUGHT+EXTRA
(a superset, extras named), MISSED (an expected check still passed), SUITE DID NOT
RUN (no summary line - a broken mutation, not a passing guard).
Failing names are read from the per-check "<name>  FAIL" lines, never from the
FAILURES block, which appends each check's detail to its name (the parser bug in
the first run of evals/mutate_fit_lists_2026-12-13.py).

Files are restored from their pre-run bytes after each mutation; children run with
PYTHONDONTWRITEBYTECODE=1 and pipeline/__pycache__ is cleared; the ledger, pacer and
batch-state files are hashed before and after.

    .venv/bin/python evals/mutate_failure_stdout_2026-12-13.py > evals/mutate-failure-stdout-2026-12-13.txt

Executes the whole campaign on ANY invocation (no flags).
"""
import hashlib, os, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "pipeline/generate_one.py"
RB = ROOT / "pipeline/run_batch.py"
REAL_STATE = [ROOT / "data/live_quota.json", ROOT / "data/model_pacer.json",
              ROOT / "data/batch_state.json"]

MUTATIONS = [
    ("m1 generate() drops the stdout", GEN,
     '"stdout": (proc.stdout or "")[-1500:], ', "",
     ["generate() returns the failed stage's stdout", "trimmed to its tail"]),
    ("m2 run_title does not store the stdout", RB,
     'entry["stdout"] = redact(result["stdout"])[-STDERR_KEEP:]', "pass",
     ["a stdout-only failure keeps its reasons in the record",
      "with a key-shaped string redacted",
      "the log line shows the stage and the last attempt's reason", "the planted reason is in the log line, redacted"]),
    ("m3 stdout stored unredacted", RB,
     'entry["stdout"] = redact(result["stdout"])[-STDERR_KEEP:]',
     'entry["stdout"] = result["stdout"][-STDERR_KEEP:]',
     ["with a key-shaped string redacted", "and an exact .env secret redacted",
      "and never carries the key or the secret", "the saved state file carries neither",
      "the planted reason is in the log line, redacted"]),
    ("m4 log line reads stderr only (the old behaviour)", RB,
     'why = failure_reason(entry.get("stderr"), entry.get("stdout"))',
     'why = last_error_line(entry.get("stderr"))',
     ["the log line shows the stage and the last attempt's reason", "the planted reason is in the log line, redacted"]),
    ("m5 the FIRST attempt's reasons instead of the last", RB,
     "        i = starts[-1]\n", "        i = starts[0]\n",
     ["an empty stderr falls through to the LAST attempt's reasons",
      "the log line shows the stage and the last attempt's reason", "the planted reason is in the log line, redacted"]),
    ("m6 stderr no longer wins", RB,
     "    line = last_error_line(stderr)\n    if line:\n        return line\n",
     "    line = last_error_line(stderr)\n    if False:\n        return line\n",
     # the 2026-11-25 stderr-only case fails too: with stderr ignored and no stdout,
     # its log line is blank - a real catch, listed rather than tolerated as extra
     ["stderr's last line wins when present", "with both, the log line reads stderr",
      "the log line shows the stage and the error"]),
    ("m7 log line built from the raw, unredacted result", RB,
     'why = failure_reason(entry.get("stderr"), entry.get("stdout"))',
     'why = failure_reason(result.get("stderr"), result.get("stdout"))',
     ["and never carries the key or the secret", "the planted reason is in the log line, redacted"]),
]


def run_suite():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([str(ROOT / ".venv/bin/python"), "pipeline/test_refresh.py"],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
    out = p.stdout
    if "all refresh tests passed" in out:
        return set(), out
    if not re.search(r"\n\d+ FAILURES:\n", out):
        return None, out + p.stderr
    return {m.group(1).strip() for m in re.finditer(r"^  (.+?)\s+FAIL$", out, re.M)}, out


def digest():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
            for p in REAL_STATE}


state0 = digest()
originals = {p: p.read_bytes() for p in {m[1] for m in MUTATIONS}}
bad = 0
print("failed-stage stdout mutation campaign, 2026-12-13\n")
failed, detail = run_suite()
ok = failed == set()
bad += not ok
print("control (no mutation): %s" % ("PASS" if ok else
      "SUITE DID NOT RUN\n%s" % detail[-600:] if failed is None else "FAILED %s" % sorted(failed)))

for name, path, old, new, expected in MUTATIONS:
    src = originals[path].decode("utf-8")
    if src.count(old) != 1:
        print("\n%s\n  MUTATION NOT APPLIED: anchor found %d times" % (name, src.count(old)))
        bad += 1
        continue
    try:
        path.write_text(src.replace(old, new), encoding="utf-8")
        shutil.rmtree(ROOT / "pipeline/__pycache__", ignore_errors=True)
        failed, detail = run_suite()
    finally:
        path.write_bytes(originals[path])
        shutil.rmtree(ROOT / "pipeline/__pycache__", ignore_errors=True)
    if failed is None:
        verdict = "SUITE DID NOT RUN\n  %s" % detail[-400:].replace("\n", "\n  ")
    else:
        missed = [t for t in expected if t not in failed]
        extra = sorted(failed - set(expected))
        verdict = ("MISSED %s" % missed if missed else
                   "CAUGHT+EXTRA %s" % extra if extra else "CAUGHT")
    bad += not verdict.startswith("CAUGHT")
    print("\n%s\n  expected to fail: %s\n  -> %s" % (name, expected, verdict))

restored = all(p.read_bytes() == b for p, b in originals.items())
state_same = digest() == state0
print("\nfiles restored byte-exact: %s" % restored)
print("ledger / pacer / batch_state unchanged: %s" % state_same)
bad += (not restored) + (not state_same)
print("\nRESULT: %s" % ("every mutation CAUGHT, control PASS" if not bad
                        else "%d problem(s) - see above" % bad))
sys.exit(1 if bad else 0)
