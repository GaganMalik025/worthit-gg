"""Break-then-confirm for the fit-list change of 2026-12-13 (owner).

The change: synthesize.py drops its two-clause floor (FIT_MIN 2 -> 0) but still
rejects a list that is ABSENT; the site renders both fit boxes whenever the
artifact carried both lists, and an empty list shows a fixed line
(FIT_EMPTY). Each mutation below undoes one piece of that, and the named tests
must fail - by name, not by count.

Verdicts per mutation:
  CAUGHT            the suite ran and exactly the expected tests failed (a
                    superset is reported as CAUGHT+EXTRA, with the extras named)
  MISSED            the suite ran, and an expected test still passed
  SUITE DID NOT RUN no summary line / no JSON report - a broken mutation, not a
                    passing guard (AGENTS.md "Verify the verifier")
Every file is restored from its pre-run bytes after each mutation, children run
with PYTHONDONTWRITEBYTECODE=1 and pipeline/__pycache__ is cleared, and the
ledger, pacer and batch-state files are hashed before and after the campaign.

    .venv/bin/python evals/mutate_fit_lists_2026-12-13.py > evals/mutate-fit-lists-2026-12-13.txt

Executes the whole campaign on ANY invocation (no flags).
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
SYN = ROOT / "pipeline/synthesize.py"
PAGE = SITE / "components/VerdictPage.tsx"
LIB = SITE / "lib/verdict.ts"
RENDER_TEST = "lib/__tests__/verdict-render.contract.test.tsx"
REAL_STATE = [ROOT / "data/live_quota.json", ROOT / "data/model_pacer.json",
              ROOT / "data/batch_state.json"]

PY_FIT = ["%s with %s is accepted" % (f, n) for f in ("for_you_if", "not_for_you_if")
          for n in ("zero clauses", "one clause")]
PY_EMPTY = ["a %s may ship with both lists empty" % w for w in ("Buy", "Wait", "Skip")]
PY_ABSENT = ["%s %s is rejected" % (f, how) for f in ("for_you_if", "not_for_you_if")
             for how in ("missing entirely", "as null")]
T_NOT = "an empty not_for_you_if keeps its box and states the absence"
T_FOR = "an empty for_you_if keeps its box and states the absence"
T_BOTH = "both lists empty: both boxes, both lines"
T_LEGACY = "a pre-split verdict renders identically on both paths"
T_COPY = "the empty-list copy carries no exclamation mark and no prevalence word"

MUTATIONS = [
    ("p1 floor restored (FIT_MIN 0 -> 2)", "py", SYN,
     "FIT_MIN, FIT_MAX = 0, 4", "FIT_MIN, FIT_MAX = 2, 4", PY_FIT + PY_EMPTY),
    ("p2 absent list no longer rejected", "py", SYN,
     'failures.append("missing_fit_list:%s" % field)', "pass", PY_ABSENT),
    ("s1 empty box renders no line", "ts", PAGE,
     '<p className="fit-empty">{FIT_EMPTY[kind]}</p>', "null", [T_NOT, T_FOR, T_BOTH]),
    ("s2 has_fit_lists always true (legacy pages state an absence)", "ts", LIB,
     "Array.isArray(block.for_you_if) && Array.isArray(block.not_for_you_if)", "true",
     [T_LEGACY]),
    ("s3 grid gated on clause count again", "ts", PAGE,
     "const fit = v.verdict.has_fit_lists;",
     "const fit = v.verdict.for_you_if.length || v.verdict.not_for_you_if.length;",
     [T_BOTH]),
    ("s4 empty lines swapped between boxes", "ts", PAGE,
     "{FIT_EMPTY[kind]}", '{FIT_EMPTY[kind === "yes" ? "no" : "yes"]}', [T_NOT, T_FOR]),
    ("s5 the original copy, with its exclamation mark", "ts", PAGE,
     'no: "No complaints that held up to checking"', 'no: "No complaints here!"', [T_COPY]),
    # The approved rewording that the real guard rejects. The site test's own
    # regex cannot see it - that is why the guard check lives in the py suite.
    ("s6 the 'Nobody we checked' line restored", "py", PAGE,
     'yes: "Nothing that held up to checking says who this suits"',
     'yes: "Nobody we checked named who this suits"', ["FIT_EMPTY.yes passes the guard"]),
]


def run_py():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([str(ROOT / ".venv/bin/python"), "pipeline/test_batch_guards.py"],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
    out = p.stdout
    # The summary line proves the suite ran to the end. Failing names come from
    # the per-check "  <name>  FAIL" lines: the FAILURES block appends each
    # check's detail to its name (check() in test_batch_guards.py), so matching
    # names against that block silently misses every check that carries one -
    # which is exactly how the first run of this driver reported p1 as MISSED.
    if "all guard tests passed" in out:
        return set(), out
    if not re.search(r"\n\d+ FAILURES:\n", out):
        return None, out
    return {m.group(1).strip() for m in re.finditer(r"^  (.+?)\s+FAIL$", out, re.M)}, out


def run_ts():
    rep = Path(tempfile.mkdtemp()) / "r.json"
    p = subprocess.run(["npx", "vitest", "run", RENDER_TEST, "--reporter=json",
                        "--outputFile=%s" % rep], cwd=SITE, capture_output=True,
                       text=True, timeout=600)
    if not rep.exists():
        return None, p.stdout + p.stderr
    data = json.loads(rep.read_text())
    shutil.rmtree(rep.parent, ignore_errors=True)
    if not data.get("numTotalTests"):
        return None, "json report with no tests"
    failed = {a["title"] for f in data["testResults"] for a in f["assertionResults"]
              if a["status"] != "passed"}
    return failed, "%d tests, %d failed" % (data["numTotalTests"], data["numFailedTests"])


def digest():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
            for p in REAL_STATE}


state0 = digest()
originals = {p: p.read_bytes() for p in {m[2] for m in MUTATIONS}}
rows, bad = [], 0
print("fit-list mutation campaign, 2026-12-13\n")

print("control (no mutation):")
for kind, runner in (("py", run_py), ("ts", run_ts)):
    failed, detail = runner()
    ok = failed == set()
    bad += not ok
    print("  %s suite: %s%s" % (kind, "PASS" if ok else
                                "SUITE DID NOT RUN" if failed is None else "FAILED",
                                "" if ok else "  %s" % (sorted(failed) if failed else detail[-400:])))

for name, kind, path, old, new, expected in MUTATIONS:
    src = originals[path].decode("utf-8")
    if src.count(old) != 1:
        print("\n%s\n  MUTATION NOT APPLIED: anchor found %d times" % (name, src.count(old)))
        bad += 1
        continue
    try:
        path.write_text(src.replace(old, new), encoding="utf-8")
        shutil.rmtree(ROOT / "pipeline/__pycache__", ignore_errors=True)
        failed, detail = (run_py if kind == "py" else run_ts)()
    finally:
        path.write_bytes(originals[path])
        shutil.rmtree(ROOT / "pipeline/__pycache__", ignore_errors=True)
    if failed is None:
        verdict = "SUITE DID NOT RUN"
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
print("\nRESULT: %s" % ("every mutation CAUGHT, controls PASS" if not bad
                        else "%d problem(s) - see above" % bad))
sys.exit(1 if bad else 0)
