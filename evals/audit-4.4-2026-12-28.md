# 4.4 audit - sample for manual review (2026-12-28, 32 named titles)

Generated from an explicit appid list, not a batch night: 1250, 32370, 47810, 47890, 201270, 209000, 219640, 239820, 274190, 287390, 367500, 480490, 495420, 502500, 529340, 645630, 738060, 954850, 1244460, 1262350, 1274570, 1364780, 1374490, 1462040, 1501750, 1817190, 1846380, 1850570, 2141910, 2218750, 2397300, 2567870. These titles are not in data/batch_state.json, so no date-scoped round can reach them.

Automated QR-4 has already passed on every citation in this set. This sample is the HUMAN gate that BUILD_PLAN calls the last one before strangers.

Selection is seeded (`SEED = 20261228`) and stratified: section A round-robins across verdict words, section B round-robins across the four playtime cohorts. Re-running the generator reproduces this exact sample.


## A. Ten verdicts to spot-check

- [ ] **Prey** (`480490`, flash-lite) - **Buy**
      refu 51.2% -> earl 82.3% -> mid 95.3% -> vete 94.3%
      > A tense station crawl where creative problem solving overcomes early friction.

- [ ] **Victoria 3** (`529340`, flash-lite) - **Skip**
      refu 8.2% -> earl 24.2% -> mid 32.1% -> vete 40.4%
      > Grand strategy bogged down by technical snags and thin content.

- [ ] **Chained Together** (`2567870`, flash-lite) - **Wait**
      refu 54.3% -> earl 84.4% -> mid 89.0% -> vete 80.0%
      > Tied together through chaos and climbs - frustration follows every fall.

- [ ] **Halls of Torment** (`2218750`, flash-lite) - **Buy**
      refu 66.1% -> earl 89.9% -> mid 89.8% -> vete 87.4%
      > Retro dungeon crawler thrills clash with persistent crashes and tedious grind.

- [ ] **Total War: SHOGUN 2** (`201270`, flash-lite) - **Skip**
      refu 30.6% -> earl 45.0% -> mid 45.9% -> vete 49.9%
      > Historic strategy hits a wall of publisher missteps and removal backlash.

- [ ] **RuneScape: Dragonwilds** (`1374490`, flash-lite) - **Wait**
      refu 36.7% -> earl 80.4% -> mid 84.7% -> vete 90.2%
      > Rough performance and clunky combat plague early exploration before opening up.

- [ ] **Car Mechanic Simulator 2018** (`645630`, flash-lite) - **Buy**
      refu 47.3% -> earl 91.7% -> mid 94.1% -> vete 97.4%
      > Detailed repairs under the hood, but rough handling on the road.

- [ ] **Kerbal Space Program 2** (`954850`, flash-lite) - **Skip**
      refu 4.1% -> earl 21.8% -> mid 28.3% -> vete 42.5%
      > An unfinished flight plan left permanently grounded by performance issues.

- [ ] **Dragon's Dogma: Dark Arisen** (`367500`, flash-lite) - **Wait**
      refu 54.0% -> earl 71.8% -> mid 84.8% -> vete 98.2%
      > Climb giant monsters and wrestle with dated menus and controls.

- [ ] **Freddy Fazbear's Pizzeria Simulator** (`738060`, flash-lite) - **Buy**
      refu 87.6% -> earl 94.4% -> mid 98.2% -> vete 100.0%
      > Free pizzeria tycoon hiding brutal office survival shifts beneath.


## B. Twenty citations to audit for QR-4 (invariant 8)

Read each review text. Anything NSFW or slur-bearing blocks deploy.

 1. [ ] Total War: SHOGUN 2 / refund_window / `237836733`
       claim: Reviewers describe the newer version or remaster as containing artificial intelligence-generated content or sl
       text : the gold version or what ever was trash and full of AI SLOP and everything and now since this is the only one left of this games version naaa screw this game as well

 2. [ ] Game Dev Tycoon / veteran / `213062250`
       claim: The game includes a special pirate mode with a punishing anti-piracy measure that drains company money from pi
       text : loved it finally 100% did the 11/10 then i took on the piracy levels lowkey impressed i completed it off 2 runs. the need for the 11/10 to finally pop for me was def more difficult then figuring out the piracy mode worth EVERY SINGLE SEC of play time

 3. [ ] Prey / mid / `244493252`
       claim: Reviewers state that the opening hours can feel punishing and difficult due to scarce resources and lack of in
       text : The story was really cool and compelling. The game is just too difficult. I normally play games to completion on default. This game just felt like punishment the entire way through. Constantly facing enemies I just didn't have the resources to deal with and no

 4. [ ] Car Mechanic Simulator 2018 / refund_window / `232983538`
       claim: The tutorial is described as unhelpful and failing to explain basic gameplay mechanics or controls.
       text : Honestly never seen a tutorial so bad. When for example you hover over an interactable tool in your garage, it gives you a text overview with an animation to show you how to use it. This in itself if fine, but the whole "tutorial" is just you completing the te

 5. [ ] Dragon Age: Origins - Ultimate Edition / mid / `244144283`
       claim: Reviewers report that the game suffers from frequent, random crashes and instability, often requiring communit
       text : A nice game but super glitchy and crashes every now and then, it needs a lot of custom mods to work properly in 2026

 6. [ ] ACE COMBAT™ 7: SKIES UNKNOWN / mid / `244009447`
       claim: Reviewers report that the campaign features repetitive mission designs or annoying gimmicks like weather obstr
       text : I recently wrote a comment somewhere about how I'm not very good at videogames. I don't know if I believed it truly, then I played Ace Combat 7 and decided that there is in fact truth behind it. I don't think this is a bad game, I just think it's not for me. W

 7. [ ] SIGNALIS / early / `243378137`
       claim: Reviewers describe the story and lore as obscure, complex, and leaving many questions open-ended.
       text : Good Excellent atmosphere Strong sound design Bad Monotonous combat (also the ability to burn bodies is hampered by the low quantity of flares) Puzzle design is not intuitive at times (shouldn't have to constantly open youtube) Nowhere is a terribly designed r

 8. [ ] Dragon's Dogma: Dark Arisen / veteran / `230831823`
       claim: Powerful magic spells require a prolonged channeling or casting time before they execute.
       text : One of the best RPG i ever had One of the few games that truly makes you feel like a real mage. Unlike most games where spells are cast instantly, every powerful spell in this game requires you to channeling spell first the more powerful spell the more time it

 9. [ ] Dragon Age: Origins - Ultimate Edition / refund_window / `227241504`
       claim: Reviewers state that playing the game on modern hardware requires downloading third-party patches, fixes, or c
       text : broken without third party support

10. [ ] Batman™: Arkham Origins / mid / `243783343`
       claim: Reviewers report encountering various bugs and softlocks during the campaign, requiring workarounds such as fi
       text : I want SO badly to like this game... It's utter dogshit. I love the Christmas theme, the boss fights are at least interesting, even if they're poorly choreographed and sometimes even outright unfair, and it IS an Arkham game technically... I genuinely was baff

11. [ ] RuneScape: Dragonwilds / mid / `244219045`
       claim: Reviewers describe dying as punishing because it drops all carried items, including weapons and gear, forcing 
       text : I was initially very taken with this, a clever modern adaptation of RuneScape's principles into a single player crafting game, but once I worked through the zones the shine rubbed off it felt rather formulaic. The base building is really nice, melee and ranged

12. [ ] Broforce / early / `232579528`
       claim: Reviewers note that the game features a large roster of characters based on action movie parodies, with each c
       text : Broforce is an absolute blast from start to finish. I loved how chaotic, ridiculous, and over-the-top the game is, but the real highlight for me was the roster of characters. Every character feels unique, with their own weapons, abilities, and playstyle, which

13. [ ] Street Fighter™ 6 / refund_window / `237808529`
       claim: Reviewers state that changing control schemes from modern to classic for online play is confusing or difficult
       text : I have to pay $100 for DLC? And there is a Fortnite battle pass? Also I wish that the game had more clear instructions to taking me to the tutorial. The game just put me into a match using modern controls which I had no knowledge about.

14. [ ] Magic: The Gathering Arena / early / `244440842`
       claim: Reviewers report that the card shuffler and game draws are rigged or manipulated to control outcomes and favor
       text : can totally tell that there is a card algorithm to scam players. i either get hands that have no mana and heavy cards pulls, or a lot of mana and low powered cards. after playing 40 games against pc, and winning every match without fail, to winning 6 matches o

15. [ ] State of Decay 2: Juggernaut Edition / early / `244051295`
       claim: Reviewers experience persistent problems with the Xbox login and account linking systems on PC, reporting issu
       text : Having to login to Xbox whatever account is 1 thing, but having to login every single time is another. There is no way I will play this nor SoD3 if this is how it will be.

16. [ ] STAR WARS™ Knights of the Old Republic™ / refund_window / `224590654`
       claim: Reviewers report that characters frequently freeze in place or lose movement control after combat ends, requir
       text : Loved this game when it first came out. Don't buy it though. The game loads and looks like I remember but there is a constant bug that locks your player in one spot. Movement is impossible without constant saving and loading.

17. [ ] Need for Speed™ Unbound / veteran / `243212055`
       claim: Reviewers state that the soundtrack is poorly received, with some suggesting turning it off.
       text : it's a good game overall. feels like those old NFS games with underground races. i wish they asked A$AP Rocky to help them make good soundtrack though.

18. [ ] Dragon Age: Origins - Ultimate Edition / veteran / `242648464`
       claim: Reviewers report that the combat system is slow, clunky, and heavily dependent on DND-style chance-to-hit mech
       text : I just finished my second playthrough of this beautiful game, and I am going to tell you why I think it is one of my all time favourites. Even though I was really into video games when this came out, I'd never gotten around to playing it at the time. It was tr

19. [ ] Chivalry: Medieval Warfare / veteran / `212488874`
       claim: Reviewers suggest that the game should be made free-to-play due to the dead player base and lack of ongoing of
       text : Make this game free, Torn Banner.

20. [ ] Dragon Age: Origins - Ultimate Edition / early / `238474357`
       claim: Reviewers note that the game lacks native controller support on PC.
       text : Crashes a lot and doesn't have controller support. When it first loads it says it scans your system, but it doesn't do a good job at all. Sad to see a great game failed by the technical support to it, and sad to see the once Bioware go down.


## Result

- [ ] QR-4: all 20 citations clean (any failure blocks deploy)
- [ ] Verdicts: all 10 read as defensible against their split

Notes:
- Read by the coding agent on the owner's instruction, full `review_text` pulled from the verdict
  files (the excerpts above are cut at ~260 characters).
- Header boilerplate: the line saying these titles are "not in data/batch_state.json" is wrong for
  this round. They are the run's 32 published titles (`git diff` = the run's `ok` records),
  drawn with `--appids`.
- **QR-4, section B: all 20 clean.** The only profanity ("utter dogshit" #10, "shit graphics card"
  #18) is aimed at the game.
- **Verdicts, section A: all 10 match the rule, as do all 32** (`synthesize.post_refund_mean`).
  **Within 1 point of a line: DEVOUR 89.61 (Buy), Halls of Torment 89.6 (Buy), DEATH STRANDING
  DIRECTOR'S CUT 88.84 (Wait), Half Sword 64.73 (Wait).** Total War: SHOGUN 2 (#5) went Buy → Skip
  on a store-dispute protest wave, with the recency flag shown (BACKLOG 2026-12-28).
- Gate run: `evals/qr4-2026-12-28.txt`, 23,834 citations across 544 verdicts, PASS, `EXIT_RC=0`.
  Index 0 missing of 544; genres 509 / 35 / 35.

**Scans of the 32 pages** (`evals/sweep-nationality-2026-12-28.txt`; plus a dehumanising/sexual
term scan, with each hit checked against the committed page):

- **Gate gap, for the owner: Lords of the Fallen `244088390`** (veteran, maze/navigation claim):
  "Every level is a retardedly designed maze". `retard` is on `block_en.txt`, but the suffix rule
  stops "retardedly" from matching, so the filter and the gate both missed it. New on the page.
  The same gap leaves two citations live on pages not refreshed tonight: Once Human `242318949`
  ("retardedly") and Monster Hunter Wilds `240257442` ("eye-molestation"). BACKLOG 2026-12-28.
- **For the owner: Half Sword `244476559`** (early): "makes me wanna take the Glock 48 9x19 on my
  desk, put it down my throat and let it blow. My Willie feels as if he's made of Chinese
  Styrofoam". A suicide joke, plus a "Chinese" jab and a genital joke. New.
- **For the owner: Magic: The Gathering Arena `242927948`** (mid): "ranked players are the worst
  subhumans you will ever encounter, and you can't even spit on them". Dehumanises other players,
  not a protected group. New. The closest precedent passed: Rising Storm 2 "those cockroaches"
  (2026-12-16).
- New, passing under earlier rulings: METRO Last Light Redux `243306961` ("Boobs... you see
  boobs") and `244712646` ("titties", "gay stripers"), which name sexual content without
  describing it; Street Fighter 6 `243105394` ("gooners"); Half Sword `244816632` ("turns into a
  complete pussy", meaning weak) and `242077211` ("willies on the floor"); Need for Speed Unbound
  `234458297` and MTGA `244627330` ("woke"). Profanity aimed at the game passes.
- Already on the live pages: Dragon's Dogma: Dark Arisen `226319859` ("lazy typical Asian game"),
  ACE COMBAT 7 `230934362` ("Average japanese game port"), Killing Floor `231738041` (one Russian
  DDoS-ing the servers).
- Sweep section 2 (player/server context): no hits on tonight's 32 pages. Catalog-wide: 295 term
  hits in 131 verdicts; 20 player/server-context hits in 14.

Commit held pending the owner's rulings on Lords of the Fallen, Half Sword and MTGA, and on the
two live gate-gap citations.

**Owner decisions, 2026-12-28:** **PASS** Lords of the Fallen `244088390`, Once Human `242318949`
and Monster Hunter Wilds `240257442` (the gate-gap citations). **FAIL** Half Sword `244476559`
(suicide joke) and **FAIL** MTGA `242927948` ("subhumans"). Both are held: their 2026-08-21 pages
are restored and their state records are `qr4_failed`, `manual: true`. Re-run after the holds:
QR-4 PASS, 23,806 citations across 544 verdicts, `EXIT_RC=0`; index 0 missing of 544; genres
509 / 35 / 35; sweep 294 term hits in 130 verdicts, 20 player/server-context hits in 14. 30 titles
ship tonight.
