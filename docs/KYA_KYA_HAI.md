# 2:15 AM — Kya kya hai (30 December 2026)

Is file mein do hisse hain:

- **Hissa A** sabke liye: game mein abhi kya kya bana hai, naya kya aaya, kya baaki hai, kaise dekhein.
- **Hissa B** agle Claude ke liye: naye models ke tools, dobara banane ka tareeka, code ke naam.

Kaam aage badhane ka poora plan `docs/HANDOFF.md` mein hai. Poori story `docs/SCRIPT.md` mein.

---

# Hissa A

## 1. Ek nazar mein

| Cheez | Kitni |
|---|---|
| Scenes (khelne wale + cutscene) | 31 likhe hue (Loop 1 se Loop 4) |
| Ghar ke andar ki jagahein | 17 |
| Bahar ki jagahein | 7, aur gaadi ka andar |
| 3D model files | 90 (182 MB, kul 94 lakh triangles) |
| Texture sets | 257 |
| Awaaz files | 610, aur 141 dialogue lines |
| Naye log is baar | 19 (3 ke sirf sar, aag ke liye) |

**Kahan tak khel sakte ho:** Loop 1, 2, 3 aur Loop 4 ki fight tak. Loop 5 se 8 aur endings abhi nahi likhe. Pehle saare
models ban rahe hain, scenes uske baad (yahi tay hua tha).

## 2. Is baar naya kya bana

Tasveerein `docs/pictures/` mein. "Kholo" wale page dekhne ka tareeka section 8 mein.

| Kya | Kaisa hai | Tasveer | Kholo |
|---|---|---|---|
| **Gudiya ghar** (final) | Poori haveli chhoti si, andar kamre, dono taraf khulta hai | `gudiya_ghar.jpg` | – |
| **Badi ungli** | Chhat se nikalti Muskin ki apni ungli, 36 guna badi | `badi_ungli.jpg` | – |
| **Chhoti cheezein** | Chashma, clipboard, nurse ki ghadi, film ki reel, laal cycle, chaabi, topiyan, teddy, lifafe, notes | `chhoti_cheezein_1.jpg` | `dev/props.html` |
| **Bada Carousel (boss)** | 9.5 m. Slide uski reedh, jhoole pasliyan. Pet mein bachchon ki cheezein | `bada_carousel.jpg` | `dev/carousel.html?big=1&place=maidan&at=-12,45&yaw=180&cam=-12.4,34,1.2&to=-12,45,4.6&fov=58` |
| **Khule ghode** | 4 lakdi ke ghode jo pole se utar aaye | `carousel_ke_andar.jpg` | `dev/ghoda.html` |
| **Ghoomte jhoole ke andar** | Poori ghoomti jagah, 104 aankhon ka pahiya upar se dekhta hai | `carousel_ke_andar.jpg` | `dev/ride.html` |
| **Bijli** | Aasmaan se girti bijli, geeli zameen par neela jaal | `bijli_ka_jaal.jpg` | `dev/ghoda.html?web=.45&bolt=1` |
| **14 naye log** | Papa, Maa, Dadi, boodha Muskin, chhota Muskin, 4 bachche, 3 purane mehmaan, Nurse, khidki wali aurat. Kapde asli silai aur girne ki simulation se | `naye_log.jpg` | `dev/guest.html?name=papa` |
| **Aag mein 3 chehre** | Farida (chashme wali), Arthur, Kabir; Furnace-head ke andar, laal, baingani ya neeli aag | `aag_mein_chehre.jpg` | `dev/heads.html` |
| **Nurse** | Chehra nahi hai. Bijli chamakne par paas aati hai, clipboard par ginti | `nurse_maa_boodha.jpg` | `dev/cast.html?who=nurse` |
| **Khidki wali aurat** | Sheeshe par haath maarti hai, haathon ke nishaan rehte hain | `nurse_maa_boodha.jpg` | `dev/cast.html?who=maa` |
| **Boodha Muskin** | Kitaab padhta hai, panne palat-ta hai, hansta hai | `nurse_maa_boodha.jpg` | `dev/cast.html?who=boodha` |
| **Chaabi wale daant** | Muskurane par daant ki jagah chaabiyan | `chaabi_wale_daant.jpg` | `dev/guest.html?name=maat&keys=1&smile=1&jaw=.45` |
| **Chalne wala** | Sirf joote chalte hain, insaan nahi dikhta | – | `dev/cast.html?who=boots` |
| **Sau haath** | Zameen aur almirah se nikalte bachchon ke haath, palang ke neeche mehmaan ke | `sau_haath.jpg` | `dev/cast.html?who=reach` |
| **Peeche se haath** | Kandhe ke peeche se aata teesra haath | `peeche_se_haath.jpg` | `dev/hands.html?third=1` |
| **Owner ka naya coat** | Coat darwaze ki tarah khulta hai. Seene mein yahi ghar, har khidki roshan, andar chhota Muskin haath hilata hai. Khidkiyan tod sakte hain | `owner_seene_mein_ghar.jpg` | `dev/owner.html?coat=1&cam=0,6.6,1.6&to=0,9,1.75&fov=50` |
| **Khidki jitni aankh** | Putli ki jagah chaabi ka chhed, jhapakti hai | `khidki_jitni_aankh.jpg` | `dev/bigeye.html` |
| **Owner, ghar jitna bada** | 17 m (sirf kamar se upar). Khidkiyan aankhein, darwaza munh, kamre pasliyan, seedhi reedh, jhoomar dil | `owner_ghar_jitna.jpg` | `dev/maalik.html` |
| **Teeno raakshas ek mein** | Carousel ke pair, Furnace-head ka jalta seena, Frame-head ke 13 chehre. 7 m | `teeno_raakshas_ek.jpg` | `dev/teeno.html` |
| **Naya Muskin** (2 roop) | Rota hua hamshakl aur aaine wala. Geeli jacket, peeche hood, maathe par geele baal | `naya_muskin.jpg` | `dev/guest.html?name=double` |

Ek purani galti bhi pakdi gayi: Carousel ke toote hisse turant wapas jud jaate the. Ab toot kar gire rehte hain.

## 3. Scenes jo ban chuke

- **Shuruaat:** highway par gaadi · ghar tak · pehli raat ka luxury drawing room (koi raakshas nahi) · pehli neend
- **Loop 1:** mehmaan · hallway · namak · kitchen · umar ki line · hamshakl
- **Loop 2:** laal kamra aur nursery · TV wala · Frame-head · tasveer ban jao · haathapai · yard aur kulhaadi · throne · bhaago
- **Loop 3 (Jhoola):** kamra · khaali pram · yard aur Carousel · bhool bhulaiya · gaadi · girna · subah
- **Loop 4 (Umeed):** neela phool · Dadi · aaina · aaine wala Muskin · poori fight · Frame tootna

## 4. Jagahein

- **Andar (17):** hall (saaf aur kharab), bedroom (saaf aur kharab), drawing room (saaf aur kharab), kitchen, chhupa corridor,
  studio, Owner ka suite, sunroom, library, chapel, landing aur seedhi, cinema, dining room, gudiya ghar
- **Bahar (7):** haveli ka saamna, saamne ka bagh, peeche ka yard, bhool bhulaiya, highway, playground (maidan), ghoomte jhoole ka andar
- **Gaadi ka andar** alag se bana hai

## 5. Raakshas aur log

- **Raakshas:** Frame-head, Furnace-head, Carousel, bada Carousel, 4 ghode, Owner, ghar jitna Owner, teeno ek mein, badi aankh,
  Nurse, khidki wali aurat, chalne wala, sau haath
- **Log:** Dadi, purana mehmaan, hamshakl, aaine wala Muskin, boodha Muskin, chhota Muskin, Papa, Maa, 4 bachche, 3 purane
  mehmaan, Farida, Arthur, Kabir

## 6. Hathiyar aur cheezein

- **Hathiyar:** kulhaadi (aur 15 tukdon mein tooti hui), hook, zanjeer, cross, kursi, hathauda "Garaj", talwaar "Saans"
- **Story ki cheezein:** angaara, raakh, pole, forms, bachche ki drawing, purani kitaab, ghanti, topi, joote, chaabiyan, kalava,
  adhoora sweater, phool, pram, chhatri, cycle, 2:15 wala note
- **Effects:** baarish, bijli, aag, bhaap, dhund, geela farsh, asli aaina, toot-ta sheesha, TV, film jaisa rang

## 7. Kya baaki hai (isi order mein)

1. **Kirdaar ke aakhri kaam:** Owner jo Muskin ka chehra pehen leta hai (har mukke par sheeshe jaisa chatakta hai) · laal cycle
   par chhota Muskin, peeche Papa · gudiya ghar ke dining room ke liye chhota parivaar
2. **Aakhri jagahein:** bina chhat ka suite (baarish upar girti hai) · khaali maidan mein gaadi aur note · dhoop wali gali
3. **Poora ghar ek saath jod kar "Ghar ghoomo" mode**
4. **Scenes:** Loop 4 ka aakhri (Bandh darwaza), Loop 5, 6, 7, 8 aur endings, unki awaazein
5. **Aakhri safai:** phone ki speed, credits, game ka naya link

### Jo abhi check nahi hua (seedhi baat)

- Asli M4 Air aur asli phone par speed. Abhi sirf ginti (triangles, draw calls) budget ke andar rakhi hai; ghoomte jhoole ka
  andar phone ke liye abhi bhaari hai.
- Naya Muskin abhi sirf test page par dekha hai. Purane scenes (hamshakl, bhaago, aaina, Dadi) mein use khud nahi dekha.
- Owner ke naye kapde uske purane scenes mein (hamshakl, throne, bhaago, frame tootna) nahi dekhe.
- Teeno wala raakshas aur ghar jitna Owner asli jagah ki roshni mein nahi dekhe; unki jagah (bina chhat ka suite) abhi bani nahi.
- Hindi awaazein sirf prototype hain. Unka licence bechne ke liye nahi hai, release se pehle asli awaaz chahiye.
- Game ka purana online link ab bhi purana version dikhata hai.

## 8. Apne Mac par kaise dekhein

```bash
git clone https://github.com/jainyogya07/Muskin && cd Muskin
git checkout claude/funny-wozniak-481zai      # pehle se clone hai to:  git pull
npm install
npm run dev
```

- Poora game: `http://localhost:5173/`
- Ek ek model: `http://localhost:5173/` ke aage upar ki table wala naam lagao, jaise `http://localhost:5173/dev/teeno.html`.
  Upar ke saare page bina error ke khulte hain. Khulne mein kuch second lagte hain.

## 9. Kahan kya rakha hai

| Folder | Kya |
|---|---|
| `src/` | Game ka code (scenes, raakshas, effects) |
| `public/m`, `public/tex`, `public/a` | Models, textures, awaazein |
| `tools/art/` | Har model ki Blender script |
| `dev/` | Ek ek cheez dekhne wale page |
| `docs/pictures/` | Khaas tasveerein. `all/` mein saari working tasveerein, naye wale `all/lead_30dec/` mein |
| `docs/HANDOFF.md` | Agle session ka poora plan |
| `docs/SCRIPT.md` | Poori story |

---

# Hissa B — agle Claude ke liye

Pehle `docs/HANDOFF.md` padho, uske section 5D ki jagah ye hissa dekho. `$S` = scratchpad, `$L` = `$S/work/lead`
(`tools/setup.sh` helpers wahin rakhta hai). `raw/` ke GLB git mein nahi hain; packed models `public/m` mein hain.

## B1. Log banana (`human.py` → `tailor.py` → `people.py` → `cast.py`)

- `cast.py` mein `WHO` = har insaan ki recipe: `h` (umar, wazan, kad, seed), `tone`, `skin` (blush, circles, veins, wet, dirt),
  `eye`, `base` (chehre ka mood), `channels` J/S (khulta munh, muskaan), `dress` (function), `hair`, `fur` (bhauhein, daadhi, geele
  baal), `pose`, `hands`, `limbs`. `clothes="double"` = kisi aur ke kapde aur unki picture baantna.
- `tailor.py`: `cut(h, "jacket")` (tee, jeans, shirt, trousers, jacket, ftee, shorts, longtee), `Tailor.put` kapda girata hai
  (khud se nahi takrata), `sheet` ek picture mein sab rakhta hai. Look = `f(p)` → (rang, unchai, roughness).
- Banana: `J=3 $L/pp.sh "tex|geo" naam…` → `$L/ppl/NAAM.glb`, log `$L/logs/pp_NAAM.log` ("exit 0" par khatam).
- Dekhna: `python $L/ppv.py OUT.jpg "naam,naam" "cx,cy,cz,tx,ty,tz,fov;…"` (Blender, z upar, chehra +y).
- Pack: `$L/pk.sh naam…`, phone copy: `node tools/pack.mjs $L/ppl/NAAM.glb public/m/NAAM_lo.glb --skin --less=.5 --err=.006`.
- Textures: purani ktx2 hatao, phir `bash tools/textures.sh $S/tex public/tex NAAM:2048:1024:1024 NAAMc:2048:1024:1024 h_BAAL:1024:512:512`
  (bachche 1024:512:512 aur kapde 1024:512:1024). Ek waqt mein ek hi run.
- Engine: `createGuest(ctx, 'naam')`; pose aur baalon ka rang `guest.js` ke `KIND` mein (`person(stand, walk, baal, {cloth, skin, clothes})`).
- MakeHuman ke joote 02, 05, 06 aur tee ki picture par logo hai: mat lena.

Naam: `maat` = Maa (table par), `maa` = khidki wali aurat, `dadit` = table wali Dadi, `chhota` = 7 saal ka Muskin, `boodha`, `papa`,
`nurse`, `boy6 girl8 boy9 girl10`, `lady50 man70 boy90` = purane mehmaan, `farida arthur kabir` = sirf sar.

## B2. Dobara banane ka order (raw GLB nahi hain to)

```
framehead.py, furnace.py → $S/raw        carousel.py, bigcar.py, horse.py → $S/raw/caro
facade.py facade → $S/raw                guest.py $S/raw tex double → $S/raw/double.glb   (purana; chest.py aur dollhouse.py ko chahiye)
node tools/art/ortho.mjs facade $S/raw/own/front.f32 -7,7,-1.45,20.6 1344x2116
owner.py $S/raw/own2 tex · bigeye.py $S/raw/own2 tex · maalik.py $S/raw/big --tex · teeno.py $S/raw/big
```

Dhyan: `guest.py … tex double` purane `double_*` textures `$TEXDIR` mein likhta hai; naye Muskin ke `double_*` ke upar mat likhne dena
(alag `TEXDIR` do).

Pack ke settings: `owner --skin --metres` (phone `owner_lo --less=.55 --err=.0016`) · `maalik --skin --metres --less=.70 --err=.0008`
(`_lo --less=.38 --err=.004`) · `teeno --skin --less=.62` (`_lo --less=.36 --err=.005`) · `bigeye_lo --less=.34 --err=.004`.
Chhote raste: `$L/mk.sh`, `$L/mp.sh` (maalik), `$L/tp.sh [--quick]` (teeno; `LO=1` phone copy bhi).
Textures: `ownerc:2048:1024:2048 own_house:1024:512:512 maalik:2048:256:256 bigeye:2048:1024:2048 bigball:2048:512:1024`.

## B3. Naye actors ke naam

| File | Kaam |
|---|---|
| `owner.js` | `coat(k,sec,hold)`, `unlock(done)`, `touch(i,side)`, `smash(i,look)`, `light(i,k)`, `lights(k,but,kb)`, `front(out)`, `U.uGrow`. Khidkiyan 0 balcony, 1 2 neeche, 3 4 upar, 5 gable, 6 darwaze ke upar, 7 8 gol, 9 10 chhat |
| `bigeye.js` | `createBigeye`: dekhna, jhapakna, `seat()`; `parent` do to kisi aur par lagti hai (maalik ki aankhein) |
| `maalik.js` | `createMaalik(ctx,{eyes})`: `place plant slam clap sweep grab roar tongue shock smash light lights dark blaze dir local`; khada ≈ (0, 14.6, −3), throne ki deewar ke upar se jhukta hai |
| `teeno.js` | `createTeeno(ctx)`: Carousel ke saare kaam + `doorTo fireTo blueTo scream hookTo letGo aim turnOn gap lose free`, `point('pole','rod','fire','handle','frame')`. Platform ka 35° ka gap jab aage aata hai tabhi furnace ka darwaza milta hai (`gap()` 0..1) |
| `carousel.js` | naya `kin` option, `cutLoose(meshes, ids)`, `tear(naam, jagah)`, `mend()` |
| `heads.js` | `createHead(ctx,s,fu,naam,{size})`: sar ko furnace mein lagana |
| `nurse.js` | `count near strike tilt drop take` |
| `maa.js` | `glass scream pound free wipe wind` |
| `boodha.js` | `read turnPage laugh lean show_ rest` |
| `boots.js` | `path go halt turnTo back run onStep` |
| `reach.js` | `opening(mid,right,up,out,n)`, `createReach(ctx,s,{kind:'c' ya 'g'})` |
| `thirdhand.js` | `put out away close grab` |
| `keys.js` | `createKeys(ctx,g)`: daant ki jagah chaabiyan, `show update` |
| `finger.js`, `ghoda.js` | dekho HANDOFF 5B, 5C |

Yaad rakho:

- Naye insaan paas aayein to `ctx.close` mein daalo, nahi to torch chehra jala deti hai.
- `mats.capsule(0..2)` = zameen ki naram parchhai, sirf teen.
- Jis dev page par koi jagah load nahi, wahan `ctx.world.floor = () => ({ y: 0 })`, nahi to insaan hawa mein.
- Tode hue hisse ki haddiyon par `matrixWorldAutoUpdate = false`, nahi to renderer wapas jod deta hai.
- Dev pages: `asked({…})` (`dev/stage.js`) bina `v=` ke page ko apna camera deta hai; `v=` do to sab tumhare haath mein.
- Budget: insaan 3 draws, 23–30k tris; Owner 8 (khula 10); maalik ≈18 draws, 112k + aankhein; teeno 33 draws, 132k (phone 31, 87k).
- `public/m/*.json` ek hi lambi line hai: kabhi print/grep mat karna.

## B4. Agla kadam (exact)

1. **Naya Muskin scenes mein dekho:** s09, s14c, s23 (`knit`), s24, s25 (aakhir mein uska sheeshe ki tarah bikharna, `createRain`, bhi), aur `dev/mirror.html`, `dev/dadi.html`. Aansuon ki lakeer
   abhi nahi hai (purane model mein thi); `marks` ya paint se daal sakte ho.
2. **Owner Muskin ke chehre mein (Phase 3):** Farida jaisa sirf-sar Muskin (`dress=nothing, hands=False, limbs=False`), Owner ke
   `head` par mask ki tarah, kinare dikhein, hothon ke peeche chaabiyan, `glassPatch` + `createCracks` se har mukke par daraar.
3. Chhota cycle par (`tales.glb` ke `cyc_*`, Papa peeche), chhota parivaar (`mini.pose`), phir HANDOFF 5E → 5F → 5G.
4. Bacha hua chhota check: `boy6`, `chhota` nazdeek se, Farida ke chashme ki unchai (`heads.js`), `maidan` + bada Carousel ke draws,
   `dev/ghoda.html?web=.45&bolt=1` chaudi screen par: bijli ki chamak ka chaukor kinara dikhta hai (`fx/bolt.js`).

**Naya naksha (v2):** `docs/naksha/` dekho (scripts `tools/naksha/`). Left/right wing, bathrooms aur tehkhane ke naye kamre abhi sirf naksha mein hain, 3D baaki. User ke pasand/badlav pooch kar hi 3D shuru karo. Dhyan: bahar ka bana hua facade 36 m chauda hai, naksha mein ghar ~72 m hai, aur Muskin ke bedroom mein bathroom ka naya darwaza chahiye.
