# 100 agents: kaun kya banata hai

Teams aur ginti `07 Asset list aur build plan` PDF se. **Ek agent, ek file.** Hissa 1 aur 2 pehla khelne wala tukda hai.

Kul 100: Hissa 1: 12, Hissa 2: 32, Hissa 3: 21, Hissa 4: 30, Hissa 5: 5


## A. Art bible aur quality check (4)

| # | Hissa | Kaam | File |
|---|---|---|---|
| A1 | 1 | Shared guide: naap, material, light ke rang, file rules (lead) | `docs/AGENT_GUIDE.md` |
| A2 | 1 | Poora ghar grey-box, asli naap, 17 rooms, darwaze, collision | `tools/art/graybox.py` |
| A3 | 2 | Quality check: rooms aur props, 10 sawaal | `docs/qa/rooms.md` |
| A4 | 2 | Quality check: monster, haath, portraits | `docs/qa/characters.md` |

## B. Ghar (15)

| # | Hissa | Kaam | File |
|---|---|---|---|
| B1 | 2 | Ghar ka saamna: portico, khidkiyan, balcony, seedhi | `tools/art/facade.py` |
| B2 | 3 | Chhat, chimney, side aur peeche | `tools/art/facade_back.py` |
| B3 | 2 | Driveway, gate, deewar, ped, jhaadi, 4 jhoole, slide | `tools/art/grounds.py` |
| B4 | 2 | Portrait hallway, dono roop, tickets, phool, namak, toote frame | `tools/art/house.py`, `props_hall.py` |
| B5 | 2 | Muskin ka bedroom | `tools/art/bedroom.py` |
| B6 | 3 | Library aur study | `tools/art/library.py` |
| B7 | 3 | Living, dining, baithak (3 roop) | `tools/art/living.py` |
| B8 | 3 | Landing, seedhi, cloakroom | `tools/art/landing.py` |
| B9 | 3 | Kitchen | `tools/art/kitchen.py` |
| B10 | 3 | Art studio | `tools/art/studio.py` |
| B11 | 3 | Cinema, guest suite, sunroom | `tools/art/cinema.py` |
| B12 | 3 | Master suite, dressing, bath | `tools/art/master.py` |
| B13 | 4 | Chapel vault | `tools/art/chapel.py` |
| B14 | 2 | Hidden corridors A aur B | `tools/art/corridor.py` |
| B15 | 2 | Yard (pehle axe wala hissa), phir playground, hedge maze | `tools/art/yard.py` |

## C. Doors aur windows (4)

| # | Hissa | Kaam | File |
|---|---|---|---|
| C1 | 2 | 3 khidki design, bahar aur andar | `tools/art/windows.py` |
| C2 | 3 | Study ka sunehri naqqashi darwaza, library ka leaded glass | `tools/art/doors_hero.py` |
| C3 | 3 | Throne ka chamda darwaza, raaz panel, lohe ka cinema door | `tools/art/doors_misc.py` |
| C4 | 4 | Chapel ka pathar darwaza, landing ki 2.8 m khidki | `tools/art/doors_stone.py` |

## D. Furniture aur props (14)

| # | Hissa | Kaam | File |
|---|---|---|---|
| D1 | 2 | Car bahar se, highway, sadak ke ped | `tools/art/car.py` |
| D2 | 2 | Car andar se: dashboard, seatbelt, mirror, phone, Maa ki photo | `tools/art/car_in.py` |
| D3 | 2 | Bed, lamp, intercom, ghadi, drawer, lifafe, bag | `tools/art/props_bedroom.py` |
| D4 | 2 | Hallway ki 14 oil paintings, khaali aur aankh-khuli roop | `tools/art/paint.py` |
| D5 | 3 | Library ke 48 props | `tools/art/props_library.py` |
| D6 | 3 | Living room ke 52 props | `tools/art/props_living.py` |
| D7 | 3 | Dining aur baithak ke props | `tools/art/props_dining.py` |
| D8 | 3 | Kitchen ke 44 props, 6 jars | `tools/art/props_kitchen.py` |
| D9 | 3 | Studio aur cinema ke props | `tools/art/props_studio.py` |
| D10 | 3 | Paudhe, latakti kursi, guest bed | `tools/art/props_sunroom.py` |
| D11 | 3 | Throne, gudiya ghar | `tools/art/props_throne.py` |
| D12 | 3 | Dressing, bath, cloakroom props | `tools/art/props_bath.py` |
| D13 | 4 | Chapel props, altar, bench | `tools/art/props_chapel.py` |
| D14 | 3 | Jungle gym, Taakat Aazmao, talaab, laal cycle | `tools/art/props_yard.py` |

## E. Monsters (15)

| # | Hissa | Kaam | File |
|---|---|---|---|
| E1 | 2 | Frame-head: jism, coat, 30 sili tasveerein | `tools/art/framehead.py` |
| E2 | 2 | Frame-head: sunehra frame aur 13 chehre | `tools/art/framehead_head.py` |
| E3 | 2 | Frame-head: harkat, chaal, hook ki chain | `src/actors/framehead.js` |
| E4 | 4 | Carousel mesh | `tools/art/carousel.py` |
| E5 | 4 | Carousel pahiya, 100 aankhein | `tools/art/carousel_wheel.py` |
| E6 | 4 | Carousel harkat aur AI | `src/actors/carousel.js` |
| E7 | 4 | Furnace-head mesh | `tools/art/furnace.py` |
| E8 | 4 | Furnace-head aag aur 9 chehre | `tools/art/furnace_head.py` |
| E9 | 4 | Furnace-head harkat aur AI | `src/actors/furnace.js` |
| E10 | 4 | Owner chehra, chaabi daant | `tools/art/owner_head.py` |
| E11 | 4 | Owner suit, seene ka ghar | `tools/art/owner.py` |
| E12 | 4 | Owner harkat aur AI | `src/actors/owner.js` |
| E13 | 4 | Owner asli roop: mesh | `tools/art/owner_true.py` |
| E14 | 4 | Owner asli roop: teeno jude hue | `tools/art/owner_merge.py` |
| E15 | 4 | Owner asli roop: harkat, 4 phase | `src/actors/owner_true.js` |

## F. Bhoot (7)

| # | Hissa | Kaam | File |
|---|---|---|---|
| F1 | 2 | Insaan ka base mesh aur haddiyan, sab isi se banenge | `tools/art/human.py` |
| F2 | 2 | Purana mehmaan: 3 mesh, muskurahat, kursi | `tools/art/mehmaan.py` |
| F3 | 4 | Hamshakl aur Boodha Muskin | `tools/art/ghost_muskin.py` |
| F4 | 4 | Khidki wali aurat aur Nurse | `tools/art/ghost_women.py` |
| F5 | 4 | Dadi | `tools/art/ghost_dadi.py` |
| F6 | 4 | Joote, haath, jhoole wala bachcha, pram | `tools/art/ghost_small.py` |
| F7 | 4 | Saare bhoot ek saath, 90 second | `src/scenes/s46_all.js` |

## G. Muskin aur hathiyar (4)

| # | Hissa | Kaam | File |
|---|---|---|---|
| G1 | 2 | Dono haath, jacket, watch, sab pose | `tools/art/hands.py` |
| G2 | 2 | Axe, torch, Kaanta | `tools/art/weapons.py` |
| G3 | 4 | Garaj, thunder hammer | `tools/art/garaj.py` |
| G4 | 4 | Saans, sword | `tools/art/saans.py` |

## H. Lighting aur effects (6)

| # | Hissa | Kaam | File |
|---|---|---|---|
| H1 | 1 | Lightmap groups, torch, post, glow (lead) | `src/core/materials.js` |
| H2 | 2 | Baarish, bijli, geela sheesha | `src/fx/weather.js` |
| H3 | 2 | Mombatti, dhuan, dhool, sheesha chatakna, namak | `src/fx/small.js` |
| H4 | 2 | Tasveer pighalna, aankh khulna, frame tootna | `src/fx/portraits.js` |
| H5 | 4 | Aag aur blackout | `src/fx/fire.js` |
| H6 | 4 | Loop 8: chhat gayab, ghar ka badalna | `src/fx/house.js` |

## I. Sound (7)

| # | Hissa | Kaam | File |
|---|---|---|---|
| I1 | 1 | Audio engine, 3D, goonj, mix, dhadkan | `src/core/audio.js` |
| I2 | 2 | Muskin aur ghar ki awaazein | `tools/audio/house.py` |
| I3 | 2 | Baarish, bijli, car, jhoola | `tools/audio/outside.py` |
| I4 | 2 | Frame-head, hathiyar, mehmaan | `tools/audio/framehead.py` |
| I5 | 2 | Dialogue ki awaazein | `tools/audio/voices.py` |
| I6 | 2 | Music, jumpscare, Owner, intercom | `tools/audio/score.py` |
| I7 | 4 | Carousel, Furnace, baaki bhoot | `tools/audio/monsters.py` |

## J. Gameplay code (8)

| # | Hissa | Kaam | File |
|---|---|---|---|
| J1 | 1 | Core loop, chalna, collision, jagah, scene script (lead) | `src/core/app.js` |
| J2 | 1 | Controls: laptop aur phone touch | `src/core/input.js` |
| J3 | 1 | Haathapai ke rules, saans, chot, difficulty | `src/fight/combat.js` |
| J4 | 1 | Haddi animation library, IK, pair jamana | `src/core/rig.js` |
| J5 | 1 | Director, chhupna, darr meter, save, loops | `src/core/director.js` |
| J6 | 2 | Frame-head ki 3 phase ladai | `src/fight/framehead.js` |
| J7 | 4 | Puzzles: jars, film, tickets, talaab | `src/fight/puzzles.js` |
| J8 | 4 | Carousel, Furnace, Owner ki ladai | `src/fight/bosses.js` |

## K. Optimisation (4)

| # | Hissa | Kaam | File |
|---|---|---|---|
| K1 | 1 | Garmi ka governor, quality auto, fps panel | `src/core/governor.js` |
| K2 | 2 | Budget check: triangles, draw call, download | `tools/budget.mjs` |
| K3 | 3 | Room streaming | `src/core/stream.js` |
| K4 | 4 | Phone pass | `docs/qa/phone.md` |

## L. Story, cutscenes, UI (6)

| # | Hissa | Kaam | File |
|---|---|---|---|
| L1 | 1 | Menu, settings, subtitles, hatheli, notes | `src/ui/ui.js` |
| L2 | 2 | Highway cutscene, ghar tak, pehli raat | `src/scenes/s01-s03` |
| L3 | 2 | Loop 1 aur Loop 2 ke scenes | `src/scenes/s04-s14` |
| L4 | 2 | Teen portraits, Frame tootna | `src/scenes/s26-s27` |
| L5 | 4 | Loop 3, 4, 5 ke scenes | `src/scenes/s17-s35` |
| L6 | 4 | Loop 6, 7, 8 aur teen endings | `src/scenes/s36-s52` |

## M. Testing (6)

| # | Hissa | Kaam | File |
|---|---|---|---|
| M1 | 1 | Test tool: apne aap khelne wala bot, screenshots | `tests/` |
| M2 | 5 | Laptop: Arrival se Loop 2 | `docs/qa/t2.md` |
| M3 | 5 | Laptop: Loop 3 se 5 | `docs/qa/t3.md` |
| M4 | 5 | Laptop: Loop 6 se 8, teeno endings | `docs/qa/t4.md` |
| M5 | 5 | Phone: poora game | `docs/qa/t5.md` |
| M6 | 5 | Balance aur garmi | `docs/qa/t6.md` |
