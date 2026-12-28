// The governor (04 PDF): keeps a laptop without a fan and a phone cool, and every frame evenly spaced.
//   const G = createGovernor(ctx); Object.assign(ctx.q, await G.detect());
//   every refresh: if (!G.shouldRender(t)) return; G.begin(); step(); draw(); G.end(); G.frame(cpuMs);
// Just before a frame is drawn it may send ctx.emit('quality', {scale, bloom, shadow, rain, fps, step, why}) and write the same values to ctx.q:
//   scale  inner picture, share of the canvas (the canvas never changes)     bloom  false = no bloom and no other extra pass
//   shadow 0 none, 1 map redrawn every frame, 2 every second frame (already done here through shadowMap.autoUpdate)
//   rain   number of streaks near the camera                                 fps    60 or 30
// Order of saving: resolution, bloom, shadow rate, rain, 30 fps. Never mesh, never animation.
//   still(on) nothing moves, 30 fps is enough · hold(sec) no change now (scare, fight peak) · menu(on) full screen menu: draw nothing · once() draw one frame anyway
//   mark(name) names what happens, for the long frame log · stats() · longFrames() · panel(on) · heat() opens the 20 minute test · report()
//   dt = seconds since the last drawn frame in whole refreshes: smoother than stamps rounded to 1 ms (Safari)
// Settings: quality 'auto' lets the governor work, 0..3 fixes everything. fps 30 or 60 is the most it will draw.
// URL: ?stats (or F9) numbers, ?heat (or ?heat=5 minutes) test, ?quality=2 fixed quality for pictures.
const F60 = 1000 / 60, MIN = 60000, HEAT = 9, DWELL = 10000;              // HEAT: busy ms allowed per 16.7 ms, average of 5 minutes
const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);

export const BUDGET = { desk: { ms: 9, calls: 120, tris: 5e5, tex: 450 }, phone: { ms: 22, calls: 70, tris: 1.8e5, tex: 200 } };
/** Resolution steps in canvas pixels per CSS pixel, one list per tier. Desk 2 and 3: the list of the plan. Phone: its 0.8 to 1.0. */
export const LADDER = { desk: [[0.85, 0.75, 0.65], [1, 0.92, 0.85, 0.75], [1.25, 1.1, 1, 0.85], [1.25, 1.1, 1, 0.85]], phone: [[0.8, 0.7], [1, 0.9, 0.8], [1, 0.9, 0.8], [1, 0.9, 0.8]] };
const PIXELS = { desk: [0.95e6, 1.5e6, 2.25e6, 3.7e6], phone: [0.5e6, 0.8e6, 1.1e6, 1.4e6] };   // most pixels of the inner picture, whatever the window size
const TIERS = {
  desk: [{ shadow: 0, bloom: 0, rain: 200, fps: 30 }, { shadow: 1, bloom: 1, rain: 400, fps: 60 }, { shadow: 1, bloom: 1, rain: 600, fps: 60 }, { shadow: 1, bloom: 1, rain: 600, fps: 60 }],
  phone: [{ shadow: 0, bloom: 0, rain: 120, fps: 30 }, { shadow: 0, bloom: 1, rain: 200, fps: 30 }, { shadow: 0, bloom: 1, rain: 200, fps: 30 }, { shadow: 0, bloom: 1, rain: 200, fps: 30 }],
};
const SCREENS = [30, 48, 50, 60, 72, 75, 85, 90, 100, 120, 144, 165, 180, 200, 240, 300, 360];   // real refresh rates

/** Draw every n-th refresh. Always a whole number, so the spacing is even: 60 Hz 1, 90 Hz 2 (45), 120 Hz 2, 144 Hz 3 (48). Only when the cap would cost a third
 *  of the speed (75 Hz: 37.5) the next faster even rate is taken. */
export function divider(hz, fps) { let n = Math.max(1, Math.ceil(hz / (fps * 1.06))); if (n > 1 && hz / n < fps * 0.7 && hz / (n - 1) <= fps * 1.27) n--; return n; }

/** GPU name to tier 0..3, -1 = unknown name (then the speed test decides). Careful on purpose. */
export function gpuTier(name = '', phone = false, astc = false) {
  let m; const s = String(name);
  if (/swiftshader|llvmpipe|softpipe|software|basic render|virgl|svga3d|paravirtual/i.test(s)) return 0;
  if ((m = /Apple M\d+( Pro| Max| Ultra)?/.exec(s))) return m[1] ? 3 : 2;
  if (/^Apple GPU/.test(s)) return phone ? -1 : astc ? 2 : 1;                 // Safari hides the name; only Apple's own chips have ASTC
  if (/Adreno.*X\d/i.test(s)) return 2;
  if ((m = /Adreno\D*(\d{3})/i.exec(s))) return +m[1] >= 730 && +m[1] !== 810 ? 2 : +m[1] >= 615 ? 1 : 0;
  if (/Immortalis/i.test(s)) return 2;
  if ((m = /Mali-G(\d+)/i.exec(s))) { const n = +m[1]; return n >= 710 ? 2 : n >= 510 || (n >= 68 && n < 100) ? 1 : 0; }
  if (/Mali/i.test(s)) return 0;
  if ((m = /Xclipse (\d)/i.exec(s))) return +m[1] >= 9 ? 2 : 1;
  if (/PowerVR/i.test(s)) return /GE8|G6|SGX/i.test(s) ? 0 : 1;
  if (/NVIDIA|GeForce|Quadro/i.test(s)) return /RTX|Quadro|GTX (10[678]|16|9[78]0)/i.test(s) ? 3 : /MX ?\d|GeForce GT |\d{3}M\b/i.test(s) ? 1 : 2;
  if (/Vega \d+ Graphics|Radeon\(TM\) Graphics|Radeon Graphics/i.test(s)) return 1;
  if (/Radeon.*\b[678][4-9]0M\b/i.test(s)) return 2;
  if (/Radeon.*(RX|Pro)/i.test(s)) return 3;
  if (/Radeon|AMD/i.test(s)) return 1;
  if (/Intel/i.test(s)) return /\bArc\b/i.test(s) ? 2 : /HD Graphics [2-4]\d{3}\b/i.test(s) ? 0 : 1;
  return -1;
}
/** Speed test result (billion shader loops per second) to tier. Limits come from published shader core counts, not from devices we measured. */
export const rateTier = (r, phone) => (phone ? (r < 5 ? 0 : r < 25 ? 1 : 2) : r < 3 ? 0 : r < 25 ? 1 : r < 160 ? 2 : 3);

/** The savings, step by step. css = CSS pixels of the window, canvas = its pixel ratio. cost = guessed GPU work compared with step 0. */
export function ladder({ phone, tier, bloom = 0, shadow = 0 }, css, canvas = 1) {
  const kind = phone ? 'phone' : 'desk', list = LADDER[kind][tier], cap = Math.sqrt(PIXELS[kind][tier] / Math.max(1, css)), out = [];
  for (const l of list) { const scale = Math.round(clamp(Math.min(l, (cap * l) / list[0]) / canvas, 0.35, 1) * 1000) / 1000; if (!out.length || scale < out[out.length - 1].scale * 0.97) out.push({ scale, bloom, shadow, rain: 1, cost: 1 }); }
  for (const s of out) s.cost = 0.25 + 0.75 * (s.scale / out[0].scale) ** 2;
  const less = (o, k) => { const a = out[out.length - 1]; out.push({ ...a, ...o, cost: a.cost * k }); };
  if (bloom) less({ bloom: 0 }, 0.92); if (shadow) less({ shadow: 2 }, 0.93); less({ rain: 0.5 }, 0.95);
  return out;
}

/** Texture memory of one three.js texture in bytes. */
const BPP = { 33776: 0.5, 33777: 0.5, 36196: 0.5, 37492: 0.5, 35840: 0.5, 35842: 0.5, 33778: 1, 33779: 1, 37496: 1, 37808: 1, 36492: 1, 36494: 1, 36495: 1 };
export function texBytes(t) {
  if (t?.isCompressedTexture && t.mipmaps?.length) { let b = 0; for (const m of t.mipmaps) b += m.data?.byteLength || 0; if (b) return b; }
  const i = t?.image ?? {}, w = i.width | 0, h = i.height | 0; return w * h * (BPP[t?.format] ?? (t?.type === 1016 ? 8 : t?.type === 1015 ? 16 : 4)) * (t?.generateMipmaps || t?.mipmaps?.length > 1 ? 4 / 3 : 1);
}

const NB = 512;
/** Frame times (in 1/100 ms) in bins of 0.25 ms: percentiles without sorting. */
function hist() {
  const b = new Uint32Array(NB), bin = (u) => (u >= (NB - 1) * 25 ? NB - 1 : (u / 25) | 0); let n = 0, sum = 0, tail = 0;
  return {
    n: () => n, sum: () => sum,
    add(u) { const i = bin(u); b[i]++; n++; sum += u; if (i === NB - 1) tail += u; }, del(u) { const i = bin(u); b[i]--; n--; sum -= u; if (i === NB - 1) tail -= u; },
    clear() { b.fill(0); n = sum = tail = 0; },
    at(p) { if (!n) return 0; let c = p * n, i = 0; while (i < NB - 1 && c > b[i]) c -= b[i++]; return i === NB - 1 ? tail / Math.max(1, b[i]) / 100 : (i + (b[i] ? c / b[i] : 0)) / 4; },
    low() { if (!n) return 0; const k = Math.max(1, n * 0.01); let c = k, s = 0; for (let i = NB - 1; i >= 0 && c > 0; i--) if (b[i]) { const m = Math.min(c, b[i]); s += m * (i === NB - 1 ? tail / b[i] / 100 : i / 4 + 0.125); c -= m; } return (1000 * k) / s; },   // average speed of the slowest 1 percent
    under(ms) { if (!n) return 0; let c = 0; for (let i = 0; i < NB - 1 && i / 4 < ms; i++) c += b[i]; return c / n; },
  };
}

const SIZE = 256, PX = SIZE * SIZE;
/** A tiny WebGL2 context of its own: GPU name, speed, clock. The game's context is not touched and nothing is on screen. */
function openProbe(env, clock) {
  const c = env.document.createElement('canvas'); c.width = c.height = 4;
  const gl = c.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance' }); if (!gl) return null;
  const dbg = gl.getExtension('WEBGL_debug_renderer_info'), name = String(gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER) ?? ''), P = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, 'void main(){ gl_Position = vec4(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1., 0., 1.); }'], [gl.FRAGMENT_SHADER, 'precision highp float; uniform int n; uniform vec4 s; out vec4 o; void main(){ vec4 a = gl_FragCoord.xyxy * .0017 + s, b = a.wzyx + .3; for (int i = 0; i < n; i++) { a = a * b + s; b = fract(b * 1.7 + a.yzwx * .31); } o = fract(a + b); }']]) { const x = gl.createShader(t); gl.shaderSource(x, '#version 300 es\n' + s); gl.compileShader(x); gl.attachShader(P, x); }
  gl.linkProgram(P); gl.useProgram(P); const uN = gl.getUniformLocation(P, 'n'), uS = gl.getUniformLocation(P, 's'), px = new Uint8Array(4);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, SIZE, SIZE); gl.bindFramebuffer(gl.FRAMEBUFFER, gl.createFramebuffer()); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, gl.getParameter(gl.TEXTURE_BINDING_2D), 0); gl.viewport(0, 0, SIZE, SIZE);
  const draw = (k, n) => { gl.uniform1i(uN, n); for (let i = 0; i < k; i++) { gl.uniform4f(uS, 0.11 + i * 0.003, 0.2, 0.3, 0.17); gl.drawArrays(gl.TRIANGLES, 0, 3); } }, run = (k, n) => { const t = clock(); draw(k, n); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return Math.max(clock() - t, 0.3); };
  const ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'), q = ext && gl.createQuery(); let nRef = 1, wait = false;
  return {
    name, astc: !!gl.getExtension('WEBGL_compressed_texture_astc'), maxTex: gl.getParameter(gl.MAX_TEXTURE_SIZE), timer: !!ext,
    /** 40 off-screen frames, normally about 150 ms; stops early on a slow machine. Billion loops per second. */
    speed(limit = 150) { const t0 = clock(); run(1, 4); let r = (4 * 32 * PX) / run(4, 32); for (let i = 0; i < 3 && clock() - t0 < limit; i++) { const n = clamp(Math.round((r * 36) / (12 * PX)), 1, 8192); r = Math.max(r, (12 * n * PX) / run(12, n)); } nRef = clamp(Math.round((r * 0.5) / PX), 1, 8192); return r / 1e6; },
    ref() { if (!ext || wait) return; gl.beginQuery(ext.TIME_ELAPSED_EXT, q); draw(1, nRef); gl.endQuery(ext.TIME_ELAPSED_EXT); gl.flush(); wait = true; },      // the same small job again and again: its time tells the clock
    read() { if (!wait || !gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) return 0; wait = false; return gl.getParameter(ext.GPU_DISJOINT_EXT) ? 0 : gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6; },
    close() { gl.getExtension('WEBGL_lose_context')?.loseContext(); },
  };
}
let sink = 0; const cpuSpeed = (clock) => { let best = 1e9; for (let k = 0; k < 3; k++) { const t = clock(); let x = 1; for (let i = 0; i < 1.5e7; i++) x = (Math.imul(x, 1103515245) + 12345) | 0; sink += x; best = Math.min(best, Math.max(0.5, clock() - t)); } return best; };

export function createGovernor(ctx = {}, opts = {}) {
  const env = opts.env ?? globalThis, doc = env.document, nav = env.navigator ?? {}, clock = opts.now ?? (() => performance.now()), later = opts.later ?? ((f, ms) => setTimeout(f, ms));
  const offs = [], listen = (el, ev, fn, o) => { if (el?.addEventListener) { el.addEventListener(ev, fn, o); offs.push(() => el.removeEventListener(ev, fn, o)); } }, safe = (f, d) => { try { return f() ?? d; } catch { return d; } };
  const url = safe(() => new URLSearchParams(env.location.search), null) ?? new URLSearchParams();
  // Everything that changes per frame sits in these objects and typed arrays, so a frame makes no garbage.
  const S = {
    T: F60, call: -1e9, grid: 0, tick: 0, last: 0, drawn: 0, div: 1, fullDiv: 1, each: F60, full: F60, want: 60, idle: true, idleAt: -1e9, need: 8, test: 0, cand: 0, candN: 0, ivN: 0, idlN: 0,          // pacing
    block: 0, gap: true, once: false, still: false, stillAt: 0, calmOn: false, holdTo: 0, settle: 0, begun: false, skip: 0, frames: 0, t0: 0,
    auto: true, base: 60, fps: 60, low: false, lv: 0, dirty: '', changed: -1e9, raised: -1e9, upAt: 0, fails: 0, try60: 0, back60: -1e9, fails60: 0, calm: 0, bad: 0, every: 1, chk: 0, chkLoad: 0, chkWant: 1, heatOff: 0,   // decisions
    cpu: 0, gpu: 0, gpuAt: -1e9, clock: 0, ref: 0, ref0: 0, refAt: 0, slow: 6, fast: 6, w: 0, h: 0, ratio: 1,
    n1: 0, t1: 0, fpsNow: 0, calls: 0, tris: 0, late: 0, longest: 0, mark: '', markAt: 0, tex: 0, texAt: -1e9, head: 0, count: 0, longN: 0, panelAt: 0, showing: false,
  };
  const W = { n: 0, sum: 0, m1: 0, m2: 0, late: 0, cpu: 0, gpu: 0, gn: 0, at: 0 }, iv = new Float32Array(64), srt = new Float32Array(64), idl = new Float32Array(8);
  const B = { b: new Float64Array(60).fill((6 / F60) * 5000), i: 0, end: 0 }, ring = new Uint16Array(96000), all = hist(), LN = 48, long = { t: new Float64Array(LN), ms: new Float32Array(LN), since: new Float32Array(LN), name: new Array(LN).fill('') }, changes = [];
  const D = { phone: false, touch: false, tier: 2, known: true, gpu: '', rate: 0, maxTex: 0, cores: 0, mem: 0 }; let base = { ...TIERS.desk[2], tier: 2 }, steps = ladder({ tier: 2, bloom: 1, shadow: 1 }, 1.4e6, 1.25), probe = null, ui = null, ready = false;

  // ---- start values ----------------------------------------------------------------------
  function look() {
    const mm = (s) => safe(() => env.matchMedia(s).matches, false), ua = nav.userAgent ?? '', scr = env.screen ?? {}, short = Math.min(scr.width || 1e4, scr.height || 1e4), points = nav.maxTouchPoints | 0, coarse = mm('(pointer: coarse)');
    D.touch = mm('(hover: none) and (pointer: coarse)'); D.phone = ctx.q?.phone === true || nav.userAgentData?.mobile === true || /iPhone|iPod|iPad|Android/.test(ua) || (/Mac/.test(nav.platform ?? '') && points > 1) || ((points > 0 || 'ontouchstart' in env) && coarse && short < 900);
    probe = safe(() => (opts.probe === undefined ? openProbe(env, clock) : opts.probe?.()), null); D.gpu = probe?.name ?? ''; D.maxTex = probe?.maxTex ?? 0; D.rate = safe(() => probe?.rate ?? probe?.speed?.(), 0) || 0; D.cores = nav.hardwareConcurrency | 0; D.mem = nav.deviceMemory || 0;
    let t = gpuTier(D.gpu, D.phone, probe?.astc); const r = rateTier(D.rate, D.phone); D.known = t >= 0;
    if (!D.known) t = D.rate ? Math.min(r, 2) : 1; else if (D.rate && r < t - 1) t--;                                  // far slower than its name promises: battery saver, virtual machine
    if ((D.mem && D.mem <= 3) || (D.cores && D.cores <= 2) || (D.maxTex && D.maxTex < 8192 && !D.phone)) t = Math.min(t, 1); if (D.maxTex && D.maxTex < 4096) t = 0;
    D.tier = clamp(t, 0, 3); if (probe?.timer) safe(() => probe.ref()); else { safe(() => probe?.close?.()); probe = null; }  // the GPU is awake now: the clock test starts from full speed
  }
  const ask = (k) => safe(() => (k === 'quality' && url.has(k) ? url.get(k) : ctx.settings?.get?.(k)), undefined);
  function choose(first) {                                                                                          // the player's settings win
    const ql = ask('quality'), fx = ql == null || ql === 'auto' || !(+ql >= 0) ? -1 : clamp(+ql | 0, 0, 3), f = +ask('fps') || 0, had = base.shadow; S.auto = fx < 0; const tier = S.auto ? D.tier : fx;
    base = { ...TIERS[D.phone ? 'phone' : 'desk'][tier], tier }; if (!first) base.shadow = had;                       // shadows on or off would rebuild every material: only at the start
    S.base = f === 30 ? 30 : f === 60 && !(D.phone && !D.touch) ? 60 : D.phone ? 30 : 60; S.low = S.auto && S.base > 30 && base.fps === 30; S.try60 = (S.call > 0 ? S.call : 0) + 3 * MIN; S.fps = S.low ? 30 : S.base; build(); S.lv = S.auto && first && (!D.known || (D.phone && tier === 1)) ? Math.min(1, steps.length - 1) : 0; pace();
  }
  function build() { steps = ladder({ phone: D.phone, tier: base.tier, bloom: base.bloom, shadow: base.shadow }, S.w * S.h || 1.4e6, S.ratio); S.lv = Math.min(S.lv, steps.length - 1); }
  async function detect() {
    try {
      look(); S.w = env.innerWidth || 1470; S.h = env.innerHeight || 956; const kind = D.phone ? 'phone' : 'desk', dpr = env.devicePixelRatio || 1; S.ratio = Math.round(Math.min(dpr, D.phone ? 1 : 1.25, Math.max(0.7, Math.sqrt((1.4 * PIXELS[kind][D.tier]) / (S.w * S.h)))) * 1000) / 1000;
      choose(true); const raf = env.requestAnimationFrame; if (raf) { let last = 0, n = 45; const f = (t) => { if (t - last < 100 && t > last) idle(t - last, t); last = t; if (--n) raf.call(env, f); }; raf.call(env, f); }   // learn the refresh rate while things load
    } catch (e) { console.warn('governor', e); if (!(S.ratio > 0)) S.ratio = 1; }
    ready = true; S.dirty = 'start'; const s = steps[S.lv];
    return { phone: D.phone, tier: base.tier, shadow: base.shadow, texScale: D.phone || base.tier === 0 || (D.mem && D.mem <= 4) ? 0.5 : 1, rain: Math.round(base.rain * s.rain), fps: S.fps, pixelRatio: S.ratio, scale: s.scale, bloom: !!s.bloom };
  }

  // ---- refresh rate and pacing ---------------------------------------------------------------
  function pace() { const hz = 1000 / S.T; S.fullDiv = divider(hz, S.fps); S.div = divider(hz, S.want = S.calmOn ? Math.min(30, S.fps) : S.fps); S.full = S.fullDiv * S.T; S.each = S.div * S.T; S.skip = 2; fresh(S.call); }
  function setT(ms) { S.T = ms; S.cand = 0; S.candN = 0; S.grid = S.call; pace(); }
  function seen(d) {                                                                                                 // every 16 calls: the shortest cluster of the last 64 intervals is the refresh time
    iv[S.ivN++ & 63] = d; if (S.ivN & 15 || S.ivN < 32) return; const n = Math.min(64, S.ivN);
    for (let i = 0; i < n; i++) { const x = iv[i]; let j = i - 1; while (j >= 0 && srt[j] > x) { srt[j + 1] = srt[j]; j--; } srt[j + 1] = x; }
    const lo = srt[(n * 0.15) | 0], a = lo * 0.85 - 0.5, b = lo * 1.2 + 0.6; let s = 0, c = 0; for (let i = 0; i < n; i++) if (srt[i] > a && srt[i] < b) { s += srt[i]; c++; } const m = s / c; if (c < n * 0.3) return;
    if (m < S.T * 0.9) { S.candN = Math.abs(m / S.cand - 1) < 0.03 ? S.candN + 1 : 1; S.cand = m; const r = screen(m); if ((r && S.candN > 1) || S.candN > 5) setT(r || m); }                                   // a faster screen is always true
    else if (m < S.T * 1.06) { S.candN = 0; S.T += (m - S.T) * 0.15; S.full = S.fullDiv * S.T; S.each = S.div * S.T; }
  }
  function screen(ms) { const hz = 1000 / ms; let best = 0, e = 0.04; for (let i = 0; i < SCREENS.length; i++) { const d = Math.abs(hz / SCREENS[i] - 1); if (d < e) { e = d; best = 1000 / SCREENS[i]; } } return best; }
  function idle(d, now) {                                                                                             // refreshes without work in between. Only these may say "this screen is slower": a busy GPU looks the same otherwise
    idl[S.idlN++ & 7] = d; if (S.idlN < S.need) return; let lo = 1e9, hi = 0, s = 0; const n = Math.min(8, S.idlN); for (let i = 0; i < n; i++) { const x = idl[i]; if (x < lo) lo = x; if (x > hi) hi = x; s += x; }
    if (lo > S.T * 1.13) { if (hi < lo * 1.25 + 1) { const r = screen(s / n); if (r) { setT(r); S.idleAt = now; } } S.idlN = 0; } else S.idleAt = now; S.need = 8;
  }
  function shouldRender(t) {
    const now = t ?? clock(), d = now - S.call; if (d < 0.5) return false; S.call = now;                                // second caller in the same refresh
    if (!S.begun) { S.begun = true; S.settle = now + 2000; B.end = now + 5000; W.at = now; S.grid = now; if (!ready) { ready = true; if (ctx.q) { D.phone = !!ctx.q.phone; D.tier = ctx.q.tier ?? 2; S.ratio = ctx.q.pixelRatio ?? 1; S.w ||= env.innerWidth || 1470; S.h ||= env.innerHeight || 956; } choose(true); } }
    spend(now); if (d < 100) { seen(d); if (S.idle) idle(d, now); }
    const n = Math.max(1, Math.round((now - S.grid) / S.T)), err = now - S.grid - n * S.T; S.grid = Math.abs(err) > S.T * 0.5 ? now : S.grid + n * S.T + err * 0.12; S.tick += n;   // whole refreshes on a grid that follows slowly: jitter does not change the count
    if (S.showing && now > S.panelAt) { S.panelAt = now + 250; ui.draw(); }
    if (S.block || ctx.paused || doc?.hidden) { S.idle = true; S.gap = true; if (!S.once) return false; }
    if (S.test > 0 && !S.gap) { S.test--; S.idle = true; return false; }
    const calm = S.still && now - S.stillAt > 500 && now > S.holdTo; if (calm !== S.calmOn) { S.calmOn = calm; pace(); }
    const since = S.tick - S.last; if (!S.gap && (since < S.div || now - S.drawn < S.each * 0.7)) { S.idle = true; return false; }
    const dt = now - S.drawn; if (S.gap || dt > 3000) { api.dt = S.each / 1000; S.settle = Math.max(S.settle, now + 500); fresh(now); } else { api.dt = Math.min(0.05, (since * S.T) / 1000); record(dt, now); }
    S.last = S.tick; S.drawn = now; S.idle = false; S.gap = false; S.once = false; S.frames++; if (S.dirty) apply(now); S.t0 = clock(); return true;
  }
  function fresh(now) { W.n = W.sum = W.m1 = W.m2 = W.late = W.cpu = W.gpu = W.gn = 0; W.at = now; }
  function record(dt, now) {
    S.n1++; S.t1 += dt; if (S.t1 >= 500) { S.fpsNow = (S.n1 * 1000) / S.t1; S.n1 = 0; S.t1 = 0; }
    const u = clamp(Math.round((S.calmOn ? dt - S.each + S.full : dt) * 100), 1, 65535); all.add(u); ring[S.head] = u; S.head = (S.head + 1) % ring.length; S.count++;                       // planned calm frames count as on time
    while (S.count >= ring.length || all.sum() > 20 * MIN * 100) { all.del(ring[(S.head - S.count + ring.length) % ring.length]); S.count--; }
    const miss = dt > S.each + S.T * 0.6; if (miss) S.late++; if (dt > S.longest) S.longest = dt;
    if (dt > S.each + 28) { const i = S.longN++ % LN; long.t[i] = now; long.ms[i] = dt; long.name[i] = S.mark; long.since[i] = now - dt - S.markAt; }
    if (S.skip > 0) S.skip--; else { const r = Math.min(dt / S.each, 4); W.n++; W.sum += r; if (miss) W.late++; if (r > W.m1) { W.m2 = W.m1; W.m1 = r; } else if (r > W.m2) W.m2 = r; }
    if (H.on) minute(dt, u, miss, now);
  }

  // ---- GPU time: timer query, else one late look at a fence, else nothing --------------------------------
  const G = { gl: null, ext: null, mode: 0, tried: false, q: [], head: 0, tail: 0, open: false, zero: 0, sync: null, at: 0, est: 5, d: 1, dir: 0 };
  function gpuInit() { G.tried = true; try { const gl = (G.gl = opts.gl ?? ctx.renderer?.getContext?.()); if (!gl?.fenceSync) return; G.ext = opts.timer === false ? null : gl.getExtension('EXT_disjoint_timer_query_webgl2'); if (G.ext) { for (let i = 0; i < 6; i++) G.q.push(gl.createQuery()); G.mode = 1; } else G.mode = 2; } catch { G.mode = 0; } }
  function begin() {
    if (!G.tried) gpuInit(); if (S.every > 1 && ctx.renderer) ctx.renderer.shadowMap.autoUpdate = S.frames % S.every === 0;       // three keeps the old map and its matrix: the shadow just updates less often
    if (G.mode === 1 && !G.open && !(S.frames & 3) && G.head - G.tail < 6) { G.gl.beginQuery(G.ext.TIME_ELAPSED_EXT, G.q[G.head % 6]); G.open = true; }
  }
  function end() {
    if (G.open) { G.gl.endQuery(G.ext.TIME_ELAPSED_EXT); G.open = false; G.head++; if (probe && S.drawn > S.refAt) { S.refAt = S.drawn + 1500; probe.ref(); } }
    else if (G.mode === 2 && !G.sync && !(S.frames & 7)) { const gl = G.gl; G.sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); G.at = clock(); later(peek, Math.round(G.est)); }
  }
  function peek() {                                                                                                  // was the GPU done after `est` ms? Yes: guess less, no: guess more. Finds the middle with one timer per sample
    const gl = G.gl, ms = clock() - G.at; let done = true; try { done = gl.getSyncParameter(G.sync, gl.SYNC_STATUS) === gl.SIGNALED; gl.deleteSync(G.sync); } catch { G.mode = 0; } G.sync = null;
    const dir = !done ? 1 : ms < G.est + 1.6 ? -1 : 0; if (!dir) { if (ms < G.est) G.est = ms; return; } G.d = clamp(dir === G.dir ? G.d * 1.5 : G.d * 0.5, 0.25, 4); G.dir = dir; G.est = clamp((dir > 0 ? Math.max(ms, G.est) : G.est) + dir * G.d, 0.5, 80); gpuTime(Math.max(0.3, G.est - 0.8));
  }
  function poll() {
    if (G.mode === 1 && G.tail < G.head) { const gl = G.gl, q = G.q[G.tail % 6]; if (gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) { G.tail++; const bad = gl.getParameter(G.ext.GPU_DISJOINT_EXT), ns = gl.getQueryParameter(q, gl.QUERY_RESULT); if (!bad) { if (ns > 0) { G.zero = 0; gpuTime(ns / 1e6); } else if (++G.zero > 40) G.mode = 2; } } }
    if (probe) { const r = probe.read(); if (r > 0) { S.ref0 = S.ref0 ? Math.min(S.ref0, r) : r; S.ref = S.ref ? Math.min(r, S.ref * 1.08) : r; S.clock = clamp(S.ref0 / S.ref, 0.1, 1); } }
  }
  /** GPU time of one frame. k = clock compared with full speed: chips lower their clock at light load, then 12 busy ms may be only 4 ms of work. */
  function gpuTime(ms, k = 0) { if (!(ms > 0 && ms < 1000)) return; S.gpu = S.gpu ? S.gpu + (ms - S.gpu) * 0.2 : ms; S.gpuAt = S.call; W.gpu += ms; W.gn++; if (k > 0) S.clock = S.clock ? S.clock + (Math.min(1, k) - S.clock) * 0.2 : Math.min(1, k); }

  // ---- load over time and decisions ---------------------------------------------------------------
  function spend(now) {                                                                                              // buckets of 5 seconds, 60 of them: the last 5 minutes
    if (now < B.end) return; if (now - B.end > 6 * MIN) { B.b.fill(0); B.end = now; }
    while (now >= B.end) { B.end += 5000; let s = 0; for (let i = 0; i < 60; i++) s += B.b[i]; S.slow = (s / 300000) * F60; S.fast = ((B.b[B.i] + B.b[(B.i + 59) % 60] + B.b[(B.i + 58) % 60]) / 15000) * F60; B.i = (B.i + 1) % 60; B.b[B.i] = 0; }
  }
  const gpuOk = () => S.gpuAt > S.call - 5000, known = () => S.clock > 0 && gpuOk();
  function frame(cpuMs) {
    if (G.open) end(); const cpu = cpuMs >= 0 ? cpuMs : clock() - S.t0, now = S.drawn; poll(); S.cpu += (cpu - S.cpu) * 0.05; W.cpu += cpu;
    // Heat of this frame. A CPU core at work costs about half of what the GPU costs. Without the clock only a full GPU counts as hot, without any GPU time late frames do.
    const half = cpu * 0.5; B.b[B.i] += known() ? S.gpu * S.clock + half : gpuOk() ? (S.gpu > S.each * 0.9 ? S.gpu + half : Math.min(S.gpu + half, (HEAT * 0.8 * S.each) / F60)) : cpu + (W.n ? Math.max(0, W.sum / W.n - 1) * S.each : 0);
    const info = ctx.renderer?.info; S.calls = ctx.drawn ?? info?.render?.calls ?? 0; S.tris = ctx.tris ?? info?.render?.triangles ?? 0; if (H.on) { if (S.calls > H.calls) H.calls = S.calls; if (S.tris > H.tris) H.tris = S.tris; }
    if (W.n >= 120 || (W.n >= 24 && now - W.at > 4000)) judge(now);
  }
  function judge(now) {
    const n = W.n, avg = (W.sum - W.m1 - W.m2) / (n - 2), late = W.late / n, sec = (now - W.at) / 1000, cpu = W.cpu / n, gpu = W.gn ? W.gpu / W.gn : S.gpu; fresh(now);      // the two worst frames do not count: one hitch is not a slow machine
    if (!S.auto || now < S.holdTo || now < S.settle) { S.bad = 0; return; }
    S.calm = avg < 1.05 && late < 0.04 ? S.calm + sec : 0; S.bad = avg > 1.12 && late > 0.1 ? S.bad + 1 : 0; if (S.fails && now - S.raised > 5 * MIN) S.fails = 0;
    if (S.chk && now - S.chk > 20000) { if (1 - S.fast / S.chkLoad < 0.3 * (1 - S.chkWant)) S.heatOff = now + 5 * MIN; S.chk = 0; }                                              // the last heat step changed nothing: do not throw away more picture for it
    if (now - S.changed < DWELL) return;
    if (S.bad > 1 || (S.bad && avg > 1.35)) {
      if (now - S.idleAt > MIN) { S.test = 4; S.idlN = 0; S.need = 3; return; }                                      // too slow, or did the system lower the refresh rate (Low Power Mode)? Four empty refreshes tell
      if (gpuOk() && gpu < S.each * 0.55 && cpu > S.each * 0.8) { if (!S.low && S.base > 30) { fall(now); change(now, S.lv, 'cpu'); } return; }                                         // fewer pixels would not help the CPU
      lower(now, 'load', clamp(gpuOk() && gpu > S.each * 0.6 ? (0.85 * S.each) / gpu : 0.9 / avg, 0.1, 0.92));
    } else if (S.slow > HEAT && S.fast > HEAT * 0.97 && now > S.heatOff) lower(now, 'heat', (0.9 * HEAT) / S.fast);
    else if (now > S.upAt) raise(now);
  }
  function fall(now) { S.low = true; S.fps = 30; if (now - S.back60 < 3 * MIN) S.fails60++; S.try60 = now + Math.min(20, 3 * 2 ** S.fails60) * MIN; }
  function lower(now, why, f) {
    const last = steps.length - 1, c = steps[S.lv].cost * f; let s = S.lv + 1; while (s <= last && steps[s].cost > c) s++; if (why === 'heat' && S.lv < last) s = Math.min(s, S.lv + 2, last);
    if (now - S.raised < 90000) { S.fails++; S.upAt = now + Math.min(20, 2 ** S.fails) * MIN; }                        // the last step up was a mistake: wait longer before the next try
    if (s > last) { if (!S.low && S.base > 30) { fall(now); s = 0; while (s < last && steps[s].cost > c * 1.8) s++; } else if (S.lv === last) return; else s = last; }    // nothing left: 30 fps, and half of the time it frees goes back into sharpness
    if (why === 'heat') { S.chk = now; S.chkLoad = S.fast; S.chkWant = S.low && S.want > 30 ? 0.5 : steps[s].cost / steps[S.lv].cost; } change(now, s, why);
  }
  /** Highest step that keeps the load clearly under the limit at this frame time, or -1. */
  function fits(each) { const work = (S.gpu * S.clock) / steps[S.lv].cost, h = S.cpu * 0.5; for (let s = 0; s < steps.length; s++) if (((work * steps[s].cost + h) * F60) / each < HEAT * 0.85) return s; return -1; }
  function raise(now) {
    const k = known(), u = gpuOk() ? S.gpu / S.full : 0.8, cool = !k || S.slow < HEAT * 0.95;
    if (S.low && now > S.try60 && S.calm > 60 && cool) {                                                             // long later: is 60 possible again?
      const s = k ? fits(divider(1000 / S.T, 60) * S.T) : u < 0.4 ? S.lv : steps.length - 1; if (s < 0) S.try60 = now + MIN; else { S.low = false; S.fps = S.base; S.back60 = now; change(now, s, 'calm'); return; }
    }
    if (S.lv === 0 || !cool) return; let s = S.lv - 1; if (k) { if (S.calm < 30) return; s = fits(S.full); if (s < 0 || s >= S.lv) return; } else if (u > 0.92 || S.calm < (u < 0.7 ? 30 : 120)) return;
    S.raised = now; change(now, s, 'calm');
  }
  function change(now, s, why) { S.lv = s; S.changed = now; S.calm = 0; S.bad = 0; S.dirty = why; }
  function apply(now) {                                                                                              // runs right before a frame is drawn: the new size and the new picture arrive together
    const s = steps[S.lv], why = S.dirty, q = (ctx.q ??= {}), v = { scale: s.scale, bloom: !!s.bloom, shadow: base.shadow ? s.shadow : 0, rain: Math.round(base.rain * s.rain), fps: S.fps, step: S.lv, why }; S.dirty = '';
    if (S.every > 1 && s.shadow < 2 && ctx.renderer) ctx.renderer.shadowMap.autoUpdate = true; S.every = Math.max(1, s.shadow); q.scale = v.scale; q.bloom = v.bloom; q.shadow = v.shadow; q.rain = v.rain; q.fps = v.fps; pace(); S.skip = 4;
    changes.push({ t: now, ratio: S.ratio * s.scale, w: Math.round(S.w * S.ratio * s.scale), h: Math.round(S.h * S.ratio * s.scale), ...v }); if (changes.length > 300) changes.shift(); ctx.emit?.('quality', v);
  }

  // ---- calls from the game ----------------------------------------------------------------------
  const flag = (bit, on) => { S.block = on ? S.block | bit : S.block & ~bit; S.gap = true; }, at = () => (S.call > 0 ? S.call : clock());
  const menu = (on) => flag(2, !!on), pause = (on) => flag(1, !!on), hold = (sec = 3) => { S.holdTo = Math.max(S.holdTo, at() + Math.min(sec, 30) * 1000); S.settle = Math.max(S.settle, S.holdTo + 1000); fresh(at()); };
  const still = (on) => { if (!!on !== S.still) { S.still = !!on; S.stillAt = at(); } }, once = () => { S.once = true; };
  function mark(name, sec) { S.mark = String(name); S.markAt = at(); if (S.mark.startsWith('scene')) { S.settle = Math.max(S.settle, S.markAt + 2500); S.bad = 0; } if (sec) hold(sec); }       // a scene that just loaded stutters a little: no reason to blur it
  ctx.on?.('size', (e) => { if (!(e?.w > 0)) return; S.w = e.w; S.h = e.h; S.ratio = ctx.q?.pixelRatio ?? S.ratio; const old = steps[S.lv].scale; build(); if (steps[S.lv].scale !== old) S.dirty ||= 'size'; if (S.block) S.once = true; });
  ctx.on?.('settings', (e) => { if (!ready || (e?.key && e.key !== 'quality' && e.key !== 'fps')) return; choose(false); S.changed = at(); S.dirty = 'user'; });
  ctx.on?.('paused', () => { S.gap = true; }); listen(doc, 'visibilitychange', () => { S.gap = true; });

  // ---- numbers ----------------------------------------------------------------------------
  const out = { fps: 0, target: 0, hz: 0, calm: false, low1: 0, avg: 0, p50: 0, p95: 0, p99: 0, longest: 0, late: 0, onTime: 0, cpu: 0, gpu: 0, clock: 0, gpuFrom: '', load: 0, loadNow: 0, budget: HEAT, scale: 1, pixelRatio: 1, width: 0, height: 0, step: 0, steps: 0, calls: 0, triangles: 0, textures: 0, geometries: 0, programs: 0, texMB: 0, heapMB: 0, frames: 0 };
  function texWalk(now) {                                                                                             // assets.cache holds promises of textures; every 5 seconds is enough
    S.texAt = now; let b = 0; const seenT = new Set(), add = (t) => { if (t?.isTexture && !seenT.has(t)) { seenT.add(t); b += texBytes(t); } }; if (ctx.assets?.bytes != null) { S.tex = +(typeof ctx.assets.bytes === 'function' ? ctx.assets.bytes() : ctx.assets.bytes) / 1048576 || 0; return; }
    for (const p of ctx.assets?.cache?.values?.() ?? []) Promise.resolve(p).then(add, () => {}); Promise.resolve().then(() => 0).then(() => 0).then(() => { S.tex = b / 1048576; });
  }
  /** The same object every time: copy what you want to keep. Percentiles cover the last 20 minutes. */
  function stats() {
    const now = at(), i = ctx.renderer?.info, s = steps[S.lv]; if (now - S.texAt > 5000) safe(() => texWalk(now)); const o = out; o.fps = S.fpsNow; o.target = 1000 / S.full; o.hz = 1000 / S.T; o.calm = S.calmOn; o.low1 = all.low(); o.avg = all.n() ? (all.n() * 1e5) / all.sum() : 0; o.p50 = all.at(0.5); o.p95 = all.at(0.95); o.p99 = all.at(0.99); o.longest = S.longest; o.late = S.late; o.onTime = all.under(S.full + 1); o.cpu = S.cpu; o.gpu = gpuOk() ? S.gpu : 0; o.clock = S.clock; o.gpuFrom = gpuOk() ? ['outside', 'timer', 'fence'][G.mode] : 'none'; o.load = S.slow; o.loadNow = S.fast; o.scale = s.scale; o.pixelRatio = S.ratio * s.scale; o.width = Math.round(S.w * o.pixelRatio); o.height = Math.round(S.h * o.pixelRatio); o.step = S.lv; o.steps = steps.length - 1; o.calls = S.calls; o.triangles = S.tris; o.textures = i?.memory?.textures ?? 0; o.geometries = i?.memory?.geometries ?? 0; o.programs = i?.programs?.length ?? 0; o.texMB = S.tex; o.heapMB = safe(() => env.performance.memory.usedJSHeapSize / 1048576, 0); o.frames = S.frames; return o;
  }
  const longFrames = () => { const r = [], n = Math.min(LN, S.longN); for (let k = 0; k < n; k++) { const i = (S.longN - n + k) % LN; r.push({ t: long.t[i], ms: long.ms[i], after: long.name[i], since: long.since[i] / 1000 }); } return r; };
  function reset() { all.clear(); S.head = S.count = S.longN = S.late = S.longest = 0; }

  // ---- 20 minute heat test -------------------------------------------------------------------
  const STORE = 'muskin.heat', H = { on: false, len: 20, ms: 0, n: 0, ok: 0, calls: 0, tris: 0, calm: 0, mh: hist(), mn: 0, mms: 0, rows: [], feel: '', t0: 0, wall: 0, gpu: [0, 0], cpu: [0, 0], heap: [0, 0], bat: [null, null], from: 0, state: '' };
  const speed = () => safe(() => { const own = opts.probe === undefined ? openProbe(env, clock) : null, r = own?.speed(250) ?? 0; own?.close(); return r; }, 0), battery = (i) => { safe(() => nav.getBattery?.().then((b) => { H.bat[i] = { k: b.level, on: b.charging, t: Date.now() }; }, () => {})); };
  function startHeat(min = H.len) {
    reset(); Object.assign(H, { len: min, ms: 0, n: 0, ok: 0, calls: 0, tris: 0, calm: 0, mn: 0, mms: 0, rows: [], feel: '', wall: Date.now(), state: '' }); H.mh.clear(); H.gpu[0] = speed(); H.cpu[0] = safe(() => cpuSpeed(clock), 0); H.gpu[1] = H.cpu[1] = 0; H.heap[0] = stats().heapMB; H.bat[0] = H.bat[1] = null; battery(0); H.t0 = at(); H.from = changes.length; H.on = true; S.gap = true; ui?.pill(true);
  }
  function minute(dt, u, miss, now) {
    H.ms += dt; H.n++; if (!miss) H.ok++; if (S.calmOn) H.calm++; H.mh.add(u); H.mn++; H.mms += dt; if (H.mms < MIN && H.ms < H.len * MIN) return;
    H.rows.push([H.mms / 1000, (H.mn * 1000) / H.mms, H.mh.low(), gpuOk() ? S.gpu : 0, S.clock, S.cpu, S.fast, steps[S.lv].scale * S.ratio]); H.mh.clear(); H.mn = 0; H.mms = 0; if (H.ms >= H.len * MIN) { H.on = false; later(() => endHeat('poora'), 0); } else later(() => keep(true), 0);
  }
  function endHeat(state) { H.on = false; H.state = state; flag(8, true); H.gpu[1] = speed(); H.cpu[1] = safe(() => cpuSpeed(clock), 0); H.heap[1] = stats().heapMB; battery(1); safe(() => doc.exitPointerLock?.()); ui?.pill(false); later(() => { keep(false); ui?.result(); }, 60); }
  const keep = (open) => safe(() => env.localStorage.setItem(STORE, JSON.stringify({ open, text: report() }))), mmss = (s) => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`, f1 = (x) => (Number.isFinite(x) ? x.toFixed(1) : '0.0');
  function browser() { const ua = nav.userAgent ?? ''; for (const [n, k] of [['Edge', 'Edg'], ['Opera', 'OPR'], ['Samsung Internet', 'SamsungBrowser'], ['Chrome iOS', 'CriOS'], ['Firefox iOS', 'FxiOS'], ['Firefox', 'Firefox'], ['Chrome', 'Chrome'], ['Safari', 'Version']]) { const m = new RegExp(k + '/([\\d.]+)').exec(ua); if (m) return `${n} ${m[1].split('.').slice(0, 2).join('.')}`; } return 'browser?'; }
  /** Plain text for the player to paste to us. Works without a test too (then it covers the last 20 minutes). */
  function report() {
    const s = stats(), R = H.rows, a = R[0], z = R[R.length - 1], keepPct = R.length > 1 ? (z[1] / a[1]) * 100 : 0, L = [], sp = (p) => (p[0] && p[1] ? `${Math.round(p === H.cpu ? (p[0] / p[1]) * 100 : (p[1] / p[0]) * 100)}%` : 'naapa nahi'), low = s.hz < 40 ? ' (screen 30 Hz par: Low Power Mode on hai?)' : '';
    L.push(`2:15 AM garmi report v1 | ${new Date().toISOString().slice(0, 16)} UTC${H.state ? ` | test ${H.state}` : H.on ? ' | test chal raha tha' : ''}`);
    L.push(`Device: ${D.gpu || 'GPU?'} | ${browser()} | ${D.phone ? 'phone' : 'laptop'} | screen ${env.screen?.width ?? '?'}x${env.screen?.height ?? '?'} @${env.devicePixelRatio ?? 1}, window ${S.w}x${S.h} | ${D.cores || '?'} cores, ${D.mem ? D.mem + ' GB' : 'memory ?'} | tier ${base.tier}, speed ${f1(D.rate)} | ${Math.round(s.hz)} Hz${low}`);
    L.push(`UA: ${nav.userAgent ?? ''}`); if (H.n) L.push(`Khela: ${mmss(H.ms / 1000)} (ghadi se ${mmss((Date.now() - H.wall) / 1000)}) | calm 30 fps: ${Math.round((H.calm / H.n) * 100)}%`);
    L.push(`Fps: average ${f1(s.avg)} of ${f1(s.target)} | 1% low ${f1(s.low1)}${keepPct ? ` | pehla minute ${f1(a[1])}, aakhri ${f1(z[1])} = ${Math.round(keepPct)}%` : ''}`);
    L.push(`Frame ms: p50 ${f1(s.p50)} | p95 ${f1(s.p95)} | p99 ${f1(s.p99)} | sabse lamba ${f1(s.longest)}`); L.push(`${f1(S.full)} ms ke andar: ${f1((H.n ? H.ok / H.n : s.onTime) * 100)}% frames`);
    L.push(`Kaam: CPU ${f1(s.cpu)} ms, GPU ${s.gpu ? `${f1(s.gpu)} ms at ${s.clock ? Math.round(s.clock * 100) + '% clock' : 'clock ?'} (${s.gpuFrom})` : '?'} | 5 min load ${f1(s.load)} of ${HEAT} ms`); if (H.gpu[1] || H.cpu[1]) L.push(`Taakat test ke baad: GPU ${sp(H.gpu)}, CPU ${sp(H.cpu)} (100% = garmi se dheema nahi hua)`);
    L.push(`Scene max: ${H.calls || s.calls} draw calls, ${((H.tris || s.triangles) / 1e5).toFixed(2)} lakh triangles | ${s.textures} textures ~${Math.round(s.texMB)} MB, ${s.geometries} geometries, ${s.programs} shaders${H.heap[1] ? ` | JS memory ${Math.round(H.heap[0])} > ${Math.round(H.heap[1])} MB` : ''}`);
    const [b0, b1] = H.bat; if (b0 && b1) L.push(`Battery: ${Math.round(b0.k * 100)}% > ${Math.round(b1.k * 100)}% (${b0.on || b1.on ? 'charger laga tha' : `${Math.round(((b0.k - b1.k) * 360000 * 1000) / Math.max(1, b1.t - b0.t))}% per hour`})`); L.push(`Chhoone par: ${H.feel || 'nahi bataya'}`);
    const c = changes.slice(Math.max(0, H.from - 1)); L.push(`Resolution: ${c.slice(0, 40).map((x) => `${mmss(Math.max(0, x.t - H.t0) / 1000)} ${x.ratio.toFixed(2)} (${x.w}x${x.h}, ${x.fps} fps${x.bloom ? '' : ', no bloom'}${x.shadow > 1 ? ', shadow/2' : ''}, ${x.why})`).join(' | ') || 'koi badlav nahi'}`);
    if (R.length) { L.push('Minute: fps / 1% low / GPU ms / clock / CPU ms / load / ratio'); R.forEach((r, i) => L.push(`${String(i + 1).padStart(2)}: ${f1(r[1])} / ${f1(r[2])} / ${f1(r[3])} / ${r[4] ? Math.round(r[4] * 100) + '%' : '-'} / ${f1(r[5])} / ${f1(r[6])} / ${r[7].toFixed(2)}`)); }
    const lf = longFrames().sort((x, y) => y.ms - x.ms).slice(0, 12); L.push(`Atke hue frames: ${S.longN}${lf.length ? ', sabse lambe: ' + lf.map((x) => `${Math.round(x.ms)} ms${x.after ? ` (${x.after} ke ${f1(Math.max(0, x.since))} s baad)` : ''}`).join(', ') : ''}`); return L.join('\n');
  }

  // ---- the little window -----------------------------------------------------------------------
  function makeUi() {
    const st = doc.createElement('style'), mk = (tag, cls, text, to) => { const e = doc.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; to?.appendChild(e); return e; }; doc.head.appendChild(st);
    st.textContent = `.gov{position:fixed;inset:0;z-index:99999;pointer-events:none;font:12px/1.5 ui-monospace,Menlo,Consolas,monospace;color:#ddd6c8;text-align:left}.gov *{box-sizing:border-box}
.gov-box{position:absolute;left:max(8px,env(safe-area-inset-left));top:max(8px,env(safe-area-inset-top));width:262px;padding:7px 10px;background:rgba(9,8,7,.84);border-radius:6px;contain:content}.gov-row{display:flex;justify-content:space-between;gap:10px;white-space:pre;height:18px}.gov-row span:first-child{color:#a59c8c}.gov .g0{color:#8fd694}.gov .g1{color:#f2c25e}.gov .g2{color:#ff8a78}
.gov button{pointer-events:auto;font:600 16px/1.25 system-ui,sans-serif;min-height:48px;padding:10px 18px;border:0;border-radius:8px;background:#38322a;color:#f3ecdf;cursor:pointer;touch-action:manipulation}.gov button.big{background:#e3b04b;color:#1a1408;font-size:18px;min-height:56px}.gov button:focus-visible{outline:3px solid #fff;outline-offset:2px}.gov-box button{width:100%;margin-top:7px;font-size:14px;min-height:44px;padding:8px}.gov button.on{background:#e3b04b;color:#1a1408}
.gov-pill{position:absolute;right:max(8px,env(safe-area-inset-right));top:max(8px,env(safe-area-inset-top));display:flex;align-items:center;gap:10px;padding:4px 4px 4px 14px;border-radius:26px;background:rgba(9,8,7,.8);font:600 14px/1.2 system-ui,sans-serif;font-variant-numeric:tabular-nums}.gov-pill button{font-size:14px;min-height:44px;border-radius:22px;padding:8px 16px}
.gov-dlg{position:absolute;inset:0;pointer-events:auto;display:flex;padding:max(10px,env(safe-area-inset-top)) max(10px,env(safe-area-inset-right)) max(10px,env(safe-area-inset-bottom)) max(10px,env(safe-area-inset-left));background:rgba(4,4,4,.9);overflow:auto;touch-action:pan-y}.gov-card{margin:auto;width:min(700px,100%);padding:clamp(14px,3.4vh,28px) clamp(16px,3vw,30px);border-radius:12px;background:#1b1814;font:16px/1.5 system-ui,sans-serif}.gov-card h2{margin:0 0 8px;font:600 clamp(20px,3.2vh,26px)/1.25 system-ui,sans-serif}.gov-card p{margin:0 0 10px}.gov-card ol{margin:0 0 16px;padding-left:22px}.gov-card li{margin:4px 0}
.gov-line{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}.gov-line .big{flex:1 1 220px}.gov-card textarea{display:block;width:100%;height:clamp(96px,28vh,240px);padding:10px;border:1px solid #4a4236;border-radius:8px;background:#0d0b09;color:#ddd6c8;font:12px/1.45 ui-monospace,Menlo,Consolas,monospace;resize:none;-webkit-user-select:text;user-select:text;white-space:pre;overflow:auto}`;
    const root = mk('div', 'gov', null, doc.body); let box = null, rows = null, pillEl = null, clockEl = null, dlg = null;
    for (const e of ['keydown', 'keyup', 'mousedown', 'mouseup', 'pointerdown', 'pointerup', 'touchstart', 'touchmove', 'touchend', 'wheel', 'click']) root.addEventListener(e, (x) => { if (x.code !== 'F9') x.stopPropagation(); }, { passive: true });   // the game must not hear clicks and keys meant for this window
    const button = (text, fn, to, cls) => { const b = mk('button', cls, text, to); b.type = 'button'; b.addEventListener('click', fn); return b; }, shut = () => { dlg?.remove(); dlg = null; flag(8, false); };
    const card = (title) => { dlg?.remove(); flag(8, true); safe(() => doc.exitPointerLock?.()); dlg = mk('div', 'gov-dlg', null, root); dlg.setAttribute('role', 'dialog'); dlg.setAttribute('aria-label', title); const c = mk('div', 'gov-card', null, dlg); mk('h2', '', title, c); return c; };
    const put = (i, text, c = -1) => { const r = rows[i]; if (r.text !== text) { r.text = text; r.node.data = text; } if (r.c !== c) { r.c = c; r.el.className = c < 0 ? '' : 'g' + c; } }, grade = (x, max) => (x > max ? 2 : x > max * 0.85 ? 1 : 0);
    function show(on) {
      if (on && !box) { box = mk('div', 'gov-box', null, root); rows = ['Fps', '1% low', 'Frame ms', 'CPU + GPU', 'Garmi, 5 min', 'Picture', 'Draw calls', 'Triangles', 'Textures', 'Atka'].map((n) => { const r = mk('div', 'gov-row', null, box); mk('span', '', n, r); const el = mk('span', '', null, r), node = doc.createTextNode(''); el.appendChild(node); return { el, node, text: '', c: -1 }; }); button('20 minute garmi test', intro, box); }
      if (box) box.style.display = on ? '' : 'none'; S.showing = on || !!pillEl; if (on) draw();
    }
    function draw() {
      if (clockEl) { const t = `Garmi test ${mmss(H.ms / 1000)} / ${mmss(H.len * 60)}`; if (clockEl.data !== t) clockEl.data = t; } if (!box || box.style.display === 'none') return;
      const s = stats(), b = BUDGET[D.phone ? 'phone' : 'desk'], k = s.calm ? 30 : s.target, r = s.fps / k; put(0, `${Math.round(s.fps)} / ${Math.round(k)}${s.calm ? ' calm' : ''}  ${Math.round(s.hz)} Hz`, r > 0.96 ? 0 : r > 0.88 ? 1 : 2); put(1, f1(s.low1), s.low1 > s.target * 0.9 ? 0 : s.low1 > s.target * 0.6 ? 1 : 2);
      put(2, `${f1(s.p50)}  ${f1(s.p95)}  ${f1(s.p99)}`); put(3, `${f1(s.cpu)} + ${s.gpu ? f1(s.gpu) : '?'}${s.clock ? ` @${Math.round(s.clock * 100)}%` : ''} ms`, grade(Math.max(s.cpu, s.gpu * (s.clock || 1)), b.ms)); put(4, `${f1(s.load)} / ${HEAT} ms`, grade(s.load, HEAT)); put(5, `${s.width}x${s.height}  ${s.step}/${s.steps}`, s.step ? 1 : 0);
      put(6, `${s.calls} / ${b.calls}`, grade(s.calls, b.calls)); put(7, `${(s.triangles / 1e5).toFixed(2)} / ${b.tris / 1e5} lakh`, grade(s.triangles, b.tris)); put(8, `${s.textures}, ${Math.round(s.texMB)} / ${b.tex} MB`, grade(s.texMB, b.tex));
      const i = (S.longN - 1) % LN; put(9, S.longN ? `${Math.round(long.ms[i])} ms ${long.name[i].slice(0, 16)}` : 'nahi', S.longN && at() - long.t[i] < 10000 ? (long.ms[i] > 100 ? 2 : 1) : 0);
    }
    function pill(on) { pillEl?.remove(); pillEl = clockEl = null; if (on) { pillEl = mk('div', 'gov-pill', null, root); clockEl = doc.createTextNode('Garmi test 00:00'); mk('span', '', null, pillEl).appendChild(clockEl); button('Rok do', () => endHeat('beech mein roka'), pillEl); } S.showing = on || (!!box && box.style.display !== 'none'); }
    function intro() {
      const p = D.phone, m = url.get('heat') > 0 ? +url.get('heat') : 20, c = card(`${m} minute ka garmi test`), old = safe(() => JSON.parse(env.localStorage.getItem(STORE)), null); mk('p', '', `Isse pata chalega ki ${m} minute khelne ke baad bhi game utna hi smooth rehta hai ya nahi.`, c); const ol = mk('ol', '', null, c);
      for (const t of [p ? 'Charger nikaal do. Power saving mode band rakho.' : 'Charger nikaal do. Low Power Mode band rakho. Brightness 60% ke aas paas.', 'Neeche ka bada button dabao, phir normal khelo: hallway, daudna, torch, ladai.', `${m} minute baad report khud khulegi. Use copy karke humein bhej do.`]) mk('li', '', t, ol);
      const l = mk('div', 'gov-line', null, c); button('Test shuru karo', () => { shut(); startHeat(m); }, l, 'big').focus({ preventScroll: true }); button('Abhi nahi', shut, l); if (old?.open && old.text) { mk('p', '', 'Pichhla test poora nahi hua tha (page band ho gaya). Uski aadhi report bhi kaam ki hai.', c); button('Pichhli report dekho', () => paper('Pichhla test, adhoora', old.text, false), mk('div', 'gov-line', null, c)); }
    }
    function result() { const R = H.rows, k = R.length > 1 ? R[R.length - 1][1] / R[0][1] : 1; paper(H.state === 'poora' ? 'Test poora hua' : 'Test yahin roka', null, true, R.length < 2 ? 'Test chhota tha, phir bhi report bhej sakte ho.' : k > 0.95 ? 'Aakhir tak speed utni hi rahi jitni shuru mein thi.' : k > 0.85 ? 'Speed thodi giri hai. Report se pata chalega kyun.' : 'Speed kaafi giri hai. Ye report zaroor bhejo.'); }
    function paper(title, text, feel, line) {
      const c = card(title); if (line) mk('p', '', line, c); const area = doc.createElement('textarea'); area.readOnly = true; area.value = text ?? report(); area.setAttribute('aria-label', 'Report');
      if (feel) { mk('p', '', D.phone ? 'Ab phone ko peeche se chhoo kar dekho. Kitna garam hai?' : 'Ab laptop ko neeche se chhoo kar dekho. Kitna garam hai?', c); const l = mk('div', 'gov-line', null, c), bs = ['Thanda', 'Halka garam', 'Garam', 'Bahut garam'].map((t) => button(t, () => { H.feel = t; bs.forEach((b) => b.classList.toggle('on', b.textContent === t)); area.value = report(); keep(false); }, l)); }
      const l = mk('div', 'gov-line', null, c), note = mk('p', '', 'Report copy karke chat mein paste kar do.', c); note.setAttribute('role', 'status');
      const go = button('Report copy karo', async () => { if (await copy(area)) { note.textContent = 'Copy ho gayi. Ab chat mein paste kar do.'; go.textContent = 'Copy ho gayi'; } else note.textContent = 'Khud copy nahi hui. Neeche ka text select hai: ise copy karke bhej do.'; }, l, 'big'); if (nav.share && D.phone) button('Share karo', () => { nav.share({ text: area.value }).catch(() => {}); }, l); button('Wapas game mein', shut, l); c.appendChild(area); go.focus({ preventScroll: true });
    }
    async function copy(area) { try { await nav.clipboard.writeText(area.value); return true; } catch { /* not allowed in an embedded page: the old way */ } area.focus({ preventScroll: true }); area.select(); area.setSelectionRange(0, area.value.length); return safe(() => doc.execCommand('copy'), false) === true; }
    return { show, draw, pill, intro, result, get on() { return !!box && box.style.display !== 'none'; }, root, remove() { root.remove(); st.remove(); } };
  }
  const panel = (on) => { if (!doc?.body) return; if (!ui) { if (on === false) return; ui = makeUi(); } ui.show(on ?? !ui.on); }, heat = () => { if (!doc?.body) return; ui ??= makeUi(); ui.intro(); };
  listen(env, 'keydown', (e) => { if (e.code === 'F9' && !e.repeat) { e.preventDefault(); panel(); } });
  function dispose() { offs.forEach((f) => f()); safe(() => probe?.close?.()); probe = null; ui?.remove(); ui = null; S.showing = false; }

  const api = { dt: F60 / 1000, detect, shouldRender, begin, end, frame, still, hold, menu, pause, once, mark, gpuTime, stats, longFrames, panel, heat, startHeat, stopHeat: () => endHeat('beech mein roka'), report, reset, dispose, changes, get device() { return D; }, get steps() { return steps; } };
  if (doc?.body && url.has('stats')) panel(true); if (doc?.body && url.has('heat')) heat();
  return api;
}
