# Runtime contract

Every module is written against this page. If something here cannot work, tell the lead in your report instead of inventing another shape. Extra methods are fine; missing or renamed ones are not.

**Space.** three.js: metres, y up, forward = -Z. House numbers (PDF, JSON metadata, scene scripts) are x east, y north, z up. `import { v3, house } from '../core/space.js'`: `v3(x,y,z)` → `Vector3(x, z, -y)`, `house(vec)` → `[x,y,z]`. Yaw in degrees: 0 = north, 90 = east, clockwise; `object.rotation.y = -yaw * PI/180`. Characters are modelled facing north (+y in Blender = -Z in three), feet at z 0.

**Order of one frame** (`core/app.js`, lead): `input.update` → `player.update` → scene script timers → actors → `combat.update` → places and fx → `hands.update` → `audio.update` → render → `governor.frame`. `dt` is game time, clamped to 1/20 s. Paused = no updates, no rendering. No allocation inside updates: keep vectors in module scope.

## ctx (lead)
`{ THREE, renderer, scene, camera, q, clock:{t,dt}, assets, mats, places, world, player, hands, combat, director, input, audio, ui, fx, post, settings, flags, on(ev,fn)→off, emit(ev,data), P:Vector3(player eye) }`
`q = { phone, tier 0..3, shadow, texScale, rain, fps }`. Modules may be missing in a test page: always write `ctx.audio?.play(...)`.

- `assets.glb(name)` → `{scene, meta, node(name)}` from `public/m/`; `assets.tex(name,{srgb,repeat})` KTX2 from `public/tex/`; `assets.json(path)`; everything is cached, all return promises.
- `mats` (lead, `core/materials.js`): places are lit by baked groups; moving things are lit by a **light set**.
  - `const set = mats.lightSet(object3D, {h:1.2})`: the lead fills it every frame with ambient + 3 strongest candle or bulb directions at that object's position. Baked rooms and moving things then match.
  - `mats.actor(texName | {map,normalMap,ormMap,color,roughness,metalness}, set, {skin:false, morph:false, side, patch})` → MeshStandardMaterial already patched (light set, torch, lightning).
  - `patch = { uniforms:{}, vpars:'', vbegin:'', fpars:'', fcolor:'', frough:'', fnormal:'', femissive:'' }`: GLSL inserted after the matching three.js chunk. Available: `transformed`, `diffuseColor`, `roughnessFactor`, `metalnessFactor`, `normal`, `totalEmissiveRadiance`, `vUv0` (first uv, always present), `uTime`.
- `places`: `await places.load('hall_b')`, `places.show(name, on)`, `places.get(name)` → `{group, meta, node(name), setLight(group, level 0..n, [r,g,b]?), lightTo(group, level, sec), flames:[{pos:Vector3, group}]}`; names are the GLB names.
- `world`: `world.move(pos, dx, dz, r)` slides along colliders (changes pos), `world.floor(x,z)` → `{y, m}`, `world.blocked(a,b)` line of sight, `world.solid(id, on)` switch a collider (doors, panels).
- `post`: `post.set({vignette, hurt 0..1, grain, blur, exposure, desat, tint:[r,g,b], crack 0..1, swap 0|1, warp})`, `post.to(values, sec)`, `post.flash([r,g,b], k, sec)`. One full screen pass, shared by everybody.
- `flags`: plain saved object. `settings`: `get(k)`, `set(k,v)`, event `settings`. Keys: `scareVol musicVol voiceVol sfxVol flash(bool) shake(0..1) bob(bool) subs(0,1,2 size) bright colorblind(bool) fps(30|60) quality('auto'|0..3) sens invert left(bool) toggle(bool) keys{} touch{} diff('kahani'|'darr'|'215')`.

## input (`core/input.js`)
`move {x,y}` (-1..1, y forward), `look {x,y}` radians for this frame, `down(a)`, `hit(a)` (pressed this frame), `up(a)`, `held(a)` seconds. Actions: `run crouch use torch goal breath attack heavy block push dodge throw slot1..slot4 next prev notes answer pause`. The input module turns short / long / swipe gestures into these actions on both devices: `attack` fires on release of a tap shorter than 0.22 s, `heavy` fires when held 0.22 s or longer (and `down('heavy')` while charging), `push` = V or tap while block is held, `dodge` = Q or swipe on Vaar (`dodgeDir {x,y}`). `mode` `'desk'|'touch'`. `layout({fight, use:'Khat padho'|null, answer, breath, crouch, torch, grab})` shows only the touch buttons that matter. `lock()`/`unlock()` pointer lock; if it is refused (embedded page) fall back to drag to look. `rumble(ms, k)`. `update(dt)` first in the frame, `end()` last.

## player (lead)
`pos` (feet), `eye`, `yaw`, `pitch` (radians), `vel`, `state 'walk'|'run'|'crouch'|'still'`, `noise 0..1`, `torch(bool)`, `lock('none'|'look'|'all')`, `teleport(vec, yawDeg)`, `turnTo(vec, sec)`, `shake(amp, sec)`, `kick(pitch, yaw)`, `push(vec)`, `limit({yaw,pitch})`, `hidden` (null or spot).

## ui (`ui/ui.js`, `ui/ui.css`)
`title({hasSave, chapters})` → Promise `{do:'new'|'continue'|'chapter', id, diff}`; `loading(k 0..1, text)`; `subtitle(who, text, sec)`; `goal(text)` (written on the palm; `showGoal(k)`); `prompt(text|null, {hold})`; `notice(text, sec)`; `card(big, small, sec)`; `fade(k, sec, color)`; `letterbox(on)`; `read({title, body, hand:true})` → Promise; `notes.add({id,title,body})`; `grab({mode:'beat'|'mash', k})|grab(null)`; `answer(on)`; `pause()`/`resume()` events; `death(text)` → Promise; `end({lines})`; `clock(text)` (watch time on black). Never health bars, map or timer.

## audio (`core/audio.js`)
`init()` after the first click; `load([families])`; `play(id, {at:Vector3|Object3D, v, rate, delay, loop, fade, cat})` → `{stop(fade), vol(v,sec), rate(r,sec), at(p), level(), done}`; `bed(id|null,{v,fade})`; `music(id|null,{v,fade})`; `room('hall'|'bedroom'|'corridor'|'outside'|'car'|'stairs'|'none', sec)`; `voice(lineId,{at})` (same handle, `level()` drives lips); `scare(id,{at})`; `duck(k, sec)`; `hush(sec, fade)` pulls everything to -45 dB before a scare; `heart(k 0..1)`; `breath(k 0..1)`; `step(surface,{at,run,who:'muskin'|'frame'|'guest'|'shoes'})`; `muffle(k)`; `pause(on)`.

## Skeleton (all humans), rest pose = MakeHuman base pose, **every bone has identity rest rotation**
`root hips spine1 spine2 chest neck head jaw eyeL eyeR clavL armL foreL handL thumbL1 thumbL2 thumbL3 indexL1..3 midL1..3 ringL1..3 pinkyL1..3 thighL shinL footL toeL` and the same with R. L is the character's own left. Extra bones: Frame-head `frame coat00..coat13 chain00..chain11 hook`; ties `tie1..3`.
Face morphs: `blinkL blinkR wide smile smileL frown sneer browUp browDown jawOpen aa ee oh oo mm ff pucker scream cry`.

## rig (`core/rig.js`)
`new Rig(root)`: `bone(n)`, `reset()`, `pose(map, k)` (`{armL:[x,y,z] degrees in body space, …}`), `blend(poseA, poseB, k)`, `aim(name, dirWorld, k)`, `ik(a, b, c, target, pole, k)`, `look(target, {head,neck,chest,eyes,max}, k)`, `world(name, outVec)`. `new Gait(rig, opts)`: `update(dt, pos, yaw)` planted feet that never slide, event `onStep(foot, pos)`. `new Chain(bones, {stiff, damp, gravity, collide})` verlet for coat, chain, ties. `new Face(meshes)`: `set(name,k)`, `expr(map, sec)`, `talk(levelFn)`, automatic blinks and saccades, `lookAt(target)`. `Step(fps)` helper: holds a pose, then jerks (for Frame-head).

## combat (`fight/combat.js`)
Numbers live in `src/data/fight.json` (05 PDF tables). `start({enemy, onDeath, onWin})`, `stop()`, `state {hp, hpMax, breath, winded, block, weapon, weapons, busy, hidden}`, `give(w)`, `weapon(w)`, `hurt(n, {from, kind})`, `heal(n)`, `spend(k)`, events `parry hurt swing hitland death winded grab free`.
- Enemy object: `{ id, pos, radius, height, targets() → [{name, p:Vector3, r, kind:'flesh'|'glass'|'canvas'|'wood'|'metal'|'chain'}], hit({dmg, weapon, heavy, target, dir}), parried(sec), shove(dir) }`.
- Enemy strikes: `await combat.strike({ id, tell, reach, arc, dmg:1, from:Vector3, parry, block, dodge, crouch, onContact })` → `'hit'|'parry'|'block'|'dodge'|'miss'`. The enemy starts its wind-up when it calls this; contact is `tell × difficulty` seconds later (`combat.tell(sec)` gives the scaled time).
- `await combat.grab({mode:'beat'|'mash', need, time, at})` → `'free'|'fail'`.
- Player swings: combat reads `input`, plays the hand animation, tests `targets()` at the contact moment with the real reach, then calls `enemy.hit` and fx.

## hands (`actors/hands.js`)
Attached to the camera. `hold(item, side)` items `fist torch axe kaanta note phone money biscuit none`; `play(name, {speed})` → `{contact, length}` seconds: `punchL punchR heavyFist axeLight1 axeLight2 axeHeavy block parry shove dodge throwItem grabbed breakFree pickup useDoor winded kaantaThrow kaantaPull checkGoal wipeRain coverMouth lookHands`; `pose(name, sec)`; `tremble(k)`; `wet(k)`, `blood(k)`; `object`, `socket('L'|'R')`; `update(dt)`.

## director (`core/director.js`)
`fear 0..1` (moves by itself: dark, monster near, seen; drives heart, breath, hand tremble, FOV), `add(k)`; `sense(monster:{pos, yaw, fov, hear})` → 0..1; `hide(spot)`/`unhide()`; `save(sceneId)`, `load()` → `{scene, loop, flags, weapons, diff}|null`, `clear()`; `loop` number; `stuck(text)` arms the hint after 45/90 s; `scare(id)` bookkeeping, never two within 40 s unless scripted.

## fx
`fx/weather.js`: `createRain(ctx,{centre, box, splash})`, `createLightning(ctx)` → `.strike({k, near})`, `createWetGlass(ctx, mesh, opts)`. `fx/small.js`: `createFlames(ctx, flames)` → `.set(i,k) .blow(i) .light(i)` (drives the place's light groups with natural flicker), `createDust(ctx, box)`, `createDebris(ctx)` → `.burst(kind 'glass'|'gilt'|'wood'|'plaster'|'canvas'|'salt'|'sparks', pos, dir, n)`, `createSalt(ctx)` → `.pour(pts) .print(pos, yaw, foot)`, `createBlob(ctx)` contact shadow, `createChalk(ctx)`. `fx/portraits.js`: `createPortraits(ctx, place)` → `.set(i, painting) .melt(i, sec) .refill(i, sec) .eyes(i, k) .watch(i, target) .bulge(i, k) .breakOut(i) .mouth(i,k)`. All return `{object, update(dt), dispose()}`.

## Scene script helper `s` (lead)
Dialogue ids are in `src/data/lines.json`. All positions are house numbers.
`await s.say(id, {at})`, `s.wait(sec)`, `s.until(fn, timeout)`, `s.goal(text)`, `s.near([x,y], r)`, `s.use(nodeName|[x,y,z], label, {r, hold})`, `s.cam([{p:[x,y,z], to:[x,y,z], fov, t}], {ease})`, `s.cut(on)` (cutscene: no control, letterbox), `s.fade(k, sec)`, `s.tween(sec, k => …, ease)`, `s.scare(id, fn)`, `s.sound(id, opts)`, `s.card(big, small)`, `s.spawn(ActorClass, opts)`, `s.door(nodeName, deg, sec)`, `s.at(name)` (named point from metadata), `s.checkpoint(name)`, `s.loop(fn(dt))` → stop function, `s.kill()` everything the scene started. When a scene ends, everything it made is disposed.

## Test pages
`dev/stage.js` (lead): `const ctx = await stage({ place:'hall_b', cam:[x,y,z], to:[x,y,z], lights:{0:1}, modules:['audio','input',…] }); ctx.tick((dt,t) => …)`. Make `dev/<job>.html` for your module and look at it with `node tools/shot.mjs dev/<job>.html out.png --wait=1500` (a Vite server is already running on 5173, do not start another).
