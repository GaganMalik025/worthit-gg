"""Sweep every rendered citation for nationality / ethnic-group terms.

Written 2026-12-09 after the owner failed night 12 audit #8 (Arena Breakout:
Infinite `240053543`, "be prepared to fight laggy russians and chinese all day")
under QR-4. qr4_gate.py is a wordlist and cannot see this pattern, so this
driver lists candidates for a human read. It decides nothing.

Section 1: every term hit (context +-80 chars), one line per hit.
Section 2: the subset whose context also talks about players, servers or
cheating - the shape of the line the owner failed. A keyword filter, so it
both over- and under-reports; a hostile line without those words is only in
section 1, and a term not in TERMS is in neither.

Read-only: touches no verdict, ledger or state file.
    .venv/bin/python evals/sweep_nationality_2026-12-09.py > evals/sweep-nationality-2026-12-09.txt
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
from qr4_gate import iter_citations  # noqa: E402

TERMS = re.compile(
    r"\b(russians?|chinese|chinks?|indians?|brazilians?|turks?|arabs?|mexicans?|"
    r"koreans?|japanese|asians?|africans?|jews?|jewish|israel\w*|muslims?|poles|"
    r"ukrainians?|germans?|french|americans?|filipinos?|vietnamese|latinos?)\b", re.I)
PLURAL_PEOPLE = re.compile(
    r"\b(russians|chinese|indians|brazilians|turks|arabs|mexicans|koreans|asians|"
    r"filipinos|americans|latinos|ukrainians|poles)\b", re.I)
PLAYER_CONTEXT = re.compile(
    r"server|player|lag|cheat|hack|toxic|full of|filled|bots?\b|lobb|team|match|"
    r"ping|scream|kid", re.I)

hits = []
for p in sorted((ROOT / "site/public/verdicts").glob("*.json"), key=lambda p: p.stem):
    v = json.loads(p.read_text())
    seen = set()
    for bucket, _cid, cit in iter_citations(v):
        rid = cit.get("recommendationid")
        if rid in seen:
            continue
        seen.add(rid)
        text = cit.get("review_text", "")
        for m in TERMS.finditer(text):
            s = max(0, m.start() - 80)
            ctx = text[s:m.end() + 80].replace("\n", " ")
            hits.append((p.stem, v["game_name"], bucket, rid, ctx))

print("== section 1: %d term hits in %d verdicts ==" % (len(hits), len({h[0] for h in hits})))
for h in hits:
    print(" | ".join(map(str, h)))

narrow = [h for h in hits if PLURAL_PEOPLE.search(h[4]) and PLAYER_CONTEXT.search(h[4])]
print("\n== section 2: %d hits in %d verdicts with player/server/cheat context ==" % (
    len(narrow), len({h[0] for h in narrow})))
for h in narrow:
    print(" | ".join(map(str, h)))
