"""
Break-then-confirm for keeping duplicate-pool appids out of the search index
(build_search_index.py, 2026-12-01; BACKLOG 2026-12-01, It Takes Two Friend's Pass).

Each mutation edits ONE real file, must apply exactly once, and must fail a NAMED
check in pipeline/test_search_index.py. A crash before the suite prints its first
section is SUITE DID NOT RUN, never caught. Offline: the store walk is stubbed and
the suite writes nothing.

    .venv/bin/python -B evals/mutate_search_index_exclusion_2026-12-01.py --run

STATE-CHANGING WHILE RUNNING: it edits the files below in place and restores each
by sha after every case. Without --run it prints this and exits 2.
Output: evals/mutate-search-index-exclusion-2026-12-01.txt, one log per case in
evals/mutation-logs/si*.log.
"""

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

if "--run" not in sys.argv[1:]:
    print(__doc__)
    sys.exit(2)

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "evals/mutation-logs"
OUT = ROOT / "evals/mutate-search-index-exclusion-2026-12-01.txt"
PY = str(ROOT / ".venv/bin/python")
SUITE = "pipeline/test_search_index.py"
DONE = "all search index tests passed"
MARKER = "the committed duplicate list"

BSI = "pipeline/build_search_index.py"
DUP = "pipeline/data/duplicate_editions.txt"

CASES = [
    ("si02", "build() ignores the exclusion", BSI,
     [("                      if n >= min_reviews and a not in exclude),\n",
       "                      if n >= min_reviews),\n")],
     "Friend's Pass is not in the index"),
    ("si03", "verify() drops the leak check", BSI,
     [("    if leaked:\n        problems.append(", "    if False:\n        problems.append(")],
     "the leak is reported by appid"),
    ("si04", "the parser keeps the comment, so no line parses", BSI,
     [('        appid = line.partition("#")[0].strip()\n', "        appid = line.strip()\n")],
     "lists It Takes Two Friend's Pass"),
    ("si05", "main() builds without the list", BSI,
     [("    entries, core, tail = build(by_id, args.min_reviews, args.core_min, exclude)\n",
       "    entries, core, tail = build(by_id, args.min_reviews, args.core_min)\n")],
     "main completes its integrity check"),
    ("si06", "main() reads an empty list (build and verify both blind)", BSI,
     [("    exclude = excluded_appids()\n", "    exclude = set()\n")],
     "Friend's Pass is not among main's top rows"),
    ("si07", "Friend's Pass removed from the duplicate list", DUP,
     [("2995920  # It Takes Two Friend's Pass", "# 2995920  It Takes Two Friend's Pass")],
     "lists It Takes Two Friend's Pass"),
]


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()[:12]


def run_suite():
    shutil.rmtree(ROOT / "pipeline/__pycache__", ignore_errors=True)
    p = subprocess.run([PY, "-B", SUITE], cwd=str(ROOT), capture_output=True, text=True,
                       timeout=300, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    return p.returncode, p.stdout + p.stderr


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
# the shipped index must not be touched by a dry-run suite; checked, not assumed
shipped = [ROOT / "site/public/search-index-core.json", ROOT / "site/public/search-index-tail.json",
           ROOT / "site/public/search-index-art.json"]
shipped_before = {p: p.read_bytes() for p in shipped}

rc, out = run_suite()
record("si01", "CONTROL: %s green, unmutated" % SUITE,
       "PASS" if rc == 0 and DONE in out else "CONTROL FAILED", out[-600:])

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
    failed = [ln.strip() for ln in out.splitlines() if ln.rstrip().endswith("FAIL")]
    named = [ln for ln in failed if expect in ln]
    if MARKER not in out:
        verdict = "SUITE DID NOT RUN"
    elif rc == 0:
        verdict = "NOTHING FAILED"
    elif named:
        verdict = "CAUGHT+NAMED"
    else:
        verdict = "RED, WRONG NAME"
    record(tag, desc, verdict, "file: %s\nexpected: %s\n%s\n%s"
           % (rel, expect, "\n".join(failed[:12]), out[-800:] if not named else ""))

shutil.rmtree(ROOT / "pipeline/__pycache__", ignore_errors=True)
restored = {f: sha(f) == before[f] for f in files}
untouched = all(p.read_bytes() == b for p, b in shipped_before.items())
summary = ["", "restored byte-identical:"] + [
    "  %-40s %s (%s)" % (f, restored[f], before[f]) for f in files]
summary.append("shipped search index untouched: %s" % untouched)
bad = [t for t, v in results if v not in ("PASS", "CAUGHT+NAMED")]
summary.append("%d/%d as expected%s" % (len(results) - len(bad), len(results),
                                         ("; NOT: %s" % ", ".join(bad)) if bad else ""))
print("\n".join(summary))
OUT.write_text("mutate_search_index_exclusion_2026-12-01.py --run\n\n"
               + "\n".join(lines + summary) + "\n", encoding="utf-8")
sys.exit(0 if not bad and all(restored.values()) and untouched else 1)
