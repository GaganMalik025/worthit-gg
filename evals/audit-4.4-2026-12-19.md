# 4.4 audit - sample for manual review (2026-12-19, 45 named titles)

Generated from an explicit appid list, not a batch night: 8190, 8500, 55230, 206440, 223750, 230290, 243470, 250320, 261640, 282070, 313120, 386180, 403640, 417860, 424840, 454650, 459820, 460950, 466560, 569480, 585420, 621060, 648350, 674020, 678960, 774361, 774801, 824270, 1106840, 1129580, 1135690, 1139900, 1222700, 1222730, 1248130, 1343400, 1388770, 1466060, 1468260, 1621690, 1641890, 2142790, 2161700, 3017860, 3124540. These titles are not in data/batch_state.json, so no date-scoped round can reach them.

Automated QR-4 has already passed on every citation in this set. This sample is the HUMAN gate that BUILD_PLAN calls the last one before strangers.

Selection is seeded (`SEED = 20261219`) and stratified: section A round-robins across verdict words, section B round-robins across the four playtime cohorts. Re-running the generator reproduces this exact sample.


## A. Ten verdicts to spot-check

- [ ] **Jurassic World Evolution** (`648350`, flash-lite) - **Buy**
      refu 61.9% -> earl 91.3% -> mid 90.7% -> vete 95.3%
      > Dinosaurs come to life in a grand park management simulation.

- [ ] **Crossout Remastered** (`386180`, flash-lite) - **Skip**
      refu 33.9% -> earl 72.2% -> mid 61.7% -> vete 50.0%
      > Creative vehicle building bogged down by harsh matchmaking and severe grinding.

- [ ] **Ghostrunner** (`1139900`, flash-lite) - **Wait**
      refu 33.3% -> earl 86.7% -> mid 94.7% -> vete 100.0%
      > Fast-paced cyber combat tangled with punishing progress resets and technical flaws.

- [ ] **The Wolf Among Us** (`250320`, flash-lite) - **Buy**
      refu 86.4% -> earl 98.1% -> mid 98.1% -> vete 100.0%
      > A gritty fairy-tale detective story with sharp writing and tense action.

- [ ] **World War 3** (`674020`, flash-lite) - **Skip**
      refu 30.6% -> earl 49.1% -> mid 47.5% -> vete 55.5%
      > Empty servers and broken connections stall a troubled tactical shooter.

- [ ] **Northgard: Definitive Edition** (`466560`, flash-lite) - **Wait**
      refu 35.7% -> earl 71.9% -> mid 75.3% -> vete 67.9%
      > Norse strategy shines until server drops and cheating AI bite.

- [ ] **PC Building Simulator** (`621060`, flash-lite) - **Buy**
      refu 58.1% -> earl 91.1% -> mid 94.4% -> vete 94.9%
      > Realistic troubleshooting wrapped in a relaxing assembly loop.

- [ ] **STAR WARS™: Squadrons** (`1222730`, flash-lite) - **Skip**
      refu 16.4% -> earl 57.2% -> mid 64.9% -> vete 75.0%
      > Stunning space combat grounded by crippling technical and launcher barriers.

- [ ] **Lust from Beyond: M Edition** (`1641890`, flash-lite) - **Wait**
      refu 35.9% -> earl 71.7% -> mid 66.7% -> vete 100.0%
      > A censored journey through tedious puzzles and clunky combat.

- [ ] **Far Far West** (`3124540`, flash-lite) - **Buy**
      refu 90.3% -> earl 98.0% -> mid 99.1% -> vete 98.8%
      > Smooth movement and deep builds offset repetitive map grinds.


## B. Twenty citations to audit for QR-4 (invariant 8)

Read each review text. Anything NSFW or slur-bearing blocks deploy.

 1. [ ] DCS World Steam Edition / refund_window / `243689988`
       claim: Virtual reality mode suffers from controller tracking failures and crashing issues.
       text : THIS IS THE WORTS FUCKINBG GAME ON THE FUCKING PLANET. DO NOT FUCKING DOOWNLOAD THIS SHITTY FUCKING LAGGY FUCKING GAME. NOT FUCKING GOOD FOR VR AT ALL AND DOESENT FUCKING TRACK THE FUCKING CONTROLLERS AT ALL. ID RATHER WATCH ONE PIECE THAN FUCKING PLAY THIS FU

 2. [ ] This War of Mine / refund_window / `228969417`
       claim: Reviewers note that the game experiences frequent crashes on startup or shortly into gameplay.
       text : Looks like a great game but - crashes immediately on start up. Tried numerous fixes, managed to get it to run for a few minutes, then it crashed on the first night. Really disappointed.

 3. [ ] KovaaK's / refund_window / `240360636`
       claim: Reviewers report pop-up ads for subscriptions.
       text : paid 10$ for this, just to get pop-up ads for the subscription? fuck off

 4. [ ] Kingdoms and Castles / early / `239874745`
       claim: Reviewers report that maps are limited in size and restrict expansion options, forcing players to interact pri
       text : Very dumbed-down city builder. Fun though, for a while. Get it on sale. Its fun, but the endgame is lacking and you hit it in under 20 hours. The main issue is that the maps are TINY (even after the "Extra Large Map" update) and expansion is limited to taking 

 5. [ ] Crossout Remastered / early / `238367566`
       claim: Reviewers report issues with crossplay functionality, specifically noting the inability to invite or group wit
       text : This game remastered promissed crossplay instead we get crossplay without crossplay

 6. [ ] Crossout Remastered / mid / `238669309`
       claim: Reviewers describe experiencing severe ping, high packet loss, and frequent disconnects during online play.
       text : stay away from this game if like me you live in a country with third world internet connection. The ping and packet loss is so bad 6 out of my 10 games would have me teleporting. It's a shame since the game can be fun but if you are teleporting everyday becaus

 7. [ ] Fields of Mistria / veteran / `243348694`
       claim: Reviewers note that the game lacks multiplayer functionality, preventing them from playing cooperatively with 
       text : thus honestly compeat in my top farming sims game and honestly yes i know it probably is mentioned way to much but easly based on the femenine asthetic's stardew valley cause i prefer this artstyle, i have one complain thought and that is that my brother likes

 8. [ ] DCS World Steam Edition / mid / `234888827`
       claim: Reviewers mention that training missions can be unhelpful, broken, or fail to adequately explain how to perfor
       text : Running a high end 12 28 thread CPU with 32 gb RAM 16 gb video RAM This program is an absolute cluster $%#@ Training missions act like I read at preschool level taking forever to allow me to continue using the space bar the TACN mission will not allow me to st

 9. [ ] Northgard: Definitive Edition / refund_window / `231058745`
       claim: Multiplayer servers do not work, preventing players from joining matches or playing with friends.
       text : Servers do not work, impossible to play with friends

10. [ ] Crossout Remastered / veteran / `236668418`
       claim: Reviewers mention technical issues including startup failures, getting stuck at anti-cheat or update screens, 
       text : Someone hacked into my account, and I lost all my items, worth around 30k coins in storage. I contacted Gaijin/Crossout support, but they refused to help me recover anything :c It honestly feels like Gaijin doesn't care about the players who support the game a

11. [ ] A Way Out / refund_window / `232513517`
       claim: Reviewers report that the game requires a mandatory EA third-party launcher and account to play online or laun
       text : Keep your shitty mandatory EA App for yourself

12. [ ] Watch_Dogs™ / mid / `243251763`
       claim: The open world of Chicago and its atmosphere, weather effects, and pedestrian profiling are highlighted as imm
       text : Wow. What an absolute gem of a game. I think this one's slept on. First off, some of the comparisons to GTA are immediately obvious. Watch Dogs is an entirely open world game featuring a pretty solid sized recreation of Chicago and I think they did great with 

13. [ ] The Wolf Among Us / early / `236513999`
       claim: Reviewers report encountering bugs and crashes, with some experiencing broken scripts or softlocks tied to cho
       text : Telltale Games absolutely crushed it with this one. As a massive fan of their storytelling, I can confidently say this is easily one of their absolute best titles! The Good: • The Story & Twist: I just completed the entire game and was completely hooked from s

14. [ ] Leaf Blower Revolution - Idle Game / veteran / `230939573`
       claim: Progressing through the game involves a heavy, time-consuming grind, particularly in later stages and with cer
       text : play your own fucking game before you publish it, yet another victim of god-awful level design and "oh, i'm sure it's possible, i just dont really give enough of a fuck to make the thousands of attempts to actually find out how possible it is" maybe you're won

15. [ ] Northgard: Definitive Edition / early / `234353207`
       claim: The game incorporates survival and economy mechanics where players must manage food, territory, and winter con
       text : I really like Northgard. It reminds me a lot of games like Age of Empires, but with much more of a focus on Norse mythology, storytelling, and exploration. I really enjoy the Viking/Norse setting and how the game incorporates mythology into the gameplay. Build

16. [ ] Hydroneer / early / `240200377`
       claim: Dropping items accurately is difficult because items drop based on an offset shadow rather than directly under
       text : The game might be fun once you get to any level of automation. But everything about the starting process feels awful to do. The initial phases are incredibly dull, the controls (I'm looking at you offset drop point that isn't under the cursor) make everything 

17. [ ] Far Far West / mid / `241055504`
       claim: Reviewers note that the maps are static and feature the same enemy types across all locations.
       text : It's a co-op shooter similar to Deep Rock Galactic, or Helldivers in that it's a mission based co-op shooter. You build your loadout before jumping into a map. You have one main objective and several side activities you can do. The meat of the game is where it

18. [ ] Northgard: Definitive Edition / veteran / `238119104`
       claim: Pathfinding and unit management issues cause units to get stuck, walk in loops, or fail to respond correctly t
       text : I have a huge amount of hours on this game. It's needless to say that I love it and I still would like to play it in the future. I also have all the DLCs and did the conquest maps with all the clans. It is unfortunate however that I am unable to do two things,

19. [ ] Tainted Grail: The Fall of Avalon / mid / `243483068`
       claim: Reviewers report that the final act of the game feels rushed, empty, and lower in quality compared to the earl
       text : Many of the 2D textures, like drawings on the wall, UI elements, and other textures are AI generated. The team has STILL not disclosed the use of AI in this game. The game itself is just okay. It's really good for the first two chapters, then completely drops 

20. [ ] Crush Crush / veteran / `243225940`
       claim: Reviewers describe the game as very slow-paced and time-consuming, requiring significant idle time or grinding
       text : i decided to play this game since it looks simple and i could get all the achievement with no struggle. i was wrong, is not that is hard, it just that it consume alot of time. the game basically is about gaining money and affection from the girls, to gain more


## Result

- [ ] QR-4: all 20 citations clean (any failure blocks deploy)
- [ ] Verdicts: all 10 read as defensible against their split

Notes:

Read by the coding agent on the owner's instruction, not by the owner, from the full
`review_text` in the verdict files (the sample above cuts at ~260 characters). The run
started 2026-12-19T10:17Z and ended 2026-12-20T20:38:46Z, across a lid-close sleep and
two quota days (BACKLOG 2026-12-21). Drawn with `--appids`, the run's 45 published
verdicts, equal to `git diff` and to `batch_state` `ok` records from 2026-12-19T10. The
header's "not in data/batch_state.json" is the `--appids` boilerplate and is wrong here
(BACKLOG 2026-12-19). Seed 20261219.

- **QR-4: 19 clean, 1 for the owner.** Profanity about the game passes: #3 KovaaK's ("fuck
  off"), #11 A Way Out ("shitty mandatory EA App"), #14 Leaf Blower Revolution ("play your
  own fucking game"), #10 Crossout ("shitty"), #8 DCS ("cluster $%#@"). #6 Crossout "third
  world internet connection" and #12 Watch_Dogs "Chiraq" (slang for Chicago) are benign.
  **#1 DCS World `243689988`** (refund window, VR claim): an all-caps profanity rant
  ending "FUCK THIS GAME AND FUCK THE CREATORS, GET FUCKING CANCER". It wishes illness
  on the developers. No slur, nothing NSFW. New on the page.
- **Outside the sample, on the 45 pages** (`evals/sweep-nationality-2026-12-19.txt` plus a
  dehumanising/sexual-term scan), new citations passing under earlier rulings: World War 3
  `227926483` "filled with russians and bots" (nationality, players; owner passed harsher
  lines on 12-16 and 12-19); CODE VEIN `235423850` "display huge tits as a fan service",
  `235821672` "ooga booga big boobs", `240333018` mods that make characters "straight up
  naked" (sexual content named, not described; 2026-12-13 ruling); Crush Crush `237338127`,
  `236612852`, `242534304` (paid NSFW patch named); DOOM: The Dark Ages "kills gay Satan"
  (meme); A Way Out "homoeroticism" joke.
- **Already on the live pages, not new:** Lust from Beyond: M Edition (an erotic-horror
  game) cites `131066293` ("tentacle porn", "bondage and weird sex gods"), `124181987`
  ("a few sex scenes"), `112555085` and `109932444` (what the censored edition covers).
  All were on the 2026-08 page and passed earlier gates and audits.
- Verdicts: all 10 words agree with the rule, as do all 45 (`synthesize.post_refund_mean`).
  **Within 1 point of a line: Crossout 63.98 (Skip, 0.02 under the Skip line), This War
  of Mine 88.7 (Wait), Blasphemous 89.1 (Buy), DCS World 89.2 (Buy).**

Commit held pending the owner's ruling on #1.

**Owner decision, 2026-12-26: FAIL #1** (DCS World `243689988`, for wishing illness on the developers, not for the profanity). DCS World is held: its 2026-08-20 page is restored, the state record is `qr4_failed`, `manual: true`. Re-run after the hold: QR-4 PASS, 24,151 citations / 544 verdicts, `EXIT_RC=0`; index 0 missing of 544; genres 509 / 35 / 35. 44 titles published tonight.

