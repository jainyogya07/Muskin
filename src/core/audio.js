// Sound: plain Web Audio. Manifests public/a/<family>.json -> { id: { f, n, v, near, far, cat, loop, d, m } }. Missing sounds are silent, never an error.
// Buses: sfx, amb, voice, music, scare, body (heart and breath) -> master -> limiter. Everything has short ramps, so nothing clicks.
import { BASE } from './assets.js';
import { clamp, lerp, smooth, damp } from './space.js';
import { Vector3 } from 'three';

const FAM = ['house', 'outside', 'framehead', 'fight', 'score', 'voices', 'tele', 'jhoola', 'kitchen', 'suite', 'loop4'];
const ROOMS = { hall: [1.7, 0.34, 0.020, 5200], bedroom: [0.45, 0.16, 0.006, 3800], kitchen: [0.8, 0.36, 0.008, 7000], suite: [1.5, 0.26, 0.016, 3600], corridor: [0.5, 0.24, 0.005, 2600], stairs: [2.4, 0.42, 0.03, 4200], out: [0.5, 0.05, 0.05, 2400], car: [0.12, 0.14, 0.002, 2400], none: [0.1, 0, 0.002, 4000] };
const MUTE = { length: 0, stop() {}, vol() {}, rate() {}, level: () => 0, done: Promise.resolve(), playing: false };
const STEP = { marble: 'st_marble', carpet: 'st_carpet', wood: 'st_wood', stone: 'st_stone', dirt: 'st_dirt', grass: 'st_grass', gravel: 'st_gravel' };

export function createAudio(ctx) {
  const AC = window.AudioContext ?? window.webkitAudioContext, phone = ctx.q.phone, MAX = phone ? 14 : 26; let ac = null, on = false, M = {}, warned = new Set(), last = {}; const buf = new Map(), live = new Set(), url = (f) => new URL(`${BASE}a/${f}`, document.baseURI).href;
  const man = Promise.all(FAM.map((f) => fetch(url(f + '.json')).then((r) => (r.ok && /json/.test(r.headers.get('content-type') ?? 'json') ? r.json() : {}), () => ({})).catch(() => ({})).then((j) => { for (const k in j) { j[k].fam = f; M[k] = j[k]; } })));
  const B = {}, vol = (k, d) => clamp(ctx.settings?.get?.(k) ?? ctx.settings?.[k] ?? d), S = { heart: -1, hk: 0, beat: 0, breath: 'none', breathV: 0, muffle: 0, hush: 0, duck: 0, room: 'none', bed: null, bedId: null, music: [], talk: 0, scare: 0 };

  function build() {
    ac = new AC({ latencyHint: 'interactive' }); const g = (v = 1, to) => { const n = ac.createGain(); n.gain.value = v; if (to) n.connect(to); return n; };
    const lim = ac.createDynamicsCompressor(); lim.threshold.value = -5; lim.knee.value = 3; lim.ratio.value = 18; lim.attack.value = 0.002; lim.release.value = 0.16; lim.connect(ac.destination); B.out = g(1, lim); B.lp = ac.createBiquadFilter(); B.lp.type = 'lowpass'; B.lp.frequency.value = 20000; B.lp.Q.value = 0.3; B.lp.connect(B.out);
    B.world = g(1, B.lp); B.sfx = g(1, B.world); B.amb = g(1, B.world); B.music = g(1, B.world); B.voice = g(1, B.lp); B.body = g(1, B.out); B.scare = g(1, B.out); B.ui = g(1, B.out); B.send = g(1); B.wetA = g(0, B.lp); B.wetB = g(0, B.lp); B.cA = ac.createConvolver(); B.cB = ac.createConvolver(); B.cA.connect(B.wetA); B.cB.connect(B.wetB); B.send.connect(B.cA); B.send.connect(B.cB); B.flip = 0; volumes(); on = true; room(S.room, 0);
    ac.addEventListener?.('statechange', () => { if (ac.state === 'interrupted') setTimeout(() => ac.resume().catch(() => {}), 300); });
  }
  const volumes = () => { if (!ac) return; const t = ac.currentTime, set = (n, v) => n.gain.setTargetAtTime(v, t, 0.05); set(B.sfx, vol('sfxVol', 1)); set(B.voice, vol('voiceVol', 1)); set(B.scare, vol('scareVol', 1)); set(B.ui, vol('sfxVol', 1) * 0.7); };
  ctx.on('settings', volumes); ctx.on('setting', volumes);
  const irs = new Map();
  function impulse(name) { // early echoes from the walls, then a tail that gets darker
    if (irs.has(name)) return irs.get(name); const [T, , pre, bright] = ROOMS[name] ?? ROOMS.none, sr = ac.sampleRate, n = Math.ceil(sr * (phone ? Math.min(T, 1.1) : T)), ch = phone ? 1 : 2, b = ac.createBuffer(ch, n, sr);
    for (let c = 0; c < ch; c++) { const d = b.getChannelData(c); let lp = 0, lp2 = 0; for (let i = Math.floor(pre * sr); i < n; i++) { const t = i / sr, e = Math.exp(-6.9 * t / T), a = 1 - Math.exp(-6.283 * bright * Math.exp(-1.6 * t / T) / sr); lp += (Math.random() * 2 - 1 - lp) * a; lp2 += (lp - lp2) * 0.02; d[i] = (lp - lp2) * e * (0.55 + 0.45 * smooth(0, 0.06, t)); } for (let k = 0; k < 9; k++) { const i = Math.floor((pre + (0.004 + 0.011 * k * (1 + 0.13 * c)) * (T > 1 ? 1.5 : 0.5)) * sr); if (i < n) d[i] += (k % 2 ? -1 : 1) * 0.9 / (k + 1.5); } let s = 0; for (let i = 0; i < n; i++) s += d[i] * d[i]; s = 1 / Math.sqrt(s); for (let i = 0; i < n; i++) d[i] *= s; }
    irs.set(name, b); return b;
  }
  function room(name, sec = 0.6) { S.room = name; if (!on) return; const r = ROOMS[name] ?? ROOMS.none, a = B.flip ? B.cA : B.cB, wa = B.flip ? B.wetA : B.wetB, wb = B.flip ? B.wetB : B.wetA, t = ac.currentTime; B.flip ^= 1; a.normalize = false; a.buffer = impulse(name); wa.gain.setTargetAtTime(r[1], t, sec / 3 + 0.01); wb.gain.setTargetAtTime(0, t, sec / 3 + 0.01); }

  const files = (id) => { const m = M[id]; if (!m) return []; return m.n > 1 ? Array.from({ length: m.n }, (_, i) => m.f.replace('.mp3', `_${i + 1}.mp3`)) : [m.f]; };
  function get(f) { if (!buf.has(f)) { const e = { b: null, t: performance.now() }; e.p = fetch(url(f)).then((r) => { if (!r.ok) throw new Error(f + ' ' + r.status); return r.arrayBuffer(); }).then((a) => new Promise((ok, no) => ac.decodeAudioData(a, ok, no))).then((b) => { e.b = trim(b); return e.b; }).catch((x) => { console.warn('sound', String(x)); return null; }); buf.set(f, e); } const e = buf.get(f); e.t = performance.now(); return e; }
  const trim = (b) => b;
  /** ids or whole families, decoded and ready */
  async function load(ids) { await man; if (!on) { S.want = [...(S.want ?? []), ...[].concat(ids)]; return; } const L = []; for (const i of [].concat(ids)) { const all = FAM.includes(i) ? Object.keys(M).filter((k) => M[k].fam === i) : i.endsWith('*') ? Object.keys(M).filter((k) => k.startsWith(i.slice(0, -1))) : [i]; for (const id of all) for (const f of files(id)) L.push(get(f).p); } await Promise.all(L); }

  const pick = (id) => { const L = files(id); if (L.length < 2) return L[0]; let i = Math.floor(Math.random() * L.length); if (i === last[id]) i = (i + 1) % L.length; last[id] = i; return L[i]; };
  const PV = new Vector3();
  function play(id, { at = null, v = 1, rate = 1, loop, fade = 0, bus, vary = true, delay = 0, wet, pan = 0, offset = 0, dry = false } = {}) {
    const m = M[id]; if (!m) { if (!warned.has(id) && Object.keys(M).length) { warned.add(id); console.warn('no sound', id); } return MUTE; } if (!on || ac.state !== 'running') return { ...MUTE, length: m.d ?? 0 };
    if (live.size >= MAX) { let w = null; for (const h of live) if (!h.keep && (!w || h.pri < w.pri || (h.pri === w.pri && h.born < w.born))) w = h; if (w) w.stop(0.02); }
    const f = pick(id), e = get(f), cat = bus ?? m.cat ?? 'sfx', out = ac.createGain(), nodes = [out]; out.gain.value = 0; const lp = at ? ac.createBiquadFilter() : null; let pn = null, src = null, stopped = false, resolve; loop = loop ?? !!m.loop; const near = m.near ?? 1, far = m.far ?? 20, calm = cat === 'voice' || cat === 'music' || cat === 'amb' || !vary;
    const h = { id, playing: true, length: e.b ? e.b.duration / rate : m.d ?? 0, born: performance.now(), pri: cat === 'scare' ? 9 : cat === 'voice' ? 8 : loop ? 6 : 3, keep: loop || cat === 'voice' || cat === 'scare', at, v: (m.v ?? 0.5) * v * (calm ? 1 : 0.86 + Math.random() * 0.28), done: new Promise((r) => { resolve = r; }), occ: 0, ot: 0, near, far, cat,
      stop(sec = 0.05) { if (stopped) return; stopped = true; h.playing = false; live.delete(h); resolve(); const t = ac.currentTime; out.gain.cancelScheduledValues(t); out.gain.setTargetAtTime(0, t, Math.max(sec / 4, 0.004)); if (src) for (const s of [].concat(src)) try { s.stop(t + sec + 0.05); } catch { /* not started */ } setTimeout(() => nodes.forEach((n) => n.disconnect()), sec * 1000 + 200); },
      vol(x, sec = 0.1) { h.v = (m.v ?? 0.5) * x; if (!stopped) out.gain.setTargetAtTime(h.v, ac.currentTime, Math.max(sec / 3, 0.005)); }, rate(x, sec = 0.1) { if (src) for (const s of [].concat(src)) s.playbackRate.setTargetAtTime(x, ac.currentTime, sec / 3); }, level() { if (!h.playing || !h.t0) return 0; const t = ac.currentTime - h.t0; if (m.m) { const k = t * 25, i = Math.floor(k); return lerp(+m.m[i] || 0, +m.m[i + 1] || 0, k - i) / 9; } return 0.4 + 0.3 * Math.sin(t * 23) * Math.sin(t * 7); } };
    let tail = out; if (at) { lp.type = 'lowpass'; lp.frequency.value = 20000; lp.Q.value = 0.2; out.connect(lp); pn = ac.createPanner(); pn.panningModel = phone || h.pri < 3 ? 'equalpower' : 'HRTF'; pn.distanceModel = 'inverse'; pn.refDistance = near; pn.maxDistance = far * 3; pn.rolloffFactor = 1.0; lp.connect(pn); tail = pn; nodes.push(lp, pn); h.lp = lp; h.pn = pn; placeOf(h, true); } else if (pan && ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = pan; out.connect(p); tail = p; nodes.push(p); }
    tail.connect(B[cat] ?? B.sfx); const w = wet ?? (dry || cat === 'amb' || cat === 'music' || cat === 'ui' ? 0 : at ? 1 : 0.5); if (w > 0) { const s = ac.createGain(); s.gain.value = w * vol(cat === 'voice' ? 'voiceVol' : cat === 'scare' ? 'scareVol' : 'sfxVol', 1); out.connect(s); s.connect(B.send); nodes.push(s); }
    const go = (b) => {
      if (stopped || !b) { if (!b) h.stop(0); return; } const t = ac.currentTime + 0.004 + Math.max(0, delay), pr = rate * (calm ? 1 : 0.96 + Math.random() * 0.08); h.length = b.duration / pr; h.t0 = t; out.gain.setValueAtTime(0, t); out.gain.linearRampToValueAtTime(h.v, t + Math.max(fade, 0.004));
      if (loop) { src = []; const X = Math.min(0.3, b.duration * 0.2), P = b.duration - Math.min(0.4, b.duration * 0.25), next = (when, first) => { // files end with a copy of their first 0.4 s: overlap exactly there
          if (stopped) return; const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; s.playbackRate.value = pr; s.connect(g); g.connect(out); const o = first ? 0.04 + offset : 0.04, L = P - (first ? offset : 0); g.gain.setValueAtTime(first ? 1 : 0, when); if (!first) g.gain.linearRampToValueAtTime(1, when + X / pr); g.gain.setValueAtTime(1, when + L / pr); g.gain.linearRampToValueAtTime(0, when + (L + X) / pr); s.start(when, o); s.stop(when + (L + X) / pr + 0.01); src = src.slice(-1).concat(s); h.next = when + L / pr; h.again = next; }; next(t, true); }
      else { src = ac.createBufferSource(); src.buffer = b; src.playbackRate.value = pr; src.connect(out); src.onended = () => { if (!stopped) { stopped = true; h.playing = false; live.delete(h); resolve(); nodes.forEach((n) => n.disconnect()); } }; src.start(t, offset); }
    };
    live.add(h); if (e.b) go(e.b); else e.p.then(go); if (cat === 'voice') S.talk = Math.max(S.talk, h.length); return h;
  }
  const FX = new Vector3();
  function placeOf(h, now) { const a = h.at; if (a.isObject3D) a.getWorldPosition(PV); else if (typeof a === 'function') a(PV); else PV.copy(a); const p = h.pn; if (p.positionX) { if (now) { p.positionX.value = PV.x; p.positionY.value = PV.y; p.positionZ.value = PV.z; } else { const t = ac.currentTime + 0.03; p.positionX.linearRampToValueAtTime(PV.x, t); p.positionY.linearRampToValueAtTime(PV.y, t); p.positionZ.linearRampToValueAtTime(PV.z, t); } } else p.setPosition(PV.x, PV.y, PV.z); h.x = PV.x; h.y = PV.y; h.z = PV.z; }

  // ---- beds, music, body --------------------------------------------------------------------------------------------------------------
  function bed(id, sec = 2.5, v = 1) { if (S.bedId === id) return S.bed; S.bed?.stop(sec); S.bedId = id; S.bed = id ? play(id, { loop: true, fade: sec, v, bus: 'amb' }) : null; return S.bed; }
  function music(ids, { sec = 3, v = 1 } = {}) { for (const h of S.music) h.stop(sec); S.music = ids ? [].concat(ids).map((id, i) => play(id, { loop: M[id]?.loop ?? true, fade: sec, v: Array.isArray(v) ? v[i] ?? 0 : v, bus: 'music' })) : []; S.musicIds = ids; return S.music; }
  const layer = (i, v, sec = 1.5) => S.music[i]?.vol?.(v, sec);
  let hh = null; const bpm = () => 54 + 78 * clamp(S.hk);
  const heart = (k) => { S.hkWant = k; }, breath = (kind) => { if (S.breath === kind) return; S.breath = kind; S.bh?.stop(0.5); S.bh = kind === 'none' || kind === 'hold' ? null : play({ calm: 'br_calm', scared: 'br_scared', winded: 'br_winded' }[kind] ?? kind, { loop: true, bus: 'body', fade: 0.5, vary: false }); };

  const api = {
    man, load, play, room, bed, music, layer, heart, breath, bpm, get ready() { return on; }, get ac() { return ac; }, live, S, M, ids: () => Object.keys(M), has: (id) => !!M[id], buses: B,
    async init() { if (!AC) return; await man; if (!ac) { try { build(); } catch (e) { console.warn('no audio', e); return; } } await Promise.race([ac.resume().catch(() => {}), new Promise((r) => setTimeout(r, 400))]); if (S.want) { const w = S.want; S.want = null; load(w); } if (S.bedId) { const b = S.bedId; S.bedId = null; bed(b, 2); } },
    voice(id, { at, ...o } = {}) { const h = play(id, { at, bus: 'voice', vary: false, wet: at ? 0.7 : 0.05, ...o }); if (h.length) S.talk = Math.max(S.talk, h.length + 0.15); return h; },
    step(mat, { at, run = false, soft = false, who, v = 1 } = {}) { const id = who === 'framehead' ? 'fh_step' : who === 'furnace' ? 'fu_step' : who === 'guest' ? 'gu_step' : STEP[mat] ?? 'st_marble'; play(id, { at: who && who !== 'muskin' ? at.clone?.() ?? at : null, v: v * (soft ? 0.28 : run ? 1.25 : 0.7), rate: run ? 1.05 : 1, wet: 0.35 }); },
    /** jumpscare: loud, dry, on its own bus; then the house holds its breath */
    scare(id, { v = 1, quiet = 1.2, at } = {}) { S.scare = quiet + 0.3; const h = play(id, { bus: 'scare', v, vary: false, at }); return h; },
    hush(sec = 3, fade = 0.4) { S.hush = sec; S.hushF = fade; }, muffle(k) { S.muffle = k; }, duck(sec = 1) { S.duck = Math.max(S.duck, sec); }, shush(cat) { for (const h of [...live]) if (h.cat === cat) h.stop(0.1); },
    pause(p) { if (!ac) return; if (p) ac.suspend().catch(() => {}); else ac.resume().catch(() => {}); }, volumes,
    stopAll(sec = 0.4) { for (const h of [...live]) h.stop(sec); S.bed = null; S.bedId = null; S.music = []; S.breath = 'none'; S.bh = null; S.hkWant = 0; S.hk = 0; },
    level: { world: 1, music: 1, lp: 20000 },
    update(dt) {
      if (S.hkWant != null) S.hk = damp(S.hk, S.hkWant, S.hkWant > S.hk ? 2.2 : 0.5, dt); S.beat += dt * bpm() / 60; if (S.beat >= 1) { S.beat %= 1; ctx.emit('beat', S.hk); if (S.hk > 0.04 && on) play('heart', { v: lerp(0.16, 0.75, smooth(0, 1, S.hk)), bus: 'body', vary: false, dry: true, rate: 1 + S.hk * 0.12 }); }
      S.talk = Math.max(0, S.talk - dt); S.hush = Math.max(0, S.hush - dt); S.duck = Math.max(0, S.duck - dt); S.scare = Math.max(0, S.scare - dt); if (!on || ac.state !== 'running') return; const L = api.level, t = ac.currentTime;
      const w = (S.hush > 0 ? 0.03 : 1) * (S.scare > 0 ? 0.12 : 1), mu = (S.talk > 0 ? 0.5 : 1) * (S.duck > 0 ? 0.5 : 1) * vol('musicVol', 1), am = (S.talk > 0 ? 0.62 : 1), lp = lerp(20000, 420, Math.sqrt(clamp(S.muffle))); const a = damp(L.world, w, S.hush > 0 || S.scare > 0 ? 1 / Math.max(S.hushF ?? 0.1, 0.05) * 2.5 : 1.4, dt); if (Math.abs(a - L.world) > 1e-4) { L.world = a; B.world.gain.setTargetAtTime(a, t, 0.02); }
      const m = damp(L.music, mu, mu < L.music ? 12 : 2.4, dt); if (Math.abs(m - L.music) > 1e-4) { L.music = m; B.music.gain.setTargetAtTime(m, t, 0.02); } L.amb = damp(L.amb ?? 1, am * vol('sfxVol', 1), 5, dt); B.amb.gain.value = L.amb; if (Math.abs(lp - L.lp) > 20) { L.lp = damp(L.lp, lp, 9, dt); B.lp.frequency.setTargetAtTime(L.lp, t, 0.02); } if (S.bh?.playing) { const bv = S.talk > 0 ? 0.15 : 1; if (bv !== S.bv) { S.bv = bv; S.bh.vol(bv, 0.4); } }
      const C = ctx.camera, l = ac.listener; C.getWorldDirection(FX); if (l.positionX) { const e = t + 0.03; l.positionX.linearRampToValueAtTime(C.position.x, e); l.positionY.linearRampToValueAtTime(C.position.y, e); l.positionZ.linearRampToValueAtTime(C.position.z, e); l.forwardX.linearRampToValueAtTime(FX.x, e); l.forwardY.linearRampToValueAtTime(FX.y, e); l.forwardZ.linearRampToValueAtTime(FX.z, e); } else { l.setPosition(C.position.x, C.position.y, C.position.z); l.setOrientation(FX.x, FX.y, FX.z, 0, 1, 0); }
      for (const h of live) {
        if (h.again && h.next - t < 0.35) h.again(h.next, false);
        if (h.pn) { placeOf(h); h.ot -= dt; if (h.ot <= 0) { h.ot = 0.22 + Math.random() * 0.1; PV.set(h.x, h.y, h.z); const b = ctx.world?.blocked?.(C.position, PV) ? 1 : 0; if (b !== h.occ) { h.occ = b; h.lp.frequency.setTargetAtTime(b ? 850 : 20000, t, 0.09); h.pn.rolloffFactor = b ? 1.6 : 1.0; } } }
      }
    },
  };
  const wake = () => { if (ac && ac.state !== 'running' && !ctx.paused) ac.resume().catch(() => {}); }; addEventListener('pointerdown', wake, { passive: true }); addEventListener('keydown', wake);
  return api;
}
