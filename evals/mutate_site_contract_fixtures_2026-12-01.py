"""
Break-then-confirm for the two site contract tests repaired on 2026-12-01
(BACKLOG 2026-12-01: site CI red since 920d460, the tests pinned refreshed verdicts).

  citation-hours.contract.test.tsx     now reads a frozen Arma 3 fixture
  one-reviewer-points.contract.test.tsx now lists the five seeds only

Each mutation edits ONE real file, must apply exactly once, and must fail a NAMED
test. A vitest run that prints no "Tests" summary line is SUITE DID NOT RUN, never
caught. Offline: vitest only, the two files above.

    .venv/bin/python -B evals/mutate_site_contract_fixtures_2026-12-01.py --run

STATE-CHANGING WHILE RUNNING: it edits the files below in place and restores each by
sha after every case. Without --run it prints this and exits 2.
Output: evals/mutate-site-contract-fixtures-2026-12-01.txt, one log per case in
evals/mutation-logs/sf*.log.
"""

import hashlib
import re
import subprocess
import sys
from pathlib import Path

if "--run" not in sys.argv[1:]:
    print(__doc__)
    sys.exit(2)

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
LOGS = ROOT / "evals/mutation-logs"
OUT = ROOT / "evals/mutate-site-contract-fixtures-2026-12-01.txt"
TESTS = ["lib/__tests__/citation-hours.contract.test.tsx",
         "lib/__tests__/one-reviewer-points.contract.test.tsx"]
SUMMARY = re.compile(r"^\s*Tests\s+.*\(\d+\)\s*$", re.M)

CH = "site/lib/__tests__/citation-hours.contract.test.tsx"
OR = "site/lib/__tests__/one-reviewer-points.contract.test.tsx"
VT = "site/lib/verdict.ts"
VP = "site/components/VerdictPage.tsx"

CASES = [
    ("sf02", "citationHours loses the upper-bound clamp (118 min shows 2.0)", VT,
     [("  if (hi !== null && shown * 60 >= hi) {\n", "  if (false) {\n")],
     "the real Arma 3 citation the BACKLOG entry names renders as 1.9"),
    ("sf03", "the test reads the live Arma 3 page again, not the fixture", CH,
     [('path.join(__dirname, "fixtures/107410-arma3-2026-08.json")',
       'path.join(__dirname, "../../public/verdicts/107410.json")')],
     "the real Arma 3 citation the BACKLOG entry names renders as 1.9"),
    ("sf04", "DOOM 2016 (379720) back on the no-points list", OR,
     [("const FIXTURES = [233860, 1091500, 413150, 553850, 1190460];",
       "const FIXTURES = [233860, 1091500, 379720, 413150, 553850, 1190460];")],
     "appid 379720: a verdict without points renders no section"),
    ("sf05", "the one-reviewer section renders with no points", VP,
     [("  if (!groups.length) return null;\n", "")],
     "appid 233860: a verdict without points renders no section"),
]


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()[:12]


def run_suite():
    p = subprocess.run(["npx", "vitest", "run", *TESTS], cwd=str(SITE),
                       capture_output=True, text=True, timeout=300)
    return p.returncode, re.sub(r"\x1b\[[0-9;]*m", "", p.stdout + p.stderr)


results, lines = [], []


def record(tag, desc, verdict, detail):
    results.append((tag, verdict))
    (LOGS / ("%s.log" % tag)).write_text("%s\n%s\n\n%s\n%s\n" % (tag, desc, verdict, detail),
                                         encoding="utf-8")
    line = "  %-5s %-16s %s" % (tag, verdict, desc)
    lines.append(line)
    print(line, flush=True)


LOGS.mkdir(parents=True, exist_ok=True)
files = sorted({c[2] for c in CASES})
before = {f: sha(f) for f in files}

rc, out = run_suite()
m = SUMMARY.search(out)
record("sf01", "CONTROL: the two files green, unmutated",
       "PASS" if rc == 0 and m and "failed" not in m.group(0) else "CONTROL FAILED",
       (m.group(0) if m else "no summary") + "\n" + out[-600:])

for tag, desc, rel, edits, expect in CASES:
    target = ROOT / rel
    original = target.read_bytes()
    text = original.decode("utf-8")
    bad = [old for old, _ in edits if text.count(old) != 1]
    if bad:
        record(tag, desc, "MUTATION DID NOT APPLY",
               "\n".join("%d occurrences of %r" % (text.count(o), o[:80]) for o in bad))
        continue
    mutated = text
    for old, new in edits:
        mutated = mutated.replace(old, new)
    try:
        target.write_text(mutated, encoding="utf-8")
        rc, out = run_suite()
    finally:
        target.write_bytes(original)
    m = SUMMARY.search(out)
    failed = [ln.strip() for ln in out.splitlines() if ln.strip().startswith(("×", "FAIL"))]
    named = [ln for ln in failed if expect in ln]
    if not m:
        verdict = "SUITE DID NOT RUN"
    elif rc == 0:
        verdict = "NOTHING FAILED"
    elif named:
        verdict = "CAUGHT+NAMED"
    else:
        verdict = "RED, WRONG NAME"
    record(tag, desc, verdict, "file: %s\nexpected: %s\nsummary: %s\n%s\n%s"
           % (rel, expect, m.group(0).strip() if m else None, "\n".join(failed[:12]),
              out[-800:] if not named else ""))

restored = {f: sha(f) == before[f] for f in files}
summary = ["", "restored byte-identical:"] + [
    "  %-55s %s (%s)" % (f, restored[f], before[f]) for f in files]
bad = [t for t, v in results if v not in ("PASS", "CAUGHT+NAMED")]
summary.append("%d/%d as expected%s" % (len(results) - len(bad), len(results),
                                         ("; NOT: %s" % ", ".join(bad)) if bad else ""))
print("\n".join(summary))
OUT.write_text("mutate_site_contract_fixtures_2026-12-01.py --run\n\n"
               + "\n".join(lines + summary) + "\n", encoding="utf-8")
sys.exit(0 if not bad and all(restored.values()) else 1)
