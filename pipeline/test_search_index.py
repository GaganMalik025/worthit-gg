"""
Offline tests for build_search_index.py's duplicate-pool exclusion (2026-12-01).

Live generation admits any appid in the search index (site/lib/admission.ts). An
appid that shares another title's review pool must therefore stay out of the
index, or a search-box request publishes a second verdict on the same reviews.
It Takes Two Friend's Pass (2995920) was removed by the owner for exactly that
(BACKLOG 2026-12-01). No network: build() and verify() run on a fixed by_id.

Run:  .venv/bin/python pipeline/test_search_index.py
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_search_index as bsi  # noqa: E402

FAILURES = []


def check(name, cond, detail=""):
    print("  %-62s %s" % (name, "ok" if cond else "FAIL"))
    if not cond:
        FAILURES.append("%s %s" % (name, detail))


FRIENDS_PASS, IT_TAKES_TWO = 2995920, 1426210
OBLIVION_DELUXE, OBLIVION_GOTY = 900883, 22330

BY_ID = {
    IT_TAKES_TWO: ("It Takes Two", 60121),
    FRIENDS_PASS: ("It Takes Two Friend's Pass", 47679),
    OBLIVION_GOTY: ("The Elder Scrolls IV: Oblivion GOTY", 39114),
    OBLIVION_DELUXE: ("The Elder Scrolls IV: Oblivion GOTY Deluxe", 32111),
    1: ("A tail game", 500),
}


def ids(entries):
    return {a for a, _, _ in entries}


def test_real_list():
    print("\nthe committed duplicate list")
    real = bsi.excluded_appids()
    check("lists It Takes Two Friend's Pass", FRIENDS_PASS in real, real)
    check("lists Oblivion GOTY Deluxe", OBLIVION_DELUXE in real, real)
    check("does not list the titles they duplicate",
          not ({IT_TAKES_TWO, OBLIVION_GOTY} & real), real)


def test_parser():
    print("\nparser: '<appid>  # note' lines, comments and blanks skipped")
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "list.txt"
        p.write_text("# header 123\n\n42  # note with 99 in it\n  7\nnot-an-id\n",
                     encoding="utf-8")
        got = bsi.excluded_appids(p)
    check("reads ids, ignores comments and numbers inside notes", got == {42, 7}, got)


def test_build_excludes():
    print("\nbuild: a duplicate-pool appid never reaches a shard")
    exclude = bsi.excluded_appids()
    entries, core, tail = bsi.build(BY_ID, 70, 1000, exclude)
    shard_ids = {a for a, _ in core} | {a for a, _ in tail}
    check("Friend's Pass is not in the index", FRIENDS_PASS not in ids(entries), ids(entries))
    check("Friend's Pass is in no shard", FRIENDS_PASS not in shard_ids, shard_ids)
    check("Oblivion GOTY Deluxe is not in the index", OBLIVION_DELUXE not in ids(entries))
    check("the titles they duplicate stay searchable",
          {IT_TAKES_TWO, OBLIVION_GOTY} <= ids(entries), ids(entries))
    check("unrelated titles are untouched", 1 in ids(entries), ids(entries))
    entries, _, _ = bsi.build(BY_ID, 70, 1000)
    check("control: without the list, Friend's Pass would be indexed",
          FRIENDS_PASS in ids(entries))


def test_verify_refuses_a_leak():
    print("\nverify: an index carrying a duplicate-pool appid is refused")
    entries, core, tail = bsi.build(BY_ID, 70, 1000)  # no exclusion: it leaks
    problems = bsi.verify(entries, core, tail, 70, 1000, exclude={FRIENDS_PASS})
    check("the leak is reported by appid",
          any("duplicate-pool" in p and str(FRIENDS_PASS) in p for p in problems), problems)
    entries, core, tail = bsi.build(BY_ID, 70, 1000, {FRIENDS_PASS})
    problems = bsi.verify(entries, core, tail, 70, 1000, exclude={FRIENDS_PASS})
    check("a clean index raises no duplicate-pool problem",
          not any("duplicate-pool" in p for p in problems), problems)


def test_main_wiring():
    """main() is what writes the shipped index, so its wiring is tested too: the
    store walk is stubbed and --dry-run writes nothing."""
    print("\nmain: the real build applies the list (store walk stubbed, dry run)")
    import contextlib
    import io
    stats = {"rows": 5, "parsed": 5, "not_an_app": 0, "no_tooltip": 0,
             "no_title": 0, "no_review_count": 0, "empty_title": 0}
    saved = (bsi.walk, bsi.merge_verdicts, bsi.SEED_APPIDS, bsi.SPOT_CHECK, sys.argv)
    buf, code = io.StringIO(), 0
    try:
        bsi.walk = lambda limit, force: (dict(BY_ID), 1, 1, dict(stats))
        bsi.merge_verdicts = lambda by_id: []
        bsi.SEED_APPIDS, bsi.SPOT_CHECK = [], {}
        sys.argv = ["build_search_index.py", "--dry-run"]
        with contextlib.redirect_stdout(buf):
            try:
                bsi.main()
            except SystemExit as e:
                code = e.code
    finally:
        bsi.walk, bsi.merge_verdicts, bsi.SEED_APPIDS, bsi.SPOT_CHECK, sys.argv = saved
    out = buf.getvalue()
    check("main completes its integrity check", code in (0, None) and
          "INTEGRITY FAILURES" not in out, out[-400:])
    check("main reports the excluded count",
          "%d duplicate-pool appids excluded" % len(bsi.excluded_appids()) in out, out[-400:])
    # BY_ID ranks Friend's Pass 2nd, so it would be in the 3-row sample if indexed
    check("Friend's Pass is not among main's top rows", "Friend's Pass" not in out, out[-400:])


if __name__ == "__main__":
    test_real_list()
    test_parser()
    test_build_excludes()
    test_verify_refuses_a_leak()
    test_main_wiring()
    if FAILURES:
        print("\n%d FAILURES:" % len(FAILURES))
        for f in FAILURES:
            print("  %s" % f)
        sys.exit(1)
    print("\nall search index tests passed")
