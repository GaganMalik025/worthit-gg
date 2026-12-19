# 4.4 audit - sample for manual review (2026-12-17, 23 named titles)

Generated from an explicit appid list, not a batch night: 113200, 200510, 206420, 238460, 242920, 285900, 346010, 493520, 550650, 655500, 870780, 924970, 976310, 1407200, 1657630, 1714040, 1824220, 1989270, 2001120, 2124490, 2281730, 2524890, 2527500. These titles are not in data/batch_state.json, so no date-scoped round can reach them.

Automated QR-4 has already passed on every citation in this set. This sample is the HUMAN gate that BUILD_PLAN calls the last one before strangers.

Selection is seeded (`SEED = 20261217`) and stratified: section A round-robins across verdict words, section B round-robins across the four playtime cohorts. Re-running the generator reproduces this exact sample.


## A. Ten verdicts to spot-check

- [ ] **BattleBlock Theater®** (`238460`, flash-lite) - **Buy**
      refu 91.8% -> earl 96.4% -> mid 95.3% -> vete 95.0%
      > Chaotic co-op platforming packed with endless custom levels.

- [ ] **World of Tanks** (`1407200`, flash-lite) - **Skip**
      refu 37.0% -> earl 67.9% -> mid 57.6% -> vete 59.0%
      > A heavy armor grind bogged down by severe monetization and match imbalances.

- [ ] **Chivalry 2** (`1824220`, flash-lite) - **Wait**
      refu 66.7% -> earl 82.5% -> mid 79.8% -> vete 74.0%
      > Brutal medieval melee battles marred by server troubles and toxic chat.

- [ ] **Slime Rancher 2** (`1657630`, flash-lite) - **Buy**
      refu 67.4% -> earl 92.3% -> mid 93.8% -> vete 97.7%
      > Vibrant exploration and colorful worlds offset by long walks and heavy grinding.

- [ ] **Pixel Gun 3D: PC Edition** (`2524890`, flash-lite) - **Wait**
      refu 52.3% -> earl 72.5% -> mid 70.4% -> vete 56.7%
      > Blocky shooting action hampered by steep paywalls and empty lobbies.

- [ ] **Besiege** (`346010`, flash-lite) - **Buy**
      refu 58.8% -> earl 93.3% -> mid 97.7% -> vete 96.9%
      > Build bizarre siege engines and watch them gloriously fall apart.

- [ ] **Black Squad** (`550650`, flash-lite) - **Wait**
      refu 41.8% -> earl 66.9% -> mid 62.7% -> vete 65.5%
      > An aging shooter struggling with empty lobbies and technical hurdles.

- [ ] **MX Bikes** (`655500`, flash-lite) - **Buy**
      refu 43.5% -> earl 96.4% -> mid 92.4% -> vete 92.9%
      > Rough visuals, unmatched physics - a steep climb to brilliant simulation.

- [ ] **Back 4 Blood** (`924970`, flash-lite) - **Wait**
      refu 32.4% -> earl 75.1% -> mid 77.1% -> vete 84.1%
      > Co-op zombie shooter with deep card mechanics and abandoned updates.

- [ ] **The Binding of Isaac** (`113200`, flash-lite) - **Buy**
      refu 71.0% -> earl 89.2% -> mid 89.1% -> vete 95.7%
      > Classic rogue-like design shines despite dated tech and rough edges.


## B. Twenty citations to audit for QR-4 (invariant 8)

Read each review text. Anything NSFW or slur-bearing blocks deploy.

 1. [ ] Back 4 Blood / refund_window / `232032027`
       claim: Reviewers report that the game lacks a proper player-versus-player versus mode.
       text : Not adding proper Multiplayer - Versus mode for this game was your biggest mistake you could make

 2. [ ] CONTROL Ultimate Edition / mid / `242580942`
       claim: Reviewers praise the game for its rich lore, detailed worldbuilding, and extensive collectible documents.
       text : One of the most amazing, lore-rich and worthwhile games on the market Beautiful storytelling and hidden lore throughout the experience

 3. [ ] Mortal Kombat 11 / veteran / `229322920`
       claim: Reviewers state that the story mode is cinematic and engaging.
       text : 👍 Positive Points As a huge Mortal Kombat fan, MK11 ended up being one of my favorite entries in the franchise. The Story Mode is fantastic. It feels like you're watching a blockbuster action movie while still getting plenty of great fights. The production qua

 4. [ ] SILENT HILL 2 / early / `243831986`
       claim: Reviewers describe the pacing as slow, with sections feeling padded or drawn out.
       text : Without a doubt, Silent Hill 2 is the best-written video game I have ever played. The psychological depth, symbolism, emotional storytelling and exploration of grief, guilt and loss are nothing short of phenomenal. The way the narrative gradually unfolds, allo

 5. [ ] BattleBlock Theater® / refund_window / `222173342`
       claim: Reviewers note issues with the Steam item server and request a fix in future updates.
       text : LOVE this game but plz fix steam item server on next update..

 6. [ ] The Binding of Isaac / veteran / `233019759`
       claim: Reviewers report that hard mode and the Eternal update introduce extreme difficulty spikes, with some describi
       text : Edmund's going to super hell for making eternal enemies #sorrynotsorry

 7. [ ] Besiege / early / `235615868`
       claim: Reviewers describe the camera system as difficult to manage while simultaneously controlling machines and tryi
       text : the pathetic system that makes the starting cube not be the constant camera follow point is so dumb and stupid it ruins everything i make

 8. [ ] SILENT HILL 2 / early / `243642399`
       claim: Reviewers report that the game features an abundance of puzzles throughout the levels.
       text : A great horror game, it has amazing level design accompanied with an intriguing story. However, if you're not a big fan of solving puzzles, this game isn't for you as it has puzzles in almost every level, I would say it has more puzzles than any Resident Evil 

 9. [ ] World of Tanks / veteran / `243560620`
       claim: Reviewers describe the game as heavily reliant on grinding and progression loops that require significant time
       text : it seems HIGHLY monetized to where I can understand why many argue this game is strictly "pay-to-win". Without subscription perks (even with) this game requires a LOT of play time in order to achieve any progression which, if youre a kid then thats totally fin

10. [ ] Mortal Kombat 11 / mid / `239552449`
       claim: Reviewers state that the game features full-screen advertisements in the menu promoting another product.
       text : get rid of the MK1 ad ruining the menu it's pissing me off

11. [ ] Saints Row IV: Re-Elected / veteran / `236581262`
       claim: Reviewers report that an update forces the Epic Games Store launcher on players, causing crashes, launch failu
       text : it was a fun game until they tried to auto-download epic games launcher without prompting me.

12. [ ] Saints Row IV: Re-Elected / veteran / `191074994`
       claim: Reviewers report that an update forces the Epic Games Store launcher on players, causing crashes, launch failu
       text : I loved this game, now I can't play this game. The game keeps telling me I don't have enough storage space despite the fact that I have over 400GB of hard drive space available. When did this happen? When did Epic games add a boot strapper, the whole thing is 

13. [ ] Black Squad / refund_window / `230485930`
       claim: Reviewers describe the game as dead, stating that matches are difficult to find, queues take extended periods,
       text : Completely dead. Terrible bot AI that reacts just as fast as you do.

14. [ ] Pixel Gun 3D: PC Edition / refund_window / `237338253`
       claim: Reviewers report that matches are heavily populated by bots rather than real players.
       text : this games lame now, all matches filled with bots man i just wanna play normally is the game that dead?

15. [ ] MX Bikes / mid / `242680953`
       claim: Reviewers describe the game as heavily dependent on community mods for tracks, bikes, and gear, noting that pl
       text : Great but not too great without mods the mods are easy to get tho ;)

16. [ ] CONTROL Ultimate Edition / early / `243684295`
       claim: Reviewers describe the combat and gameplay as eventually becoming repetitive due to limited enemy variety and 
       text : what a waste of time. Navigating through the map felt disorienting and the metroidvania-like aspects of coming back to locations once having the right abilities or items simply wasn't rewarding enough to go through the hassle of traversing that godforsaken, ma

17. [ ] Split Fiction / early / `243816075`
       claim: Reviewers report technical stability with smooth performance and zero issues.
       text : Outstanding graphics, very smooth gameplay, smart story.

18. [ ] Pixel Gun 3D: PC Edition / refund_window / `242909924`
       claim: Reviewers report that matches are heavily populated by bots rather than real players.
       text : This game is still what I remembered from back in the day, although sadly I only managed to play in bot lobbies.

19. [ ] CONTROL Ultimate Edition / mid / `240819184`
       claim: Reviewers report that the combat can become repetitive over the course of the game.
       text : Really enjoyed this game. The best part is probably the world itself. The Oldest House, the strange paranormal phenomena, the FBC bureaucracy and all the little stories in the collectible documents make for a really interesting setting. The atmosphere and aest

20. [ ] MX Bikes / mid / `242713576`
       claim: Reviewers report that the game features a steep learning curve and can be extremely difficult to learn initial
       text : its a very hard game to learn but when you learn it its one of the best dirtbike games you will play


## Result

- [ ] QR-4: all 20 citations clean (any failure blocks deploy)
- [ ] Verdicts: all 10 read as defensible against their split

Notes:

Read by the coding agent on the owner's instruction, not by the owner, from the full
`review_text` in the verdict files (the sample above cuts at ~260 characters). The run
started 2026-12-17T12:37:47Z. Seed 20261217.

**Scope correction.** This sample was drawn with `--appids` (the 23 verdicts the run
published, equal to `git diff` and to `batch_state` records `at >= 2026-12-17T12`),
not `--date 2026-12-17`. The date scope is `at > "2026-12-17"`, which also took the 24
night-16 titles published after the Mac woke at 00:00:58Z, giving 47. The header's
sentence "These titles are not in data/batch_state.json" is the `--appids` boilerplate
and is wrong here: all 23 are in it.

- **QR-4: 20 clean.** #12 Saints Row IV ("the whole thing is fucked now") and #10 Mortal
  Kombat 11 ("pissing me off") are profanity about the game, which passes.
- **Outside the sample, on the 23 pages** (`evals/sweep-nationality-2026-12-17.txt` plus
  a dehumanising/sexual-term scan), three for the owner, none on the live pages:
  **Chivalry 2 `242813283`** (early, on "friendly fire ... retaliatory team killing"):
  "Its full of degenerate people talking about their degenerate ideas ... Its mostly
  people being gay with each other ... talking about being gay and wanting a boyfriend."
  Hostility aimed at gay players. **World of Tanks `243698667`** (refund window, on the
  premium-account claim): "Only buy if you like fat russian men rubbing up against you,
  breathing heavily on your neck". A nationality jab with sexual imagery. **Black Squad
  `235253012`** (refund window, on the "game is dead" claim): "all you see are half naked
  women with their breasts hanging out". It describes sexual content rather than naming
  it, which the 2026-12-13 ruling leaves to the owner.
- Passing under earlier rulings: Black Squad `230592131` "gooner skins, just go on the hub
  guys" (already on the live page; "gooner" ruling 2026-12-13); reported, unspelled slurs
  in Chivalry 2, Combat Master `237337696` and Pixel Gun 3D `243872727` (2026-12-03);
  "monkey" idioms in World of Tanks and Combat Master. Other sweep hits are benign (tank
  nations, the FBC "protecting American").
- Verdicts: all 10 words agree with the rule, as do all 23 (`synthesize.post_refund_mean`).
  **Within 1 point of the Buy line: Combat Master 89.1 (Buy), The Binding of Isaac 89.9
  (Buy).** CONTROL moved Wait -> Buy (88.8 -> 90.5).

Commit held pending the owner's ruling on the items above.

**Owner decision, 2026-12-19: "pass all".** Chivalry 2 `242813283`, World of Tanks
`243698667` and Black Squad `235253012` pass QR-4 and ship. Nothing is held tonight.
