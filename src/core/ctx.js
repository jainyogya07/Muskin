// Builds everything a scene needs. Used by the game (app.js) and by the test pages (dev/stage.js).
import * as THREE from 'three';
import { createAssets } from './assets.js';
import { createMaterials } from './materials.js';
import { createPlaces } from './places.js';
import { createPost } from './post.js';
import { createPlayer } from './player.js';
import { createSmall } from '../fx/small.js';

const MOD = import.meta.glob(['./input.js', './audio.js', './governor.js', './settings.js', './director.js', '../ui/ui.js', '../fight/combat.js', '../actors/hands.js']);
const FN = { input: ['./input.js', 'createInput'], audio: ['./audio.js', 'createAudio'], governor: ['./governor.js', 'createGovernor'], settings: ['./settings.js', 'createSettings'], director: ['./director.js', 'createDirector'], ui: ['../ui/ui.js', 'createUI'], combat: ['../fight/combat.js', 'createCombat'], hands: ['../actors/hands.js', 'createHands'] };

export function quality(over = {}) {
  const touch = matchMedia?.('(pointer: coarse)').matches || 'ontouchstart' in window, small = Math.min(screen.width, screen.height) < 600, phone = over.phone ?? (touch && small);
  return { phone, tier: phone ? 1 : 2, shadow: !phone, texScale: 1, rain: phone ? 200 : 600, fps: phone ? 30 : 60, pixelRatio: Math.min(devicePixelRatio || 1, phone ? 1 : 1.25), scale: 1, ...over };
}

export async function createCtx({ mount = document.body, q = quality(), modules = Object.keys(FN) } = {}) {
  const canvas = document.createElement('canvas'); canvas.className = 'game'; mount.appendChild(canvas);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: q.keep === true });
  renderer.autoClear = false; renderer.info.autoReset = false; renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = !!q.shadow; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.setClearColor(0x000000, 1); renderer.debug.checkShaderErrors = import.meta.env?.DEV ?? false;
  const scene = new THREE.Scene(); scene.fog = new THREE.FogExp2(0x000000, 0); scene.background = new THREE.Color(0x000000); const camera = new THREE.PerspectiveCamera(60, 16 / 9, 0.045, 260); scene.add(camera);
  const listeners = new Map(), ctx = { THREE, renderer, canvas, mount, scene, camera, q, clock: { t: 0, dt: 0 }, flags: {}, actors: new Set(), fxs: new Set(), passes: new Set(), P: camera.position, root: mount,
    on(e, f) { if (!listeners.has(e)) listeners.set(e, new Set()); listeners.get(e).add(f); return () => listeners.get(e).delete(f); }, emit(e, d) { const l = listeners.get(e); if (l) for (const f of [...l]) f(d); } };
  const bring = async (n, ...a) => { const [path, fn] = FN[n]; if (!modules.includes(n) || !MOD[path]) return undefined; const m = await MOD[path](); if (!m[fn]) { console.warn(`${path} has no ${fn}`); return undefined; } const o = await m[fn](ctx, ...a); if (o) ctx[n] = o; return o; };
  await bring('settings'); await bring('governor'); if (ctx.governor?.detect && q.auto !== false) Object.assign(q, await ctx.governor.detect(), q.force ?? {});
  q.film ??= q.phone ? (q.tier >= 2 ? 1 : 0) : q.tier >= 2 ? 2 : q.tier === 1 ? 1 : 0; { const f = new URLSearchParams(location.search).get('film'); if (f != null) q.film = +f; }   // see film.js
  ctx.assets = createAssets(renderer, q); ctx.mats = createMaterials(ctx); Object.assign(ctx, createPlaces(ctx)); ctx.player = createPlayer(ctx); ctx.post = createPost(ctx); ctx.small = createSmall(ctx);
  await bring('ui', { root: mount }); await bring('input', { root: mount, canvas }); await bring('audio'); await bring('director'); await bring('combat'); await bring('hands');
  if (ctx.hands?.object && !ctx.hands.object.parent) camera.add(ctx.hands.object);
  const size = () => { const w = Math.max(1, mount.clientWidth || innerWidth), h = Math.max(1, mount.clientHeight || innerHeight); camera.aspect = w / h; ctx.player.fov = camera.aspect > 2 ? 54 : camera.aspect < 1 ? 74 : 60; camera.fov = ctx.player.fov; camera.updateProjectionMatrix(); ctx.post.resize(w, h, q.pixelRatio); ctx.emit('size', { w, h }); }; addEventListener('resize', size); size(); ctx.resize = size;
  ctx.on('quality', (v) => { if (v?.pixelRatio && v.pixelRatio !== q.pixelRatio) { q.pixelRatio = v.pixelRatio; } if (v?.scale) ctx.post.scale(v.scale); if (v?.bloom != null) ctx.post.bloom(v.bloom); });
  /** one step of game time, in the order of the contract */
  ctx.step = (dt, script) => {
    const real = dt; if (ctx.combat?.frozen) dt *= 0.07; // a blow that lands stops time for a blink
    ctx.clock.dt = dt; ctx.clock.t += dt; const t = ctx.clock.t; ctx.input?.update?.(real); if (ctx.input?.hit?.('pause')) ctx.emit('askpause'); ctx.player.update(dt); script?.update(dt); for (const a of ctx.actors) a.update?.(dt, t); ctx.combat?.update?.(real); ctx.small?.update(dt); ctx.places.update(dt, t); for (const f of ctx.fxs) f.update?.(dt, t); ctx.hands?.update?.(dt); ctx.director?.update?.(dt); ctx.audio?.update?.(dt); ctx.ui?.update?.(dt); ctx.mats.update(t); ctx.post.update(dt, t); ctx.input?.end?.();
  };
  ctx.draw = () => { renderer.info.reset(); renderer.shadowMap.needsUpdate = false; for (const p of ctx.passes) p.before(renderer); ctx.places.cull(camera); ctx.post.render(scene, camera); ctx.places.uncull(); for (const p of ctx.passes) p.after(renderer); };
  return ctx;
}
