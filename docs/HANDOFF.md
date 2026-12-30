# Handoff: 2:15 AM

Nayi chat: pehle ye file padho, phir `docs/AGENT_GUIDE.md`, `docs/CONTRACT.md`, `docs/SCRIPT.md`.
User Hinglish me baat karta hai; jawab chhote rakho. Branch: `claude/funny-wozniak-481zai`.

## Abhi ka kaam
Pehle SAARE assets (chhote bade, realistic, high quality, poora ghar juda hua, playground), scenes uske baad.
Target: M4 MacBook Air thanda rahe (60 fps, 5 lakh tris, 120 draws), phone 30 fps. Koi glitch nahi.

## Ban chuka
- Kamre (final bake): hall a/b, bedroom a/b, baithak a/b, kitchen, suite, studio, corridor, sunroom, library,
  chapel, landing, cinema, dining. Bahar: maidan, facade, grounds, yard, highway, maze.
- Props: relics.glb (Garaj, Saans, forms, joote, axe tukde), weapons, loop4, carousel, jhoola.
- Kirdaar: owner, framehead, furnace, guest, double, aaina, dadi, arms.
- Loop 1 se Loop 4 ka kuch hissa khelne layak. `npm test`: 150 passed.

## Adhoora
1. Gudiya ghar (`tools/art/dollhouse.py`): `public/` me quick bake hai; final bake karo, phir textures
   (`bash tools/textures.sh TEXDIR public/tex doll:4096:2048 dollx:4096:2048`). `glow_l/r` ko hinge origin do.
   `P.move` (src/core/places.js) engine me test nahi hua:
   `ctx.places.get('dollhouse').move({x:-.4,y:8.647,z:6.06,scale:1/36,host:'landing'})`, landing ka `table`, `flowers_dead` chhupao.
2. Props: dev jaisi ungli, Farida ka chashma, nurse ka clipboard aur ghadi, film strip ka aankh wala frame,
   cycle/chaabi/topi/teddy ke alag GLB.
3. Bada Carousel (slide = reedh, jhoole = pasliyan), 4 khule ghode, pet ke andar ki cheezein.
4. Kirdaar: Nurse, Maa/khidki wali aurat, Boodha Muskin, Papa, bachche, Farida, mehmaan variants, bada Owner, fusion, Muskin behtar.
5. Jagahein: bina chhat ka suite, khaali maidan + car, dhoop wali gali.
6. Poora ghar jodna (`P.move` + `places.gate`), "Ghar ghoomo" mode; maidan dikhe to yard ka `mgate` chhupao.
7. Scenes: Loop 4 (s23 polish, s28, s26/s27 jodna), Loop 5-8, endings.
8. Baad me: phone LOD (`tools/mini.mjs`), in-game credits page, baithak_b/corridor/sunroom/maze finals dekhna,
   outdoor scene bots dobara, draw-call naap, site build aur artifact update.

## Design ke pakke niyam
Zyaadatar khamoshi. 2700K warm = jhootha sukoon, 7500K neela = sach, laal = Owner. Health bar, map, timer kabhi nahi.
Har darwaza asli taraf khulta hua banaya hai; jumpscare ki line isi pe tiki hai, mat badalna.
Shaadi/Dulhan/Luci/Baaraat hata diye. Aakhri monster original Owner; end me saare bhoot ek saath.

## Setup (naye container me)
- `npm ci`; dev server `npx vite --port 5173` (tests aur pictures ko chahiye).
- Bake: Python venv me bpy, numpy, scipy, numba, Pillow, scikit-image, fonttools, brotli, xatlas. `TEXDIR` set karo.
- GitHub me NAHI hain: source texture PNG (tools/art/textures*.py se dobara bante hain), downloaded scans/models/fonts
  (sources `CREDITS.md`, `tools/credits.py`, `tools/scan/` me), teaser ki video files. Purane bake dobara chalane se pehle inhe laana hoga.
- Licence: sirf saaf free licence ka data, credit ke saath. Bina licence ki photo, music ya brand logo nahi.
