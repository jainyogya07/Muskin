# 2:15 AM — Handoff: agla session yahan se shuru kare

**Naya (30 Dec shaam): `docs/KYA_KYA_HAI.md`** — abhi tak ki poori list, naye models ke tools aur agla kadam. Wo is file ke section 5D ki jagah hai.

Is file ko padh ke tum bina purani chat ke kaam aage badha sakte ho. Pehle section 0 se 5 poore padho. Baaki zaroorat pe.

## Index
0. Quick start · 1. Project · 2. User ke saath kaise · 3. Abhi kya bana hai · 4. Repo ka naksha · **5. Ab kya karna hai** ·
6. Setup · 7. Bake aur art pipeline · 8. Dekhna aur test karna · 9. Engine · 10. Ghar ke coordinates · 11. Light groups ·
12. Standard camera views · 13. Story ke facts · 14. Assets ke source aur licence · 15. Galtiyan jo ho chuki · 16. Game link (artifact) · 17. Git

---

## 0. Quick start (pehle 10 minute)

```bash
# 1. Sahi branch? Saara kaam claude/funny-wozniak-481zai par hai. `main` par sirf design PDFs hain.
git fetch origin claude/funny-wozniak-481zai && git checkout claude/funny-wozniak-481zai
#    (agar session ne koi aur branch di hai: git checkout -B <us-branch> origin/claude/funny-wozniak-481zai)

# 2. Purane container ki cheezein wapas lao (~5-6 min, background mein chalao). Apna scratchpad folder do.
bash tools/setup.sh <tumhara scratchpad folder>

# 3. Game chalao
(setsid nohup npx vite --host 127.0.0.1 --port 5173 --strictPort > /tmp/vite.log 2>&1 &)
npm test          # aakhir mein "# pass 1" aur "# fail 0" hona chahiye (Vite chalna zaroori hai; ~30 s)
```

Phir: chat mein 2 line (Hinglish) mein batao ki kya shuru kar rahe ho, aur **section 5** se kaam uthao.

Padhne ka order: ye file → `docs/CONTRACT.md` (`src/` chhoone se pehle) → `docs/AGENT_GUIDE.md` (art niyam; uske andar ke
purane scratchpad/upload paths aur "git mat chalao" wala niyam sirf sub-agents ke liye tha) → `docs/SCRIPT.md` (poori story) →
design PDFs `01`–`07` (repo root; Read tool `pages` se, ya `pdftotext`).

---

## 1. Project

- **2:15 AM**: first-person web 3D horror game. Hero **Muskin**, 27. Raat ko ek haveli jaise mansion mein rukta hai; ghadi
  2:15 se aage nahi jaati; raat loop hoti hai aur har loop mein ghar zyada kharab hota hai.
- Story **lock** hai. Shaadi / Dulhan / Luci / Baaraat hata diye gaye — wapas mat laana. Final monster = original **Owner**;
  aakhir mein saare bhoot ek saath.
- Tech: Three.js 0.188 (WebGL2), Vite, plain ES modules, koi aur runtime library nahi. Models Blender (`bpy`) scripts se
  bante aur bake hote hain; textures KTX2; awaaz MP3.
- Chalna chahiye: M4 MacBook Air (bina fan — thanda rahe) aur phone (landscape).

## 2. User ke saath kaise kaam karna

- Hinglish (roman) mein, chhote aur seedhe jawab. Lamba kaam ho to beech mein batate raho kya mila / kya badla. Time relative
  batao ("kal", "2 ghante pehle"). Files dikhani ho to `SendUserFile` se bhejo; phone par padhte hain.
- Chahiye: **bahut high quality, realistic, cinematic, high detail**, koi glitch nahi, apni soch se naye features aur
  jumpscare. "Sab games se badhiya" jaisa vaada mat karo — jo sach mein hua aur check hua wahi bolo.
- **Order (user ka seedha instruction):** pehle SAARE assets banao (chhote-bade sab, poora ghar jod ke, playground, sab kuch,
  high realistic), **scenes baad mein**.
- Shuru luxury hota hai; pehli raat koi monster nahi; andar jaane par bhi pehle luxury; har loop mein dark.
- Kabhi health bar, map ya timer nahi. Zyadatar khamoshi.
- Teaser ban ke bhej diya gaya (30 s, 16:9). Reels wala version cancel. Teaser ke sources repo mein nahi hain (user ne
  "teaser ke alawa sab push karo" kaha tha).
- Teaser end card par user ne apni director credit line lagwayi thi. Game ke credits page par daalne se pehle poochh lo.
- Shuru mein user ne kaam "100 agents" mein baantne ko kaha tha (`docs/AGENTS.md`, purana plan). Agents mehenge hain —
  bina pooche mat chalao.
- Repo **public** hai: user ki reference photos (copyright wali ho sakti hain), personal details ya secrets kabhi commit mat karo.
  Reference photo chahiye to user se dobara upload karne ko kaho (wo sirf dekhne ke liye; game mein kabhi nahi).

---

## 3. Abhi kya bana hai

| Hissa | Halat |
|---|---|
| Loop 1–3 | khelne layak (s01–s21b), title se chapter chun sakte ho |
| Loop 4 | s22–s27 likhe hue; **s28 (Bandh darwaza) nahi likha**; end card abhi s27 ke baad |
| Loop 5–8, endings | nahi likhe (script `docs/SCRIPT.md`) |
| Kamre (final bake) | hall a/b, bedroom a/b, baithak a/b, kitchen, hidden corridor, studio, suite, sunroom, library, chapel, landing + seedhi, cinema, dining |
| Bahar | facade, grounds (gate, fountain, jhoole), yard, maze, highway, maidan (playground) |
| Kirdaar (rigged) | Frame-head, Furnace-head, Owner (naya coat, seene mein ghar), Dadi, purana mehmaan, naya hamshakl + aaina-Muskin, Carousel, bada Carousel, ghode, haath, 14 log + 3 aag wale chehre, Nurse, khidki wali aurat, boodha Muskin, ghar jitna Owner, teeno ek mein, badi aankh |
| Cheezein | weapons (axe, kaanta, cross, Garaj, sword Saans), loop4/relics props (forms, joote, topi, ghanti, chaabi…) |
| Gudiya ghar (doll house) | ban gaya — section 5A |
| Engine | culling, lightmaps + vertex light, thermal governor, post (haze, reflections, focus, grade), mirrors |
| Game link (artifact) | **purana** — naya car interior, Loop 4 aur naye assets usme nahi (section 16) |

Triangles (packed): hall_a ~300k, hall_b 318k, baithak a/b 399k/340k, bedroom a/b 351k/279k, kitchen 418k, library 498k,
chapel 175k, landing 438k, cinema 272k, dining 437k, corridor 100k, studio 160k, suite 348k, sunroom 202k, maidan 421k,
facade 166k, grounds 233k, yard 227k, maze 34k, highway 54k, carin 68k, carousel 133k (lo 61k), doll house 169k.

Tasveerein: `docs/pictures/` (khaas renders: `hall_quality_bar.jpg` = quality ka paimana, `gudiya_ghar.jpg`,
`playground_models.jpg`, `hathiyar_aur_kaagaz.jpg`, `naya_baithak.jpg`…), `docs/pictures/all/` (saare working renders).

**Kabhi check nahi hua** (mauka mile to karo): baithak_b, corridor, sunroom, maze ke final bake nazdeek se; brass/iron/oak_dark/
plaster/linen surfaces; peel wale kamre; scene bots s01, s02, s14, s14b/c, s17, s20, s21; naye kamron ke baad hall/bedroom/
lounge/kitchen/studio/suite wale scenes; s23–s26 ke bot pictures; maidan ke draw calls; `uses`/`full`/`click` aur phone checks.

---

## 4. Repo ka naksha

```
index.html, src/          game
  src/core/               app (frame loop, URL params), ctx, places (rooms, P.move), materials (shader, lightmaps),
                          cells (culling), player, input, audio, director, governor (thermal), post, rig, script (`s`)
  src/scenes/             index.js (order = WANT list), sNN_*.js, *kit.js (har kamre ke helpers), title.js
  src/actors/             carousel dadi framehead furnace guest hands owner walker
  src/fx/                 rain sky window mirror portraits tv hearth flames maze car jhoola sheet …
  src/fight/, src/ui/     combat (numbers: src/data/fight.json), UI
  src/data/               lines.json (141 voice lines), mat/{base,actors}.json (materials), same.json, tile.json, credits.json
public/                   m/*.glb + *.json + *_lm0/1.webp (41 models), tex/*.ktx2 (~310 MB), a/*.mp3 + manifest json
tools/art/                har model ka Blender script (ek file = ek kamra/cheez; upar docstring mein usage)
tools/art/cache/, hood.npz  simulated cloth (dobara banane mein bahut time lagta)
tools/setup.sh            naye container mein sab wapas lata hai (section 6)
tools/audio/              saari awaazein code se (voices.py = prototype Piper voices)
tools/scan/               real scanned furniture: get.py (lao), read.mjs (convert), ids.json (settings)
tools/*.mjs, *.sh         pack, textures, bundle, screenshot, bot, profiler, holes (section 8)
tools/lead/               chhote helper scripts (bake queue, pictures). setup.sh inhe $S/work/lead mein rakhta hai
dev/                      test pages (stage, views, actor pages) + bot (bot.js, walk.js)
docs/                     ye file, CONTRACT, AGENT_GUIDE, SCRIPT, pictures/
CREDITS.md                saare bahar ke assets aur licence (tools/credits.py banata hai)
```

---

## 5. Ab kya karna hai (is order mein)

Har cheez ke liye "pass" ka matlab: high-poly ya height map se detail, gol kinare, dhool/kharonch/daag, asli naap, 30 cm se bhi
sharp, peeche/neeche bhi bana, saaf/kharab/gothic teeno mein chale, phone ke liye sasta, budget ke andar. **Har cheez ko render
karke khud dekho** (saamne se, 30 cm se, torch light mein); pehla render kabhi final nahi.

### 5A. Gudiya ghar — HO GAYA
Final bake `public/m/dollhouse.*` (183k tris). Dono hisse (`front_l/r` + `glow_l/r`) apni hinge par ghoomte hain. Landing mein rakhna:
`ctx.places.get('dollhouse').move({x:-.4, y:8.647, z:6.06, scale:1/36, host:'landing'})`, landing ka `table` aur `flowers_dead` chhupao;
nodes `me_up` (upar dekhta chhota Muskin), `wardrobe` (chhoti almirah) scene chhupata/dikhata hai.
Script (`docs/SCRIPT.md` 393–399): throne ke raaste mein model; suite ke bahar chhota Muskin jhuka hua; asli darwaze par
giri almirah; ungli se chhoti almirah dhakelo to asli khiske, upar ceiling se vishaal ungli aati hai (uski apni); phir
Owner coat kholta hai, seene mein chhota ghar, har khidki roshan, andar chhota Muskin haath hilata hai; khidki jitni aankh.

### 5B. Ungli aur chhoti cheezein — HO GAYA
- **Dev jaisi ungli**: `tools/art/finger.py` → `public/m/finger.glb`, `src/actors/finger.js` (`createFinger(ctx)`; `.at(tip,yaw).bend(a,b,c)`,
  `.to(tip,sec,{bend,yaw})`, `.pressTo`). Tip jahan rakho wahin rehti hai. Chhed ke beech se nikalne ke liye: nakhoon player ki taraf
  `at(-.4,12.15,5.9; yaw 0).bend(4,8,6)`, pad (fingerprint) player ki taraf `at(-.4,10.95,6.35; yaw 180).bend(6,14,10)`; landing `ceil_ok` chhupao.
- **`tales.glb`** (`tools/art/tales.py`, `createThings(ctx,s,'tales')`): glasses, clipboard, fob + fob_h/min/s, strip5 + strip_eye + strip_open
  (`T.lit` roshni ke saamne, `T.blink`, `T.far` = aankh), cyc_* (5 hisse, pivot ke saath), doorkey, hat_0..2, teddy, env_0..8, env_heap,
  note215, truth (do taraf), band, framebit. Kaagaz: `textures14.py notes film5`.

### 5C. Bada Carousel (boss) — HO GAYA
Tasveerein: `docs/pictures/bada_carousel.jpg`, `carousel_ke_andar.jpg`, `bijli_ka_jaal.jpg`, `carousel_ka_pet.jpg`.
- **Boss** `tools/art/bigcar.py` (9.55 m; slide = reedh, jhoole = pasliyan, dome = kandha, bench = baazu, lakdi ka chehra).
  `python bigcar.py $S/raw/caro [--lo --name=bigcar_lo]` → `node tools/pack.mjs … --skin --less=.74 --err=.0008` (phone: `--less=.5 --err=.006`).
  Actor: `createCarousel(ctx,{big:true})` → `jawTo ribsTo doorsTo voltTo bulbsTo run riders pole`, `tear('spine'|'gym'|'bench', jagah)`,
  `mend()`, `await relics()` (pet ki cheezein: `car.kept.shoes/cap/bell/form`), `reach(s, jagah)`, `walkTo`, `eyes`, `ripple`.
- **4 khule ghode** `horse.py` → `src/actors/ghoda.js` `createHorse(ctx,{paint})`: `place show goTo stop rear fall up`, `pose`, `eye`, `volt`.
- **Ghoomte platform ke andar** place `ride` (`ride.py`; apna frame: beech 0, deck z 0). `src/fx/streaks.js` = bahar ka ghoomta hua
  maidan (panorama `tools/art/panorama.py`), `createWheel` (carousel.js) = 104 aankhon ka pahiya jo upar se jhuk kar dekhta hai.
  Light groups: 0 kinaare ke bulb, 1 beech ke bulb, 2 bahar ki raat, 3 bijli, 4 pole ki neeli aag, 5 takhton ke neeche laal.
  Start `pt.start`; ghode `horse_0..12` alag nodes hain (upar-neeche scene karta hai, dekho `dev/ride.js`).
  Phone: 183 draw / 254k tris zyada hai → har doosra ghoda + `things` chhupao.
- **Bijli** `src/fx/bolt.js` `createBolts(ctx)`: `strike(a, b)` asmaan se girti bijli, `web(jagah, R)` geeli zameen par neela jaal
  (zameen ka shader khud banata hai: `materials.js mWeb`, sirf `out` family ki jagahon par).
- Dev pages: `dev/carousel.html?big=1&…`, `dev/ghoda.html?web=.45&bolt=1`, `dev/ride.html?volt=&flash=1&horses=2`.
- `meta.air` (0..1) = jagah ki hawa mein kitni dhool chamakti hai (film.js).

### 5D. Kirdaar — ZYADATAR HO GAYA
**Kya bana, kaise bana aur kya bacha: `docs/KYA_KYA_HAI.md` (Hissa A section 7, poora Hissa B).** Bacha hai: Owner jo Muskin ka chehra
pehenta hai, chhota cycle par, gudiya ghar ka chhota parivaar. Neeche ki lines shuru ka plan hain:

Bina chehre wali Nurse; Maa / khidki wali aurat; Boodha Muskin (kitaab ke saath); Papa; bachchon ka group + sau haath;
"Chalne wala" (sirf joote — `boot_l/r` ban chuke); Farida + Furnace-head ke liye 2 chehre; mehmaan variants (palang ke neeche
haath wala); bada Owner (body = ghar: khidkiyan aankhein, seedhi reedh, darwaze haath) + khula coat jisme roshan chhota ghar
(`$S/raw/dh/front.pkl` dobara use); teeno monster ka fusion; laal cycle par 7 saal ka bachcha; Muskin/aaina behtar; doll house
ke gupt dining room ke liye chhota parivaar. Tools: `human.py` (apne log), `mh.py` (MakeHuman kapde/baal), dekho `guest.py`,
`dadi.py`. Skeleton/morph ke naam `docs/CONTRACT.md` mein.

### 5E. Aakhri jagahein
- Chhat-hin suite (kaala aasmaan, baarish **upar** girti hai).
- Khaali maidan: car (darwaza khula) + note.
- Dhoop wali gali: khaali plot, ek jhoola, laal cycle par bachcha (`story.py` `ST.cycle()`).

### 5F. Poora ghar ek saath ("Ghar ghoomo")
`P.move` + `ctx.places.gate(A,B,box,{sweep,open})` se sab kamre jodo; free-roam mode. Hall ka stub alag node `stub` (hall_a/b
dobara bake); maidan ↔ yard (yard ka `mgate` node aur paas ka `beyond` chhupao, collider `mgate` band); library/landing/dining
khidkiyon aur chapel oculus ke peeche raat ka aasmaan (`createNight` in `src/fx/window.js`).
Dhyan: upar/neeche wale kamre apne-apne frame mein hain (section 10); landing seedhi bedroom plan se overlap karti hai —
dono ek saath kabhi mat dikhao.

### 5G. Scenes (assets ke baad)
- **Loop 4 baaki**: `s28_*` "Bandh darwaza" (drawer: car key `s28_03` + lifafe `s28_01`; chup intercom; band main door `s28_04`;
  keyhole mein aankh `kh_blink`; throne, door key `kh_turn`; OWNER `s28_02`; end card). Voice lines record ho chuki hain.
  End card (`ctx.ui.end` + `score_title`) `s27_tootna.js` ke `finale` se s28 ke ant mein le jao (`finale` ko `s26` bhi
  import karta hai); s27 `'s28'` return kare. Design: s26 studio ke darwaze se shuru ho (player ≈(−1.45,12.6); `s22_01/02`
  wali lines aur `s.put([-1.2,2.75,0,60])` hatao — code mein pehle dekh lo). Kalava flag `ctx.flags.thread` s23 mein set hota hai.
  Painting cell 5 = asli game frame: `python textures8.py frame.png`.
- s23 polish: baat shuru hone se kalai wale pal tak axe neeche (`ctx.hands.stand('down')`), kamra/laal sweater kam chamkeela;
  yank, measuring, snip, wrist, leaving, `&back=1`, `from=dadi`, phone, death text kabhi test nahi hue.
- **Loop 5** (script ~303–325): "Teen baar bajao, inaam pao!" — dhadkan par teen chot, bijli zanjeer pighlati hai, Garaj
  neela. Part 1: slide kheencho, bench, jungle gym sookhe talaab mein hook ke saath; part 2: 4 ghode + bijli + neela jaal;
  part 3: platform ride, pole 10 kadam door, Carousel neela.
- **Loop 6** (326–392): Chalne wala (joote), bina chehre Nurse, kandhe ke peeche se haath, Farida Furnace-head mein, neela
  angaara, dil ka fuse (30 press).
- Loop 7–8 aur endings: section 13.

### 5H. Baad mein
Phone LOD (`tools/mini.mjs` error-based simplify — idea); 2:15 par kitaabein girna; lounge ki night plane `K.night.mesh` culled hone par
chhupao; `cells.mjs` baaki scenes par; in-game credits page (`src/data/credits.json`; naye fonts add karo: homemade-apple
Apache-2.0, kalam, caveat, reenie-beanie, la-belle-aurore OFL); na-istemaal textures hatao; asli planar mirrors; dining
khidki par tootta sheesha; pendulum; stag head ghoomna; s05 phone "Tap: Dekho" pill; `if (easy)` / `… if False else …`
bache hue code saaf (dining, fair_tex, playground, yard, grounds, garden, maidan, textures11, facade); site build + artifact.
Prototype Hindi voices non-commercial hain — release se pehle asli awaaz.

---

## 6. Setup (naye session mein)

Git mein sirf **final files** hain (`public/`). Source PNG, Blender venv, downloads, scans purane container mein the.
`bash tools/setup.sh <folder>` unhe wapas banata hai; har step dobara chalane par skip ho jata hai.

| step | kya | kahan se |
|---|---|---|
| node | `npm ci` | npm |
| venv | Python venv + bpy 5.3.1, numpy, scipy, numba, pillow… (versions pinned) | PyPI |
| ktx | `toktx` / `ktx` 4.4.2 | KhronosGroup release |
| tex | `$S/tex/*.png` — game ke KTX2 se wapas (~600 files) | repo |
| maps | carved height maps `*.npy` | apna code |
| cache | cloth simulation cache | repo |
| scan | 66 Amazon (CC BY) + 10 fitout (CC0) models | S3 / npm |
| flora | ped, jhaadi, ghaas, patthar (`.npz`) | npm mavrodiev |
| fonts | `.ttf` handwriting/signs | npm @fontsource |
| human | MakeHuman data (CC0) | npm / PyPI |
| helpers | `tools/lead/*` → `$S/work/lead` | repo |

**Zaroori:** art scripts mein ek purana path likha hai: `/tmp/claude-0/s/544605272764/scratchpad` (neeche `$S`).
setup.sh use tumhare folder ka link bana deta hai, isliye kuch edit nahi karna.

**Test (2026-12-30):** `node` step chhod ke baaki saare steps ek khaali folder mein chalaye: 76/76 models geometry aur
pictures tak byte-same (sirf `m.json` mein source path alag), flora 22/22 same, fonts aur MakeHuman files poori, saare
textures wapas. Phir purana scratchpad chhupa ke (`unshare -m` + bind mount) `dollhouse.py … --dry --fresh` sirf naye folder
se poora chala (lagbhag har kamra + Owner aur hamshakl actors; exit 0). Final bake naye setup se abhi nahi chalaya gaya.

**setup.sh se nahi milta** (zaroorat pade to):
- Texture banane wale sources (ambientCG/Poly Haven, Cooper Hewitt, paintings): sirf tab chahiye jab koi purana sheet
  `textures*.py` se dobara banana ho. `$S/tex` wale extracted PNG se **KTX2 dobara mat banao** (do baar compression).
- Voices: Piper models `vits-piper-hi_IN-{pratham,priyamvada,rohan}-medium.tar.bz2` (k2-fsa/sherpa-onnx releases) →
  `$S/dl/tts/`, phir `pip install onnxruntime`; `python tools/audio/voices.py <line ids>`. Baaki awaazein sirf numpy/scipy.
- Teaser/film pipeline (repo mein nahi).

`ffmpeg`, ImageMagick `identify`, `pdftotext`, Chromium + Playwright container mein pehle se hote hain
(`playwright install` mat chalao).

---

## 7. Bake aur art pipeline

```bash
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead
. $S/venv/bin/activate; cd tools/art; export TEXDIR=$S/tex        # import bpy HAMESHA mathutils se pehle
python landing.py landing $S/raw/quick --quick                   # --quick (~1-2 min) · --mid · bina flag = final (lamba)
cd ../..; node tools/pack.mjs $S/raw/quick/landing.glb public/m/landing.glb   # quantise + meshopt + landing.json
#   skinned mesh: --skin ; triangles kam: --less=0.8 ; --metres
T=4 $L/bk.sh FILE NAME [--quick|--mid] [OUTDIR]                  # bake + pack ek saath
```

FILE NAME jode: house hall_a|hall_b · suite suite · kitchen kitchen · baithak baithak_a|baithak_b · bedroom bedroom_a|bedroom_b ·
corridor corridor · studio studio · yard yard · facade facade · grounds grounds · maze maze · sunroom sunroom ·
road highway_loop|highway · car carin|highway_car · library library · chapel chapel · landing landing · cinema cinema ·
dining dining · maidan maidan · dollhouse dollhouse.
Loose cheezein: `python weapons.py OUT`, `relics.py OUT [names]`, `loop4.py OUT`, `jhoola.py OUT`; actors: `owner.py OUT [tex]`, …

- Bash tool ~2 min ke baad kaat deta hai: lamba kaam `setsid nohup … > log 2>&1 &` se, phir poll. Machine 4 cores — ek
  saath ek bada bake. Kai bake ho to `$L/q.sh` queue (`queue.txt` mein `FILE NAME full|--quick|--mid`).
- **Room API** (`room.py`, `kit.py`): `R = Room(name, lm_px)`; `R.lmap(geo.chart(id, fn2d), node)` = badi flat satah (light map);
  `R.vert(geo, node, origin)` = detail (vertex light); `R.light(kind,pos,power,group)` (group 0–5); `R.meta` = col, floor, pt,
  flames, probe_at…; hilne/khulne wali cheez = apna node, origin = hinge, aur `R.alt[node]≥1`. `Geo(V,F,UV,mat,crease)`:
  F **triangles** (quads → `relics.T3`); metres, z upar; `mv/rot/sc` **badal dete hain** (copy chahiye to `.copy()`).
- Wall frames `Wall(origin, x, n)`: W `([X0,y0,z],[0,1,0],[1,0,0])` · E `([X1,y1],[0,-1,0],[-1,0,0])` ·
  S `([X1,y0],[-1,0,0],[0,1,0])` · N `([X0,y1],[1,0,0],[0,-1,0])`. Furniture ka frame front −y; wall pe lagana: `.rot("x",-90)`.
- Colliders: `dict(b=[x0,y0,x1,y1],z=[z0,z1])`, `dict(c=[x,y,r],z=…)`, `dict(s=[x0,y0,x1,y1],t=.1,z=…)`; floors `dict(b,z,m)`,
  slopes `(b,z0,z1,ax,m)`. Player sabse ooncha floor leta hai jo ≤ uski height + .5.
- Materials: naam `X` → `public/tex/X_a/_n/_r.ktx2`; options `src/data/mat/base.json` / `actors.json`. Wallpaper utarna `a+b`,
  toota plaster `a^b`, narm mitti `a~b` (amount `R.mixf`, `R.dirtf`). `TILE` (kit.py) == `src/data/tile.json`.
- Libraries: `house` (walls, coffers, stairs, halls) · `lux` (sofa, chandelier, piano) · `joinery` (arches, bookcase, stairs) ·
  `props`, `windows`, `smalls` (SM; `SM.jar(h,r,mat)`), `paintings`, `scan.py` `Set(name,{key:(ID,px,opts)},size)` (naya kamra =
  nayi sheet + `base.json` mein `"s_x":{"repeat":false}, "s_x_leaf":{"tex":"s_x","side":2,"repeat":false}`), `cloth`,
  `human`, `mh`, `story` (ST), `playground` (PG), `maidan` (MD), `garden` (GD), `flora` (FL), `nature`, `food`, `ornament`, `mini`.
- Textures: `texlib.save` / naya `textures*.py` job → `_a` (sRGB), `_n` (GL normal), `_r` (R=AO G=rough B=metal) PNG `$TEXDIR`
  mein → repo root se `bash tools/textures.sh $S/tex public/tex name:colourpx:ormpx:normalpx`. Ye **pehle se bani ktx2 ko
  chhod deta hai** (pehle delete karo) aur `same.json` wale naam bhi (entry hatao). Ek saath do run mat chalao.
- Naya scanned furniture: id `tools/art/*.py` mein likho → `python3 tools/scan/get.py`. Catalogue dhoondhne ke liye
  `$L/abo_ix.py` + `$L/abo.py sheet out.jpg 8 "regex"` (listings/images metadata S3 se chahiye; purani paths andar likhi hain).
  `B07DB9638P` Blender crash karta hai. `B07XCTFG18` par brand text hai — badlo.

## 8. Dekhna aur test karna

```bash
# engine (asli renderer) mein kamra: contact sheet → $L/pic/NAME.jpg      (Vite chalna chahiye)
C=2 W=2400 $L/lk.sh NAME "placeA+placeB" "x,y,z,tx,ty,tz,fov;…" "film=2&hide=n1,n2&lights=0:1,1:.07"
#   aur switches: &sky=0|0.7  &wet=0  &rain=0  &move=name,x,y,z,turn,scale,host
# kamre ke andar camera rakho; lights= mein jo group nahi likha wo band ho jata hai. Naya glb dikhne ke liye: touch src/scenes/index.js
$L/gl.sh NAME "python expr" "cam" "to" [fov]     # Cycles studio look (ek cheez)
$L/pr.sh NAME FILE "name,dist,yaw,pitch,fov,lift;…"   # pack ki loose cheezein engine mein
python preview.py raw.glb out.jpg --cam=x,y,z --to=x,y,z --lights studio
python turn.py MODULE ROOM                        # ulti (andar ki taraf) satah dhoondho
node tools/holes.mjs PLACE --map=out.png          # kamre ki daraarein     node tools/backs.mjs PLACE out.jpg "views"
node tools/inv.mjs                                # har model ke tris/nodes/materials
X="--walk" W=1000 H=562 C=3 $L/p.sh NAME "scene=s02b&film=2&quality=2" SECONDS "t1,t2" ""     # bot khelta hai (phone: &phone=1 W=844 H=390)
node tools/play.mjs 'scene=s26&from=fight' 60 out.png      # bot; node tools/full.mjs s01 3600 OUTDIR = shuru se end card tak
node tools/uses.mjs                               # har scene kya load karta hai (bundle isse pack banata hai)
node tools/cells.mjs 'scene=s23' 30               # culling se kuch gayab to nahi      node tools/prof.mjs 'scene=s23' 30
node tools/click.mjs URL OUTPREFIX [phone]        # menu aadmi ki tarah click
npm test
```

URL: `?scene=s23&from=dadi` · `&phone=1` · `&film=0|1|2` · `&quality=0..3` · `&nopre` · `&stats` (perf panel, ya F9) · `&heat=20`
(20 min garmi test). Bot ka raasta `dev/walk.js` mein hai — naya scene likho to yahan bhi jodo.

Budget: M4 60 fps, 5 lakh tris, 120 draws, ek 1024 torch shadow; phone 30 fps, 1.8 lakh tris, 70 draws (phone LOD abhi nahi).

---

## 9. Engine (chhota reference)

- Frame: input → player → script → actors → combat → small → places → fx → hands → director → audio → ui → materials → post.
- Scene file: `export default {id,title,places,show,sounds,exposure,fog,async run(ctx,s){…}}`; `run` next id, `null` (title) ya
  kuch nahi (agla) return karta hai. `WANT` (`scenes/index.js`) mein jo file nahi, wo skip hota hai.
- `s`: `say(id,{at}) wait until loop tween after goal near looking use(node,label) cam cut fade sound card scare fx door put
  spawn at checkpoint keep remove`. Dialogue ids `src/data/lines.json`.
- Places: `ctx.places.load/show/cut/only/point/node`, `get(n).setLight/lightTo/flick/move/host`, `ctx.world.move/floor/blocked/solid/add`.
  Culling `src/core/cells.js` (`ctx.places.cells.off=true` se band). Outdoor family = front, yard, grounds, garden, facade,
  highway, playground, maidan, khet, lane, maze.
- `createNight(ctx,{x,y,z,w,h,dir,stump,P,group,storm}).flash(k)` · `createSky(ctx,{places,…}).flash()` ·
  `createGuest(ctx,'guest'|'double'|'aaina'|'dadi')` · `createThings(ctx,s,'loop4'|'weapons'|'relics')` (colour 0 = white) ·
  `fx/mirror.js` · `fx/portraits.js` · `createFlames(P)`.
- Rig ka forward −Z, left −X. Weapons: handle +y (Blender +z), origin = grip, edge +x. `ctx.hands` stances `actors/hands.js`.
- Niyam: frame mein allocation nahi, torch + ek flicker ke alawa dynamic light nahi, jumpscare ka sab kuch pehle se load,
  kuch bhi "pop" na ho, garam hone par pehle resolution girao (mesh/animation nahi).

## 10. Ghar ke coordinates

Blender/house frame: x east, y north, z up (three.js = x, z, −y). Yaw 0 = north, clockwise +. Eye 1.65, radius 0.30.
Ground floor frame:

- Hall x ±1.9, y 0…17.4 (hall_a 14.4), h 5.2 · Bedroom x −7.33…−3.17, y 0…4.4, h 3.4 (passage −1.9 tak y 2.25–3.25; W gupt
  panel `panel_w`) · Living room x 2.2…12.2, y 0…13, h 6.8 (E double door y 2.3–3.7) · Hidden corridor x −10.9…−2.17,
  y 3.9…11.2 (entry W y 4.05–4.85, bada frame W y 9.80–11.04, yard door x −10.9 y≈10.65) · Studio x −9.3…−2.62, y 9.6…15.6, h 3.9
  (cloak door W y 12.1–13.1) · Library door W y 5.72–6.92 · Seedhi arch + iron gate W y 7.46–8.76 (node `gate`).
- Bahar: yard x −31…4, y 4…25, ground −1.2 (back door N x 0, cellar hatch (−9.6,15.74)) · facade/lawn y<0 (gate y −24.7…−26.3,
  jhoole (−12.5,−17), fountain (0,−11.6)) · maze x 22–40.2, y −7…−22.6 (entry (19,−13.5), exit (33.7,−26.6)) · highway
  y≈−29…−30.3 · maidan x −36…12, y 25.4…67 (gate x −12±1.7; yard opening x −14.15…−9.85) · khaali jagah (naye kamre): x 3…10.2, y 13.3…20.8.
- Facade: GARDEN −1.2, UPPER 5.6, EAVES 10.4, RIDGE 20.2; centre x ±7.6 front y −.6; wings 9.2…18 y −1.6; links y 1.0; back y 15.8;
  portico y −5.4…−.6; balcony z 5.2–6.3; steps y −6.2; top 22.2.
- Landing: seedhi x −8.9…−2.2, y 3.7…9.1; half landing z 2.625; upper floor 5.25, ceiling 8.85; upper hall x −2.70…1.90,
  y .6…12.6; suite door N centre x −.4 (`door_su_l` (−1.299,12.63,5.255), `_r` (.499,…)); kitchen swing doors S x −.4
  (`door_ki_l/r`); cinema doors W y 10.9; mehmaan doors E `door_g0/1/2` y 2.25/7.0/10.3; fuse box E y 4.65; table (−.4,8.75,5.25;
  1.10×.72×.76) + `flowers_dead`; wardrobe (1.20,12.30,5.25); chandelier (−.4,6.6,8.66); broom cupboard `stair_cup`; `cart`.

Apne frame wale kamre (upar/neeche): kitchen x ±3.2, y −3.05…6.8 · suite x ±5, y −3.2…12.5, h 5.6 · sunroom x ±1.6, y 0…4.4 ·
library x ±5.5, y −2.5…15, h 7.6 · chapel x ±4, y −3.7…11 · cinema x ±4, y 0…11, h 4.65 (door (−2.4,0), floor z .62, 90° ghooma) ·
dining x ±3.6, y 0…7.5, h 3.45. Purane scenes room-frame ke numbers use karte hain — unhe mat badlo.

Maidan: centre (−12,45), talaab (−25.5,47); `MD.gate(rn,dead)`; nodes booth, puck/pad/gong/mallet, slide, dome, haathi,
see_plank, chakkar, riders, swingframe + swing_0..3, bench_0..3, tyre_swing, balloon, gate_l/r; points gate, start, slab, pond,
striker, pad, bell, mallet, booth, swing, slide, dome, rocket, haathi, speaker, tyre, stumps.
Yard: `mgate` node + collider, laal cycle (−21.6,14.6), kuan (−5.9,21.0). Grounds: slide (−22.6,−15.5) yaw 90, swings
±2.58/±.86 (laal `swing_3` x −9.92), rose arch (−4.75,−21.02), benches (9,−14), (−8.1,−16.9). Carousel khilauna
`RIDE=[-12.6,-21.7,-1.2,62]` r 1.78 (`yardkit.js`); s17 `ARCH [20.2,−13.5]` aur `ROUND` obstacle list mein naye slide/bench daalo.

## 11. Light groups

| kamra | 0…5 |
|---|---|
| Hall | 0–3 lamps (south→north), 4 moon, 5 living door |
| Bedroom | lamps, moon, hall, storm, storm |
| Baithak | strips, chandelier, lamps, TV, windows, fire |
| Suite | 0/1 candle stands, lamp, door lamps, moon, lightning |
| Kitchen | globes, hood, landing, fridge, night, tunnel |
| Studio | work, hallway door, –, sky, moon, lightning |
| Corridor | 0–2 bulb, cracks, hand prints, yard door |
| Library | lamps, candle wheels, fire, sconces, moon, lightning |
| Chapel | west candles, east, altar, tunnel, moon, lightning |
| Landing | sconces, chandelier etc, cinema sign / suite lamps, fuse glow, moon, lightning |
| Cinema | wall fans, bowls, work light, footlights, screen, yard door |
| Dining | chandelier, candles, fire, exit light (shuru 0), moon, lightning |
| Yard | back door, faint window, moon/sky, lightning, passage bulb |
| Grounds / facade / road / maze | lamps, windows, moon, lightning |
| Maidan | strings, park lamps, moon, lightning, striker/booth, blue fire (start [0,.8,1,0,0,0]) |
| Doll house | landing lamps, small lamps/windows, fires, gupt dining, cinema screen, suite ke peeche laal |

Light ka matlab: 2700 K garm = jhooti tasalli, 7500 K neela = sach, laal = Owner.

## 12. Standard camera views (eye z 1.62; `lk.sh` ke liye)

```
dollhouse  open  "0,-25,7,0,0,4.9,46;0,-46,16,0,0,3.4,44;0,-2.6,8.0,0,9,6.7,48;4.9,-5.2,5.6,4.9,3,4.2,58;-4.9,-5.5,5.6,-4.9,3,5.2,64"
           "film=2&hide=front_l,front_r,glow_l,glow_r,me_up,wardrobe&lights=0:.8,1:1,2:1,3:1,4:1,5:1"    band: "8,-34,9,0,0,4,40;-1.5,-9,3.6,0,3,2.2,50"
lounge     3.0,3.2,1.62,8.4,9.6,1.0,66;7.2,5.6,1.62,7.2,11.5,1.0,62;8.6,10.4,1.62,3.2,7.0,1.4,64   (dark: lights=0:.05,1:.12,2:.35,3:.1,4:.9,5:.9)
hall_b     0,.9,1.62,0,9,2.4,70
bedroom    -3.6,.5,1.6,-7.0,4.0,1.0,72        (hide bedding_slept,quilt_slept ya made)
kitchen    1.4,5.9,1.62,-2.2,.6,1.2,72        studio  -3.2,10.3,1.6,-8.0,14.6,1.0,68      suite  0,1.0,1.62,0,11.5,2.4,66
corridor   -2.5,4.6,1.6,-2.6,9.5,1.0,66       sunroom -.7,.35,1.6,.6,4.2,1.1,72           library 0,.9,1.62,0,14,3.0,72 (hide books_left,books_heap)
chapel     0,-3.4,3.45,0,3,.7,70              dining  0,.5,1.62,0,6.5,1.1,74 (lights 0:1,1:1,2:1,3:0,4:1)
landing    -2.45,8.1,1.62,-8.2,6.7,3.9,72;-.4,1.1,6.87,-.4,12.6,6.5,66   (x ≤ −2.35 ground floor par; hide ceil_broken,rubble)
cinema     -2.4,.7,2.25,.6,10.9,2.0,74        (hide door_yard ya brickup)
grounds    "grounds+facade" 0,-17.4,.42,0,0,3.4,76;-6.5,-20.8,.42,-13.5,-15.5,-.6,72   "film=2&lights=0:1,1:1,2:1,3:0&sky=0"
road       "highway_loop" -26,-32,.0,30,-31,.6,60   lights=2:1,3:.12
yard       -18.6,10.65,.42,-27.4,15.6,.2,74   lights=0:1,1:.6,2:1,3:0,4:.6
maidan     -12.2,26.4,.42,-11.6,45,.7,72      lights=0:1,1:1,2:1,3:0,4:1
```

---

## 13. Story ke facts (props aur scenes ke liye)

Poori story `docs/SCRIPT.md`; PDF 03.
- Sach: 2:15 par hospital mein paida hua bachcha, nurse ginti hai "Ek. Do. Teen."; aakhri line "Saans aa gayi. Time likho. Do solah."
  Poora form: "Naam: Muskin … Haar maanne ke bahaane bahut the. Saans ek hi thi."
- Sword **Saans** (golden frame ka tukda + carousel steel + neela angaara; dhadkan ke saath chamakta) chapel altar par banti hai;
  bachche Kaanta aur Garaj landing par wapas ghaseet laate hain; Owner ka axe sheeshe jaisa tootta hai.
- Script lines: yard 175–215 · khidki wali aurat ~283–290 · cinema 292–303 (film mein ceiling ke kone se khud khiladi,
  peechhe koi baitha; brick-wall frame kata; extra kaala frame safed dot = palak jhapakti aankh) · axe fight 400–418 ·
  chhat-hin suite ~478–493 · dining aur endings 495–553.
- Dining: achanak sab garam, saaf kapde; ek kursi khaali; saamne door key; ek laal cycle. **Ending A** baith jaata hai, sab
  taali, camera darwaze se peechhe · **Ending B** sab gayab, khaali maidan + car + note · **Ending C** khidki par aurat, haath
  sheeshe par, sheesha tootta hai, darwaza khulta hai, safed roshni.
- Niyam: "Har darwaza asli taraf khulta hua banaya hai. Jumpscare ki line isi pe tiki hai, ise badalna mat."

## 14. Assets ke source aur licence

Sirf saaf free licence: CC0, CC BY (credit ke saath), MIT/OFL/Apache. Share-alike, non-commercial, "personal use" kabhi nahi.
Jo use ho wo art script mein naam ke saath, phir `python tools/credits.py` → `CREDITS.md`.

- Amazon Berkeley Objects (CC BY 4.0) furniture · Poly Haven via npm `fitout-assets` (CC0) · npm `com.mavrodiev.asset-library`
  (plants: LOLIPOP @lolipop_1707 CC BY 4.0; stones: rubberduck CC0) · npm `aframe-enviropacks` (CC0) · Smithsonian Cooper Hewitt
  wallpapers (CC0) · SAAM paintings (CC0) · MakeHuman via npm `ara3d-data`, `makehuman-data`, pip `makehuman` (CC0; shoes 01/04
  achhe, 03 loafer; 02/05/06 sneakers brand jaise — mat lo) · ambientCG (CC0) · HDRI Haven (CC0) · @fontsource fonts.
- Smithsonian 3D (CC0): insaani avshesh, nudity, religious figures, asli chehre chhodo. Google Scanned Objects (CC BY-SA),
  Quixel, bina-licence cheezein mat lo. Koi Marvel/film ka music, naam, logo, footage nahi.

## 15. Galtiyan jo ho chuki (dobara mat karna)

- `Geo` ko triangles chahiye; `.sc(a,b,c)` teen number; `import bpy` mathutils se pehle; MakeHuman targets delta-coded;
  `T.voronoi(seed,n)` mein n = points; `tube` ki radius list = points jitni (band tabhi jab aakhri point = pehla).
- `lathe`/swept cheez andar se bahar bani ho to flip; ulti satah game mein dikhti hi nahi (`turn.py`, `backs.mjs`).
- Ek jagah do satah (coplanar) = flicker. Peeche wali panel ke liye hole kaato.
- Flat scan par `fine(g,.05)` chahiye vertex light ke liye; `less()` ke baad chhota `fine()` phatta hai.
- Plaster mix ko 0/1 ki taraf push karo; `smalls` sheet mein `pnt_g` cell nahi hai; stick/needle ke liye `far`, needles +y.
- Quantised positions → shader mein `uQ`. `R.meta["walk"]` list hai. `turn.py` eye ≤ 1.8.
- `post.set({tint:null})` crash; `S.night.strike` nahi hai → `.flash(1)`; `P.flick` array hai; `P.used[g]` sirf un groups ke
  liye jinme metadata lamp ho.
- Alias textures ek hi baar follow hote hain. `textures.sh` sirf repo root se, ek baar mein ek.
- Scene ke positions house numbers; jo cheez chalti/khulti hai uska apna node aur sahi origin (light map nodes hil nahi sakte).

## 16. Game link (artifact)

User isi se phone/Mac par khelta/khelti hai: is account ka artifact **"2:15 AM"** (sirf owner; `list_artifacts` se dhoondho;
poster aur story doc wale alag artifacts hain — mat chhedo). Update:
`node tools/uses.mjs` → `npx vite build` → `node tools/bundle.mjs` → `site/` → `list_files` se compare → `publish_files`
(≤256 files, 32 MB/file, 64 MB/call; packs pehle, `index.html` + JS aakhir mein; purani files `remove`; `base_version` do).
Kehna "artifact update kiya" — "publish" nahi. Dusre account se ye artifact update nahi ho sakta (naya banana padega).

## 17. Git

- Branch: `claude/funny-wozniak-481zai` (public repo `jainyogya07/Muskin`). `main` peeche hai. PR ya main mein merge sirf user
  ke kehne par.
- Commit message seedha English; sirf session ke diye attribution lines.
- `.gitignore`: node_modules, dist, site, __pycache__. 100 MB se badi file GitHub nahi leta.
- Kaam ke chhote-chhote commits karo aur push karte raho (container kabhi bhi ja sakta hai).

**Naya naksha (v2):** `docs/naksha/` dekho (scripts `tools/naksha/`). Left/right wing, bathrooms aur tehkhane ke naye kamre abhi sirf naksha mein hain, 3D baaki. User ke pasand/badlav pooch kar hi 3D shuru karo. Dhyan: bahar ka bana hua facade 36 m chauda hai, naksha mein ghar ~72 m hai, aur Muskin ke bedroom mein bathroom ka naya darwaza chahiye.
