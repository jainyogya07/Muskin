// core/input.js: laptop, phone and gamepad turned into one set of actions. The rest of the game never asks which device it is.
//
//   const input = createInput(ctx, { root, canvas })      root holds the canvas and the UI
//   every frame: input.update(dt) first, input.end() last
//
//   move {x,y}   -1..1, x right, y forward
//   look {x,y}   radians for this frame, x > 0 turns right, y > 0 looks up (so: yaw += look.x, pitch += look.y)
//   down(a) hit(a) up(a) held(a)     hit and up live for one frame; in the `up` frame held() is the length of the finished hold
//   tap          null, or {x, y, direct} in the frame `use` is hit. x, y are -1..1 with y up, ready for Raycaster.setFromCamera.
//                A finger on the world has direct = true. E, the prompt and the grab button give the middle (0, 0), direct = false.
//   crouch       C or Jhuko switches it: down('crouch') is the posture, hit('crouch') is every press. set('crouch', false) stands up.
//   dodgeDir, throwDir {x,y}         same axes as move
//   layout({fight, use, answer, breath, crouch, torch, grab})   only the given keys change. A fight starts with Vaar, Block, Saans, weapon.
//                also: item: 'Bottle'|null (held thing, swipe it to throw), weapon: id (else ctx.combat.state.weapon is read),
//                hold: true (the `use` needs a long press), charge: true (Garaj: with the `toggle` setting the charge stays on after the finger lifts)
//   lock() unlock()  the mouse. Call lock() inside a click. If the page may not lock it, `free` is true: the open mouse looks around, edges keep turning.
//   enable(on)   player control. Off: everything is let go, touch controls gone, menus work as in any web page. Only `pause` still comes through.
//   settings     sens (1 = normal, 0.1..6) invert left toggle keys{action: code} touch{} (written by edit())
//   for the UI   label('use') 'E' · keys() · bind(action, code) · capture() Promise<code> · await edit(true) · buttons() · beat() · landscape()
//   events       ctx.emit: 'inputmode' 'desk'|'touch', 'lock' {locked, free}, 'portrait' bool, 'tap' {x,y}
import './touch.css';

export const HOLD = 220;              // ms: shorter is a tap, this long or longer is a long press
export const SWIPE = 36;              // px: a finger that goes further than this has swiped
const SLOP = 12;                      // px a thumb may roll and still be a tap
const MOUSE = 0.0022;                 // radians per mouse count at sens 1
const TOUCH = 0.0052;                 // radians per CSS pixel at sens 1, before the acceleration
const SLEEP = 300;                    // ms without update(): the game stands still, so nothing counts as an action
const RING = 64, FULL = 50, RUN_ON = 62, RUN_OFF = 54, LEASH = 78;     // stick: px from the place where the thumb landed

export const ACTIONS = ['forward', 'back', 'left', 'right', 'run', 'breath', 'block', 'crouch', 'use', 'torch', 'goal', 'vaar', 'attack', 'heavy', 'push', 'dodge', 'throw',
  'slot1', 'slot2', 'slot3', 'slot4', 'next', 'prev', 'notes', 'answer', 'pause'];       // `vaar` is the bare button, before it becomes attack, heavy, push or dodge
const N = ACTIONS.length, IDX = Object.fromEntries(ACTIONS.map((a, i) => [a, i]));
const [FORWARD, BACK, LEFT, RIGHT, RUN, BREATH, BLOCK, CROUCH, USE, TORCH, GOAL, RAW, ATTACK, HEAVY, PUSH, DODGE, THROW] = ACTIONS.keys();
const { next: NEXT, answer: ANSWER, pause: PAUSE } = IDX;
const holdable = (a) => a <= BLOCK;   // a key that is still down when control comes back goes on with these

export const KEYS = {
  forward: ['KeyW', 'ArrowUp'], back: ['KeyS', 'ArrowDown'], left: ['KeyA', 'ArrowLeft'], right: ['KeyD', 'ArrowRight'],
  run: ['ShiftLeft', 'ShiftRight'], crouch: ['KeyC'], use: ['KeyE'], torch: ['KeyF'], goal: ['Tab'], breath: ['Space'],
  attack: ['Mouse0'], heavy: [], block: ['Mouse2'], push: ['KeyV'], dodge: ['KeyQ'], throw: ['KeyG'],
  slot1: ['Digit1', 'Numpad1'], slot2: ['Digit2', 'Numpad2'], slot3: ['Digit3', 'Numpad3'], slot4: ['Digit4', 'Numpad4'],
  next: ['WheelDown'], prev: ['WheelUp'], notes: ['KeyJ'], answer: ['KeyT'], pause: ['Escape'],
};
const ALIAS = { fwd: 'forward', up: 'forward', moveForward: 'forward', down: 'back', backward: 'back', moveBack: 'back', moveLeft: 'left', moveRight: 'right' };
const PAD = ['use', 'crouch', 'push', 'torch', 'breath', 'dodge', 'block', 'attack', 'goal', 'pause', 'run', 'notes', 'answer', 'throw', 'prev', 'next'].map((a) => IDX[a]);

const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), ease = (k) => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
const codeName = (c) => { c = String(c || ''); const m = /^mouse ?(left|middle|right|\d)$/i.exec(c); return m ? 'Mouse' + ({ left: 0, middle: 1, right: 2 }[m[1].toLowerCase()] ?? m[1]) : c; };

let keyMap = null; globalThis.navigator?.keyboard?.getLayoutMap?.().then((m) => { keyMap = m; }, () => {});
const WORDS = { Mouse0: 'Left click', Mouse1: 'Middle click', Mouse2: 'Right click', WheelUp: 'Scroll upar', WheelDown: 'Scroll neeche', Escape: 'Esc', ArrowUp: 'Up', ArrowDown: 'Down', ArrowLeft: 'Left', ArrowRight: 'Right', ControlLeft: 'Ctrl', ControlRight: 'Ctrl' };
/** What is printed on the key: 'KeyE' gives 'E', on a French keyboard 'KeyW' gives 'Z'. */
export function keyLabel(code) { return WORDS[code] || keyMap?.get(code)?.toUpperCase() || String(code || '').replace(/^(Key|Digit)/, '').replace(/^Numpad/, 'Num ').replace(/^(Shift|Alt|Meta)(Left|Right)$/, '$1'); }

/** One press of Vaar by a finger, a mouse button or a trigger. Only the time stamps of the events decide, never the frames, so 30 and 60 fps feel the same. */
export class Press {
  constructor(out) { this.out = out; this.phase = 0; this.t0 = this.t1 = this.x0 = this.y0 = 0; }          // phase 1 not decided, 2 long press, 3 spent
  begin(t, x = 0, y = 0) { this.phase = 1; this.t0 = t; this.x0 = x; this.y0 = y; }
  at(t) { if (this.phase === 1 && t - this.t0 >= HOLD - 0.01) { this.phase = 2; this.out('hold', this.t0 + HOLD, 0, 0); } }
  move(t, x, y) {
    this.at(t); if (this.phase !== 1) return;
    const dx = x - this.x0, dy = y - this.y0, d = Math.hypot(dx, dy);
    if (d > SWIPE) { this.phase = 3; this.t1 = t; this.out('swipe', t, dx / d, -dy / d); }
  }
  end(t) { this.at(t); const p = this.phase; this.phase = 0; if (p === 1) this.out('tap', t, 0, 0); else if (p === 2) this.out('let', t, 0, 0); }
  cancel(t) { const p = this.phase; this.phase = 0; if (p === 2) this.out('let', t, 0, 0); }
}

// ---- drawing: thin lines as a hand draws them ----------------------------------------------------------------------------------------------
/** A round line of a bit more than one turn. The radius wanders and the ends do not meet. sq < 1 pulls it towards a box. */
function scrawl(rx, ry, seed, from = -2.2, turns = 1.06, sq = 1) {
  const n = sq === 1 ? 24 : 44, p = [], r = (k) => { const s = Math.sin(seed * 12.9898 + k * 78.233) * 43758.5453; return s - Math.floor(s); }, f = (v) => v.toFixed(2);
  const a1 = r(1) * 6.28, a2 = r(2) * 6.28, a3 = r(3) * 6.28, grow = (r(4) > 0.5 ? 1 : -1) * (0.03 + 0.02 * r(5)), px = Math.min(rx, ry);
  for (let i = 0; i <= n; i++) {
    const q = i / n, a = from + q * turns * Math.PI * 2, w = px * (0.012 * (Math.sin(2 * a + a1) + 0.6 * Math.sin(3 * a + a2) + 0.4 * Math.sin(5 * a + a3)) + grow * (q - 0.5));
    const c = Math.cos(a), s = Math.sin(a); p.push([(rx + w) * Math.sign(c) * Math.abs(c) ** sq, (ry + w) * Math.sign(s) * Math.abs(s) ** sq]);
  }
  let d = `M${f(p[0][0])} ${f(p[0][1])}`;
  for (let i = 0; i < n; i++) { const o = p[Math.max(i - 1, 0)], a = p[i], b = p[i + 1], e = p[Math.min(i + 2, n)]; d += `C${f(a[0] + (b[0] - o[0]) / 6)} ${f(a[1] + (b[1] - o[1]) / 6)} ${f(b[0] - (e[0] - a[0]) / 6)} ${f(b[1] - (e[1] - a[1]) / 6)} ${f(b[0])} ${f(b[1])}`; }
  return d;
}
const ringSvg = (seed, more = '') => `<svg class="tc-r" viewBox="-50 -50 100 100"><path d="${scrawl(48, 48, seed)}"/><path class="thin" d="${scrawl(47, 48.6, seed + 7, 0.4 + (seed % 5), 0.4)}"/>${more}</svg>`;
const iconSvg = (d) => `<svg class="tc-i" viewBox="0 0 40 40"><path d="${d}"/></svg>`;
const ICON = {
  fist: 'M9.6 18.4c-.2-3.600 4.500-4 5-.7M14.600 16.600c0-4 5-4.200 5.300-.3M19.900 16.200c.2-3.800 5.100-3.700 5.200.4M25.100 17.200c.500-3 4.800-2.700 4.900.6.200 3.200.300 5.900-.3 8.600-.9 4.200-4.100 6.500-9.200 6.500-6 0-10-2.500-10.700-7.800-.3-2.300-.2-4.400-.2-6.700M9.900 24.800c3.600-1.900 7.700-2.300 11.500-1.400 2.300.6 2.200 3.500-.1 3.800-2.300.2-4.400 0-6.100 1.300',
  axe: 'M11.500 35 25.800 9.200M13.700 36.100 28 10.300M22.900 8.300c3.700-3.700 8.500-5.200 13-3.900 1.400 4.900.200 10-3.700 13.800-1.900-3.200-4.700-5.200-8.400-6.400z',
  kaanta: 'M20.500 2.500c-2.600.3-2.700 4.700 0 4.900 2.600-.2 2.600-4.600 0-4.900M20.500 7.400c-1.700.8-1.700 4.300 0 5M20.500 12.400c-2.600.3-2.700 4.700 0 4.900 2.600-.2 2.600-4.600 0-4.900M20.500 17.300c.700 3.200.9 6.200.4 9.200-.8 4.900-3.700 8.200-7.600 8.300-4.500.1-7.100-3.800-6-9.200l4 3.300',
  garaj: 'M8.700 7.800c7.500-.6 15-.6 22.700-.1.300 3.400.300 6.800 0 10.200-7.600.4-15.200.4-22.700 0-.300-3.400-.300-6.700 0-10.100zM18.300 18v18.200c1.200.4 2.400.4 3.600 0V18M13 7.600v10.300M27.100 7.500V18',
  saans: 'M20 2.500c1.500 1.700 2.400 3.600 2.500 5.900l.1 17.300h-5.200l.1-17.300c.1-2.300 1-4.200 2.500-5.900zM20 7v15.500M12.500 26c5-.7 10-.7 15 0M20 26.500v7.300M18.200 35.800c1.200-1.800 2.400-1.800 3.600 0-1.200 1.500-2.400 1.500-3.600 0z',
  bottle: 'M17.200 4.500h5.700M17.700 4.700v7.400c0 2.600-4.300 3.800-4.300 8.500v12.800c0 1.400.8 2 2.200 2h8.900c1.400 0 2.200-.6 2.200-2V20.600c0-4.700-4.300-5.900-4.300-8.500V4.700M13.500 23.500c4.400.6 8.800.6 13.100 0',
  kursi: 'M12.500 4.500 13.400 36M12.700 6.200c4.700-.8 9.300-.9 13.900-.3l.4 15.600M13 12.800c4.600-.6 9.200-.6 13.800-.1M13.100 21.900l13.900-.4M27 21.500l.6 14.400M13.200 29c4.700.3 9.400.2 14.100-.2',
  kitaab: 'M8 9.500c4.300-1.700 8.500-1.200 12 1.500 3.500-2.700 7.700-3.200 12-1.500v21.700c-4.300-1.600-8.500-1.100-12 1.600-3.500-2.700-7.700-3.200-12-1.600zM20 11v21.800',
  cheez: 'M10.700 15.500 20 10.700l9.300 4.800v11.600L20 32.500l-9.300-5.400zM10.700 15.500 20 20.700l9.300-5.200M20 20.700v11.800',
};
const WEAPON = { fist: ['Mukka', 'fist'], none: ['Mukka', 'fist'], haath: ['Mukka', 'fist'], mukka: ['Mukka', 'fist'], axe: ['Axe', 'axe'], kaanta: ['Kaanta', 'kaanta'], garaj: ['Garaj', 'garaj'], saans: ['Saans', 'saans'] };
const ITEM = [[/bot|bottle|sheesh/i, 'bottle'], [/kurs|chair/i, 'kursi'], [/kitab|kitaab|book/i, 'kitaab']];

export function createInput(ctx = {}, { root = document.body, canvas = root.querySelector('canvas') || root, now = () => performance.now() } = {}) {
  const opt = (k, d) => { const v = ctx.settings?.get?.(k); return v === undefined || v === null ? d : v; };
  const offs = [], listen = (el, ev, fn, o) => { if (!el?.addEventListener) return () => {}; el.addEventListener(ev, fn, o); const off = () => el.removeEventListener(ev, fn, o); offs.push(off); return off; };

  // ---- actions --------------------------------------------------------------------------------------------------------------------------------
  const bytes = () => new Uint8Array(N), nums = (n) => new Float64Array(n), QN = 64;
  const on = bytes(), hitF = bytes(), upF = bytes(), wait = bytes(), since = nums(N), dur = nums(N);      // what the game sees in this frame
  const src = bytes(), hard = bytes(), lat = bytes(), sent = bytes();                                    // what the hands do right now: presses, gestures, latches, sum
  const qa = new Uint8Array(QN), qk = new Uint8Array(QN), qd = new Uint8Array(QN), qt = nums(QN), qx = nums(QN), qy = nums(QN); let qn = 0;   // presses and releases since the last frame
  let last = now(), enabled = true, toggle = false, left = false, sens = 1, inv = 1, lookX = 0, lookY = 0, askT = 0, pauseT = -1e9, pauseWait = false, runT = 0;
  const L = { fight: false, use: null, hold: false, answer: false, grab: false, item: null, weapon: null, charge: false };
  const sets = { e: { breath: true, crouch: true, torch: true }, f: { breath: true, crouch: false, torch: false } };        // e: khoj (exploring), f: ladai (fight)
  const tap = { x: 0, y: 0, direct: false };
  const awake = () => now() - last < SLEEP;
  const stamp = (e) => { const n = now(), t = e.timeStamp; return t > n - 1000 && t <= n + 5 ? t : n; };

  /** Holds that one tap switches on and the next one off. The crouch always, the others with the `toggle` setting. */
  const latches = (a) => a === CROUCH || (toggle && (a === RUN || a === BREATH || a === BLOCK || a === GOAL || (a === HEAVY && L.charge)));
  const wanted = (a) => +((latches(a) ? lat[a] : src[a]) > 0 || hard[a] > 0);

  function quiet(a, k, t) { on[a] = k === 1 ? 1 : 0; if (k) since[a] = t; }
  function edge(a, k, t, x = 0, y = 0, d = 0) {            // k: 1 pressed, 0 let go, 2 pressed and off again (standing up)
    if (!awake() || qn === QN) { for (let i = 0; i < qn; i++) quiet(qa[i], qk[i], qt[i]); qn = 0; quiet(a, k, t); return; }     // the game sleeps: remember the state, fire nothing
    qa[qn] = a; qk[qn] = k; qt[qn] = t; qx[qn] = x; qy[qn] = y; qd[qn++] = d;
  }
  function sync(a, t) { const w = wanted(a); if (w !== sent[a]) { sent[a] = w; edge(a, w, t); } }
  function press(a, t, x, y, d) {
    src[a]++; if (latches(a)) lat[a] ^= 1;
    if (wanted(a)) { if (!sent[a] || a === USE) edge(a, 1, t, x, y, d); sent[a] = 1; }       // two thumbs that mash: every landing is a hit
    else if (sent[a]) { sent[a] = 0; edge(a, a === CROUCH ? 2 : 0, t); }
  }
  function release(a, t) { if (src[a]) src[a]--; if (!latches(a)) sync(a, t); }
  function pulse(a, t, x, y, d) { edge(a, 1, t, x, y, d); if (!sent[a]) edge(a, 0, t); }
  function hold(a, bit, v, t) { hard[a] = v ? hard[a] | bit : hard[a] & ~bit; sync(a, t); }
  function drop(a, t) { if (lat[a]) { lat[a] = 0; sync(a, t); } }
  function pause(t) { if (awake() && t - pauseT > 300) { pauseT = t; pauseWait = true; } }     // Esc and the lost mouse lock often come together: one pause
  function forget(t, keepPause) { qn = 0; if (!keepPause) pauseWait = false; for (let a = 0; a < N; a++) if (on[a] !== sent[a]) edge(a, sent[a], t); }
  function clear(t, keepPause) {                           // let go of everything. The crouch stays: it is a posture, not a held key
    hand.phase = 0; askT = 0; padSync = true; held.clear(); src.fill(0); hard.fill(0); sent.fill(0); goalT = 0;
    const c = lat[CROUCH]; lat.fill(0); lat[CROUCH] = sent[CROUCH] = c; lookX = lookY = 0; forget(t, keepPause);
  }
  function drain() {
    if (pauseWait) { pauseWait = false; hitF[PAUSE] = 1; }
    let keep = 0; if (qn) wait.fill(0);
    for (let i = 0; i < qn; i++) {
      const a = qa[i], k = qk[i];
      if (wait[a] || hitF[a]) {                            // one press per action and frame, the rest waits for the next frame: no tap is lost at 30 fps
        wait[a] = 1; if (keep !== i) { qa[keep] = a; qk[keep] = k; qt[keep] = qt[i]; qx[keep] = qx[i]; qy[keep] = qy[i]; qd[keep] = qd[i]; } keep++; continue;
      }
      if (k !== 1) { upF[a] = 1; dur[a] = Math.max(0, qt[i] - since[a]); }
      if (k) {
        hitF[a] = 1; since[a] = qt[i];
        if (a === USE) { tap.x = qx[i]; tap.y = qy[i]; tap.direct = qd[i] === 1; I.tap = tap; }
        else if (a === DODGE) { I.dodgeDir.x = qx[i]; I.dodgeDir.y = qy[i]; } else if (a === THROW) { I.throwDir.x = qx[i]; I.throwDir.y = qy[i]; }
      }
      on[a] = k === 1 ? 1 : 0;
    }
    qn = keep;
  }

  // Vaar: tap = attack (push while block is held), long press = heavy, swipe = dodge
  const vaar = (what, t, x, y) => {
    if (what === 'tap') pulse(sent[BLOCK] ? PUSH : ATTACK, t); else if (what === 'hold') press(HEAVY, t); else if (what === 'let') release(HEAVY, t); else { pulse(DODGE, t, x, y); shove(x, y); }
  };
  const hand = new Press(vaar);                            // mouse button or trigger
  function vaarDown(p, t, x, y) { press(RAW, t); p.begin(t, x, y); if (lat[HEAVY]) { drop(HEAVY, t); p.phase = 3; p.t1 = t; } }
  function vaarUp(p, t, cancel) { if (!p.phase) return; release(RAW, t); if (cancel) p.cancel(t); else p.end(t); }
  function dodge(t, force) {                               // Q and a direction. Q first and the direction a moment later is fine too
    let x = sent[RIGHT] - sent[LEFT] + padX, y = sent[FORWARD] - sent[BACK] + padY; const m = Math.hypot(x, y);
    if (m < 0.3) { if (!force) { askT = askT || t; return; } x = 0; y = -1; } else { x /= m; y /= m; }
    askT = 0; pulse(DODGE, t, x, y);
  }
  function act(a, v, t) {                                  // a key, a mouse button or a pad button
    if (a === ATTACK) { if (v) { dragged = 0; vaarDown(hand, t, 0, 0); } else vaarUp(hand, t); }
    else if (a === DODGE) { if (v) dodge(t); } else if (a === PAUSE) { if (v) pause(t); }
    else if (v) { press(a, t, 0, a === THROW ? 1 : 0); if (askT && a <= RIGHT) dodge(t); } else release(a, t);
  }

  // ---- keys -----------------------------------------------------------------------------------------------------------------------------------
  const bind = new Map(), held = new Map(), phys = new Set(); let table = {}, ctrl = false;
  function bindKeys(user) {
    const own = {}, taken = new Set(); table = {}; bind.clear();
    for (const k in user) { const a = ALIAS[k] || k, c = [].concat(user[k] ?? []).map(codeName).filter(Boolean); if (KEYS[a] && c.length) { own[a] = c; c.forEach((v) => taken.add(v)); } }
    for (const a in KEYS) {                                // a key chosen by the player is taken away from the job it had. The arrows stay as second keys, Esc stays for pause
      const spare = KEYS[a].filter((c) => !taken.has(c)); table[a] = own[a] ? [...own[a], ...spare.filter((c) => c.startsWith('Arrow') || c === 'Escape')] : spare;
      for (const c of table[a]) { if (!bind.has(c)) bind.set(c, []); bind.get(c).push(IDX[a]); }
    }
    ctrl = [...bind.keys()].some((c) => c.startsWith('Control'));
  }
  const MENU = 'input,textarea,select,button,a[href],[contenteditable],[role=button],[tabindex]';
  const ours = (el) => el === canvas || el === root || layer.contains(el);
  function inMenu(el) { if (!el?.closest || ours(el) || el === document.body) return false; const m = el.closest(MENU); return !!m && m !== root && m !== canvas && (m.checkVisibility ? m.checkVisibility({ opacityProperty: true, visibilityProperty: true }) : true); }
  function keysUp(t) { vaarUp(hand, t, true); for (const l of held.values()) for (const a of l) if (a !== ATTACK) act(a, 0, t); held.clear(); for (const a of [RUN, BREATH, BLOCK, GOAL, HEAVY]) drop(a, t); askT = 0; }
  function onKeyDown(e) {
    const c = e.code, l = bind.get(c); if (!c) return; phys.add(c);
    if (inMenu(e.target)) return;
    const t = stamp(e);
    if (!enabled) { if (l?.includes(PAUSE) && !e.repeat) pause(t); return; }
    if (e.metaKey || (e.ctrlKey && !ctrl && !e.getModifierState?.('AltGraph'))) { if (c.startsWith('Meta')) keysUp(t); return; }      // browser shortcuts stay with the browser. A Mac sends no key-up while Cmd is down
    if ((l || c === 'Quote' || c === 'Slash') && awake()) e.preventDefault();       // no focus walk, no page scroll, no quick find
    if (!l || held.has(c) || (e.repeat && !l.some(holdable))) return;
    setMode('desk'); held.set(c, l); for (const a of l) act(a, 1, t);
  }
  function onKeyUp(e) {
    const c = e.code, l = held.get(c), t = stamp(e); phys.delete(c);
    if (l) { held.delete(c); for (const a of l) act(a, 0, t); if (enabled && awake()) e.preventDefault(); }
    if (c.startsWith('Meta')) keysUp(t);
  }

  // ---- mouse ----------------------------------------------------------------------------------------------------------------------------------
  let wantLock = false, noLock = !canvas.requestPointerLock, raw = true, asking = 0, fails = 0, lockT = 0, escT = -1e9, leaving = false, fresh = false, retry = 0;
  let mouseT = 0, pace = 0, badX = 0, badY = 0, badT = 0, seen = false, cx = 0, cy = 0, ex = 0, ey = 0, armed = false, gone = 0, dragged = 0, lastTouch = -1e9;
  const say = () => { canvas.style.cursor = enabled && wantLock && (I.locked || I.free) ? 'none' : ''; ctx.emit?.('lock', { locked: I.locked, free: I.free }); };
  const wake = () => { window.focus(); const a = document.activeElement; if (a && a !== document.body && a !== canvas && root.contains(a)) a.blur?.(); };
  function lock() {
    wantLock = true; hand.phase = 0; src[RAW] = sent[RAW] = 0; forget(now());                            // the click on "Shuru" is not an attack
    if (I.mode === 'touch' || I.locked) return;
    wake(); if (noLock) openMouse(); else if (navigator.userActivation?.isActive !== false) ask();      // without a click the next click on the picture asks
  }
  function unlock() { wantLock = false; I.free = false; clearTimeout(retry); if (I.locked) { leaving = true; document.exitPointerLock(); } say(); }
  function openMouse() { if (!I.free) { I.free = true; seen = armed = false; gone = 0; } say(); }
  function ask() {
    if (noLock) return openMouse(); if (asking) return; asking = 1; let p = null;
    try { p = raw ? canvas.requestPointerLock({ unadjustedMovement: true }) : canvas.requestPointerLock(); } catch { return refused(); }
    if (p?.then) { asking = 2; p.then(() => {}, (e) => { asking = 0; if (raw && e?.name === 'NotSupportedError') { raw = false; ask(); } else refused(); }); }
    else setTimeout(() => { if (asking === 1) refused(); }, 1200);                                        // old Safari gives no promise, some web views give no answer at all
  }
  function refused() {
    asking = 0; if (I.locked || !wantLock) return; openMouse();
    // for about a second after Esc every browser says no. That is not the page: ask again
    if (now() - escT < 1800) { clearTimeout(retry); retry = setTimeout(() => { if (wantLock && !I.locked && enabled && navigator.userActivation?.isActive !== false) ask(); }, 1350); } else if (++fails > 1) noLock = true;
  }
  function onLock() {
    const v = document.pointerLockElement === canvas, t = now(); asking = 0; if (v === I.locked) return; I.locked = v;
    if (v) { lockT = t; fresh = true; I.free = false; if (!wantLock) { leaving = true; document.exitPointerLock(); } }
    else {
      keysUp(t); if (t - lockT > 2000) fails = 0;
      if (leaving) leaving = false;
      else if (wantLock && t - lockT < 350 && document.hasFocus()) { if (++fails > 1) noLock = true; openMouse(); }      // given and taken back at once: an embedded page
      else if (wantLock) { escT = t; pause(t); }                                                                       // Esc, or the player went to another window
    }
    say();
  }
  /** Some browsers now and then report a step of half a window. A hand speeds up over several events, a fault comes out of nowhere. */
  function turnMouse(dx, dy, t) {
    let k = MOUSE * sens; const a = Math.hypot(dx, dy) * k, calm = t - mouseT > 90 ? 0 : pace; mouseT = t;
    if (fresh) { fresh = false; if (t - lockT < 80 && a > 0.05) return; }                                 // the way to the middle of the window
    pace = calm + (Math.min(a, 1.4) - calm) * 0.35;
    if ((a > 0.45 && a > 8 * (calm + 0.012)) || (a > 0.25 && t - badT < 60 && dx * badX + dy * badY < 0)) { badX = dx; badY = dy; badT = t; return; }
    if (a > 1.4) { if (a > 3 * calm) return; k *= 1.4 / a; }
    lookX += dx * k; lookY -= dy * k * inv;
  }
  const BIT = [1, 4, 2];
  function onMouseDown(e) {
    if (E.on) { editDown('m', e.clientX - rx, e.clientY - ry, e.target); return; }
    if (now() - lastTouch < 900 || !ours(e.target)) return;                                               // phones send a fake mouse after every touch
    const c = 'Mouse' + e.button, l = bind.get(c), t = stamp(e); phys.add(c); if (!enabled) return;
    setMode('desk'); e.preventDefault(); wake();
    if (wantLock && !I.locked) { ask(); if (!I.free) return; }                                            // this click takes the mouse, it does not hit
    if (!l || held.has(c)) return; held.set(c, l); for (const a of l) act(a, 1, t);
  }
  function mouseUp(b, t) { const c = 'Mouse' + b, l = held.get(c); phys.delete(c); if (l) { held.delete(c); for (const a of l) act(a, 0, t); } return !!l; }
  function onMouseUp(e) { if (E.on) return editUp('m'); if (mouseUp(e.button, stamp(e)) && enabled) e.preventDefault(); }
  function onMouseMove(e) {
    if (E.on) return editMove('m', e.clientX - rx, e.clientY - ry);
    if (now() - lastTouch < 900) return; const t = stamp(e);
    for (let b = 0; b < 3; b++) if (!(e.buttons & BIT[b]) && held.has('Mouse' + b)) mouseUp(b, t);        // let go outside the window
    if (I.mode === 'touch') { if (Math.abs(e.movementX) + Math.abs(e.movementY) < 3) return; setMode('desk'); }
    if (!enabled || !awake()) { seen = false; return; }
    if (I.locked) return turnMouse(e.movementX, e.movementY, t);
    if (!I.free || (!e.buttons && !ours(e.target))) { seen = false; return; }
    // the open mouse: moving or dragging it looks around, and near an edge the view keeps turning
    if (seen) { const dx = e.clientX - cx, dy = e.clientY - cy; if (hand.phase === 1 && !L.fight && (dragged += Math.hypot(dx, dy)) > SLOP) hand.phase = 3; turnMouse(dx, dy, t); }
    cx = e.clientX; cy = e.clientY; seen = true; gone = 0; aim(e); if (Math.abs(ex) < 0.7 && Math.abs(ey) < 0.7) armed = true;
  }
  function aim(e) { box(); ex = clamp((e.clientX - rx) / W * 2 - 1, -1, 1); ey = clamp(1 - (e.clientY - ry) / H * 2, -1, 1); }
  const edgeOf = (v, from) => { const k = clamp((Math.abs(v) - from) / (1 - from), 0, 1); return Math.sign(v) * k * k; };
  function onLeave(e) { if (!I.free || e.buttons) return; aim(e); gone = now(); seen = false; }
  function onEnter() { if (gone) { gone = 0; armed = false; } seen = false; }

  // the wheel changes weapons: one step per notch, one step per push on a trackpad however long its tail is
  let wT = -1e9, wStep = -1e9, wDir = 0, wSum = 0, wAvg = 0, wN = 0, wDone = true;
  function onWheel(e) {
    if (!enabled || !ours(e.target) || !awake()) return; e.preventDefault();
    if (e.ctrlKey || Math.abs(e.deltaY) <= Math.abs(e.deltaX)) return;
    const t = stamp(e), dir = e.deltaY > 0 ? 1 : -1, s = Math.abs(e.deltaY) * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 400 : 1);
    if (t - wT > 130 || dir !== wDir) { wSum = wAvg = wN = 0; wDone = false; }
    const notch = e.deltaMode === 1 || (s >= 40 && e.wheelDeltaY % 120 === 0), hard2 = s > 8 + 2.5 * wAvg; wT = t; wDir = dir; wSum += s; wN++; wAvg += (s - wAvg) * 0.3;
    if (wDone ? t - wStep > (notch ? 110 : 300) && (notch || hard2) : notch || wSum >= 24) wheelStep(t);
  }
  function wheelStep(t) { wDone = true; wStep = t; const l = bind.get(wDir > 0 ? 'WheelDown' : 'WheelUp'); if (l) for (const a of l) { act(a, 1, t); act(a, 0, t); } }

  // ---- gamepad --------------------------------------------------------------------------------------------------------------------------------
  let pads = 0, thePad = null, padX = 0, padY = 0, padLX = 0, padLY = 0, boost = 0, padSync = false; const padWas = new Uint8Array(16);
  function pollPad(t, dt, live) {
    let l, p = null; padX = padY = padLX = padLY = 0; try { l = navigator.getGamepads(); } catch { pads = 0; return; }
    for (let i = 0; i < l.length; i++) if (l[i]?.connected && (!p || l[i].mapping === 'standard')) p = l[i];
    thePad = p; if (!p) return;
    for (let i = 0; i < 16; i++) {
      const b = p.buttons[i]; if (!b) continue; const v = i === 6 || i === 7 ? +(b.value > (padWas[i] ? 0.2 : 0.35)) : +b.pressed;
      if (v === padWas[i]) continue; padWas[i] = v; if (padSync || (!live && PAD[i] !== PAUSE)) continue;
      I.pad = true; setMode('desk'); if (PAD[i] !== RUN) act(PAD[i], v, t); else if (v) hold(RUN, 2, !(hard[RUN] & 2), t);      // press the stick once: run until you stop
    }
    padSync = false; if (!live) return;
    let x = p.axes[0] || 0, y = p.axes[1] || 0, m = Math.hypot(x, y);
    if (m > 0.18) { const k = Math.min(1, (m - 0.18) / 0.74) / m; padX = x * k; padY = -y * k; I.pad = true; setMode('desk'); } else if (hard[RUN] & 2) hold(RUN, 2, false, t);
    x = p.axes[2] || 0; y = p.axes[3] || 0; m = Math.hypot(x, y); if (m <= 0.12) { boost = 0; return; }
    const q = Math.min(1, (m - 0.12) / 0.82); boost = q > 0.97 ? Math.min(1, boost + dt / 0.4) : 0;       // fine near the middle, faster after a moment at the rim
    const k = Math.pow(q, 1.8) * (2.5 + 1.7 * boost) * sens * dt / m; padLX = x * k; padLY = -y * k * 0.7 * inv; I.pad = true;
  }

  // ---- the glass: buttons ---------------------------------------------------------------------------------------------------------------------
  const make = (cls, html = '') => { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; return d; };
  const layer = make('tc'), safe = make('tc-safe'), rest = make('tc-stick tc-rest', ringSvg(31)), st = make('tc-stick', ringSvg(32)), kn = make('tc-knob', ringSvg(33)), dot = make('tc-dot', ringSvg(34));
  const bar = make('tc-edit', '<p>Button pakad ke khisko.<br>Do ungli se chhota ya bada karo.</p><div><b data-do="e">Khoj</b><b data-do="f">Ladai</b></div><div><b data-do="small">Chhota</b><b data-do="big">Bada</b></div><div><b data-do="reset">Wapas</b><b data-do="done">Theek hai</b></div>');
  const turnEl = make('tc-turn', `<svg viewBox="-60 -60 120 120"><path d="${scrawl(23, 44, 5, -2.2, 1.04, 0.32)}"/><path class="thin" d="M-6 -36.500c4 .500 8 .500 12 0M-5 37c3.500.400 7 .400 10.500 0"/></svg><p>Phone ghuma lo</p><small>Ye raat tirchhi nahi, leti hui dikhti hai.</small>`);
  layer.setAttribute('aria-hidden', 'true');
  // at: [px from the outer edge, px from the lower edge (negative: from the top)] on a screen 390 px high
  const B = [
    { key: 'torch', set: 'e', kind: 'tap', a: TORCH, r: 34, at: [64, -64], word: 'Torch' }, { key: 'item', set: 'e', kind: 'item', r: 32, at: [148, -64] },
    { key: 'breath', set: 'e', kind: 'hold', a: BREATH, r: 34, at: [148, 64], word: 'Saans' }, { key: 'crouch', set: 'e', kind: 'hold', a: CROUCH, r: 34, at: [64, 64], word: 'Jhuko' },
    { key: 'vaar', set: 'f', kind: 'vaar', r: 56, at: [108, 110], word: 'Vaar' }, { key: 'block', set: 'f', kind: 'hold', a: BLOCK, r: 34, at: [204, 74], word: 'Block' },
    { key: 'breath', set: 'f', kind: 'hold', a: BREATH, r: 34, at: [192, 166], word: 'Saans' }, { key: 'crouch', set: 'f', kind: 'hold', a: CROUCH, r: 34, at: [66, 212], word: 'Jhuko' },
    { key: 'weapon', set: 'f', kind: 'tap', a: NEXT, r: 34, at: [64, -64] }, { key: 'item', set: 'f', kind: 'item', r: 32, at: [148, -64] }, { key: 'torch', set: 'f', kind: 'tap', a: TORCH, r: 34, at: [232, -64], word: 'Torch' },
    { key: 'grab', kind: 'grab', a: USE, r: 62, at: [114, 116], word: 'Chhudao' }, { key: 'pause', kind: 'tap', a: PAUSE, r: 22 },
    { key: 'use', kind: 'pill', a: USE, mid: 0.655, font: 16.5 }, { key: 'answer', kind: 'pill', a: ANSWER, mid: 0.605, font: 25, word: 'Jawab do' },
  ];
  B.forEach((b, i) => {
    b.vis = false; b.lit = 0; b.x = b.y = b.w = b.h = b.px = 0; b.look = null;
    b.el = make('tc-b tc-' + b.key + (b.kind === 'pill' ? ' tc-pill' : ''), b.kind === 'pill' ? '<svg class="tc-r"><path/><path class="thin"/></svg><span></span>'
      : b.key === 'pause' ? iconSvg('M15.400 12.500c.500 5 .400 9.900.100 15M24.500 12.300c-.400 5.200-.300 10.200.200 15.300') : ringSvg(i + 1, b.key === 'item' ? '<path class="thin" d="M-9 -61c3-3 6-6.200 9-9.800 2.800 3.700 5.700 7 8.800 10"/>' : '') + `<span>${b.word || ''}</span>`);
    b.svg = b.el.querySelector('svg'); b.span = b.el.querySelector('span'); layer.append(b.el);
  });
  const btn = (key, set) => B.find((b) => b.key === key && b.set === set), GRABB = btn('grab'), USEB = btn('use'), WEAP = btn('weapon', 'f'), ITEMS = [btn('item', 'e'), btn('item', 'f')];
  layer.prepend(safe, rest, st, kn, dot); layer.append(bar);

  let rx = 0, ry = 0, W = 844, H = 390, u = 1, pos = { e: {}, f: {} }, learned = false, stickSum = 0, shownWeapon; const ins = { t: 0, r: 0, b: 0, l: 0 };
  const box = () => { const r = root === document.body ? null : root.getBoundingClientRect(); rx = r ? r.left : 0; ry = r ? r.top : 0; W = (r ? r.width : innerWidth) || innerWidth; H = (r ? r.height : innerHeight) || innerHeight; };
  function measure() {
    box(); const s = getComputedStyle(safe), px = (k) => parseFloat(s[k]) || 0;
    ins.t = Math.max(0, px('paddingTop') - ry); ins.l = Math.max(0, px('paddingLeft') - rx); ins.r = Math.max(0, px('paddingRight') - (innerWidth - rx - W)); ins.b = Math.max(0, px('paddingBottom') - (innerHeight - ry - H));
    const o = screen.orientation?.type, tall = I.mode === 'touch' && H > W && (o ? o.startsWith('portrait') : matchMedia('(orientation: portrait)').matches);
    if (tall !== I.portrait) { I.portrait = tall; if (tall) letAll(now()); else for (const f of fingers) if (f.role === REST && enabled) adopt(f); turnEl.classList.toggle('on', tall); ctx.emit?.('portrait', tall); }
    place(); show();
  }
  const later = () => { measure(); setTimeout(measure, 150); setTimeout(measure, 500); };                  // phones report the safe area a little late
  function place() {
    u = clamp(H / 390, 0.85, 1.35);
    const out = Math.max(0, (left ? ins.l : ins.r) + 6 - 28 * u), inn = Math.max(0, (left ? ins.r : ins.l) - 8), top = Math.max(0, ins.t + 6 - 28 * u), low = Math.max(0, ins.b + 6 - 28 * u);
    for (const b of B) {
      const o = b.set && pos[b.set][b.key], s = b.el.style; let x, y, r = Math.max(22, (b.r || 0) * u * (o ? o.s : 1));
      if (b.kind === 'pill') { if (b.word) fit(b); x = W / 2; y = H * (b === USEB && L.answer ? 0.78 : b.mid); s.width = b.w + 'px'; s.height = b.h + 'px'; }
      else {
        if (b.key === 'pause') { x = inn + 32; y = Math.max(32, ins.t + 26); }
        else { b.bx = W - out - b.at[0] * u; b.by = b.at[1] < 0 ? top - b.at[1] * u : H - low - b.at[1] * u; x = clamp(b.bx + (o ? o.x * u : 0), r + 4, W - r - 4); y = clamp(b.by + (o ? o.y * u : 0), r + 4, H - r - 4); }
        if (left) x = W - x; b.w = b.h = 2 * r; s.width = s.height = 2 * r + 'px'; s.fontSize = r * (b.kind === 'vaar' ? 0.41 : b.kind === 'grab' ? 0.345 : 0.455) + 'px';
      }
      b.x = x; b.y = y; b.px = r; s.transform = `translate(${(x - b.w / 2).toFixed(1)}px,${(y - b.h / 2).toFixed(1)}px)`;
    }
    const x = inn + 122; rest.style.transform = `translate(${left ? W - x : x}px,${H - low - 104}px)`; bar.classList.toggle('flip', left);
  }
  function fit(b) {                                        // the frame of a word is drawn to its length
    b.el.style.fontSize = b.font * u + 'px'; b.span.style.maxWidth = (L.fight ? 0.33 : 0.46) * W - 34 * u + 'px'; const t = b === USEB ? 'Tap: ' + b.word : b.word; if (b.span.textContent !== t) b.span.textContent = t;
    b.el.style.width = 'max-content';
    b.w = Math.ceil(b.span.offsetWidth + 36 * u); b.h = Math.max(44, Math.ceil(b.span.offsetHeight + 20 * u)); b.svg.setAttribute('viewBox', `${-b.w / 2} ${-b.h / 2} ${b.w} ${b.h}`);
    const [p, q] = b.svg.children; p.setAttribute('d', scrawl(b.w / 2 - 2, b.h / 2 - 2, b.w, -2.75, 1.03, 0.3)); q.setAttribute('d', scrawl(b.w / 2 - 1, b.h / 2 - 3, b.w + 3, 0.35, 0.36, 0.3));
  }
  function dress(b, word, icon) { b.word = word; b.el.querySelector('.tc-i')?.remove(); b.span.textContent = word; if (icon) b.span.insertAdjacentHTML('beforebegin', iconSvg(ICON[icon])); }
  let walks = true; // while a film scene holds him there is nothing to press
  function visible(b) {
    if (E.on) return b.set === E.set; if (b.key === 'pause') return true; if (b === GRABB) return L.grab; if (L.grab) return false;
    if (b.key === 'use') return !!L.use; if (b.key === 'answer') return L.answer; if ((b.set === 'f') !== L.fight) return false;
    if (b.key === 'item') return !!L.item; if (b === WEAP) { const s = ctx.combat?.state, n = s?.weapons?.length ?? s?.weapons?.size; return L.weapon ? true : n === undefined ? !!s?.weapon : n > 1; }
    return b.kind === 'vaar' || b.key === 'block' || (sets[b.set][b.key] && (walks || b.key === 'breath'));
  }
  function show() {
    const live = E.on || (enabled && I.mode === 'touch' && !I.portrait); layer.classList.toggle('live', live); document.documentElement.classList.toggle('tc-play', enabled && I.mode === 'touch');
    for (const b of B) { const v = live && visible(b); if (v !== b.vis) { b.vis = v; b.el.classList.toggle('on', v); if (!v) b.el.classList.remove('dn'); } }
    for (const f of fingers) if (f.b && !f.b.vis) { letGo(f, now(), true); adopt(f, true); }              // its button is gone: the thumb goes on looking around
    rest.classList.toggle('on', live && walks && !E.on && !stick && !learned && !L.grab);
    if (I.mode === 'touch' && !sets[L.fight ? 'f' : 'e'].crouch) drop(CROUCH, now());                    // no Jhuko button, so nobody could stand up
  }
  function layout(o) {
    if (!o) return L; const was = L.fight, grab = L.grab, before = L.use + '|' + L.answer + '|' + L.item;
    if ('fight' in o) L.fight = !!o.fight; if (L.fight && !was) Object.assign(sets.f, { breath: true, crouch: false, torch: false });
    const s = sets[L.fight ? 'f' : 'e']; for (const k of ['breath', 'crouch', 'torch']) if (k in o) s[k] = !!o[k];
    if ('use' in o) { L.use = o.use || null; L.hold = false; } for (const k of ['item', 'weapon']) if (k in o) L[k] = o[k] || null; for (const k of ['answer', 'grab', 'hold', 'charge']) if (k in o) L[k] = !!o[k];
    if (lat[HEAVY] && !L.charge) { lat[HEAVY] = 0; sent[HEAVY] = 0; edge(HEAVY, 0, now()); }
    if (L.use + '|' + L.answer + '|' + L.item !== before || L.fight !== was) {
      if (L.use) USEB.word = L.use === true ? 'dekho' : String(L.use);
      if (L.item) for (const b of ITEMS) if (b.look !== L.item) { b.look = L.item; dress(b, String(L.item === true ? 'Cheez' : L.item), (ITEM.find(([r]) => r.test(L.item)) || [0, 'cheez'])[1]); }
      if (I.mode === 'touch') place();
    }
    if (grab && !L.grab) for (const f of fingers) if (f.role === GRAB) { letGo(f, now(), true); adopt(f); }
    if (I.mode === 'touch') show(); return L;
  }

  // ---- the glass: fingers ---------------------------------------------------------------------------------------------------------------------
  const STICK = 1, WORLD = 2, KEEP = 3, TAP = 4, VAAR = 5, GRAB = 6, GONE = 7, REST = 8;                   // what a finger is doing
  const fingers = Array.from({ length: 10 }, () => ({ id: -1, role: 0, b: null, x: 0, y: 0, x0: 0, y0: 0, ax: 0, ay: 0, t: 0, t0: 0, far: 0, v: 0, live: false, turns: false, held: false, spent: false, pair: null, p: new Press(vaar) }));
  let stick = null, sx = 0, sy = 0, stickX = 0, stickY = 0, turner = null, pairF = null, pairT = 0, goalT = 0, nx = 0, ny = 0;
  const find = (id) => { for (let i = 0; i < fingers.length; i++) if (fingers[i].role && fingers[i].id === id) return fingers[i]; return null; };
  const mark = (b, v) => { if (b) b.el.classList.toggle('dn', v); };
  const ndc = (x, y) => { const r = canvas.getBoundingClientRect(); nx = clamp((x + rx - r.left) / r.width * 2 - 1, -1, 1); ny = clamp(1 - (y + ry - r.top) / r.height * 2, -1, 1); };
  function pick(x, y) {                                    // the nearest button, with 10 px of grace around each
    let best = null, m = 1; for (const b of B) if (b.vis) { const g = b.key === 'pause' ? 4 : 10, d = b.kind === 'pill' ? Math.max(Math.abs(x - b.x) / (b.w / 2 + g), Math.abs(y - b.y) / (b.h / 2 + g)) : Math.hypot(x - b.x, y - b.y) / (b.px + g); if (d < m) { m = d; best = b; } } return best;
  }
  /** A finger that is already on the glass gets a job: walk on the stick half, look on the other. It can not become a tap any more. */
  function adopt(f, look) { f.far = 99; f.spent = true; f.live = f.held = false; f.ax = f.x; f.ay = f.y; f.b = null; const side = f.x < W / 2 !== left; if (side && !stick && !look) { f.role = STICK; stick = f; sx = f.x; sy = f.y; } else { f.role = WORLD; f.turns = look || !side; } }
  function land(id, x, y, t) {
    let f = find(id); if (f) letGo(f, t, true); else f = fingers.find((s) => !s.role); if (!f) return;
    Object.assign(f, { id, role: REST, b: null, x, y, x0: x, y0: y, ax: x, ay: y, t, t0: t, far: 0, v: 0, live: false, turns: false, held: false, spent: false, pair: null });
    if (!enabled || I.portrait || !awake()) return;
    const b = f.b = pick(x, y);
    if (L.grab && b?.key !== 'pause') { f.b = GRABB; f.role = GRAB; mark(GRABB, true); press(USE, t); return; }       // on the beat: the landing counts, not the lift
    if (b) { mark(b, true); if (b.kind === 'vaar') { f.role = VAAR; vaarDown(f.p, t, x, y); } else if (b.kind === 'hold') { f.role = KEEP; press(b.a, t); } else f.role = TAP; return; }
    const side = x < W / 2 !== left; if (side && !stick) { f.role = STICK; stick = f; sx = x; sy = y; } else { f.role = WORLD; f.turns = !side; }
    // two fingers of one hand that land together may be the swipe for the goal: nobody walks or looks until that is clear
    if (!pairF) for (const s of fingers) if (s !== f && (s.role === STICK || s.role === WORLD) && !s.spent && t - s.t0 < 150 && s.far < 20 && Math.hypot(s.x - x, s.y - y) < Math.max(240, W * 0.3)) { s.pair = f; f.pair = s; s.spent = f.spent = true; pairF = f; pairT = t; break; }
  }
  function split() { for (const s of [pairF, pairF.pair]) { s.pair = null; s.live = false; s.ax = s.x; s.ay = s.y; if (s === stick) { sx = s.x; sy = s.y; } } pairF = null; }
  function pairMove(f, t) {
    const g = f.pair, a = f.y0 - f.y, b = g.y0 - g.y; if (t - pairT > 450 || a < -24 || Math.abs(f.x - f.x0) > Math.max(24, a)) return split();
    if (a > SWIPE && b > SWIPE) { f.pair = g.pair = pairF = null; f.role = g.role = GONE; if (stick === f || stick === g) stick = null; goalT = t + 2000; hold(GOAL, 1, true, t); }      // the palm stays up for 2 s, or as long as the fingers do
  }
  function turn(f, x, y, t, dead) {
    if (!f.live) { if (Math.hypot(x - f.ax, y - f.ay) >= dead) { f.live = true; f.v = 0; if (!turner || turner.role !== WORLD) turner = f; } return; }      // the first step only wakes the finger up, so the view never jumps
    if (!turner) turner = f; const dx = x - f.x, dy = y - f.y, d = Math.hypot(dx, dy); if (turner !== f || d > W * 0.4) return;
    const ms = clamp(t - f.t, 4, 60); f.v += (d / ms * 1000 - f.v) * (1 - Math.exp(-ms / 35)); const k = TOUCH * sens * (0.85 + 1.05 * ease((f.v - 200) / 1400));      // slow = exact, fast = further
    lookX += dx * k; lookY -= dy * k * 0.8 * inv;
  }
  function slide(f, x, y, t) {
    f.far = Math.max(f.far, Math.hypot(x - f.x0, y - f.y0));
    if (f.pair) { f.x = x; f.y = y; f.t = t; return pairMove(f, t); }
    if (f.role === WORLD) { if (f.turns) turn(f, x, y, t, 5); }
    else if (f.role === KEEP) turn(f, x, y, t, 10);
    else if (f.role === VAAR) { f.p.move(t, x, y); if (f.p.phase === 2 || (f.p.phase === 3 && t - f.p.t1 > 250)) turn(f, x, y, t, 5); }      // charging, or long after a dodge: the same thumb aims
    else if (f.role === TAP && f.b.kind === 'item') { if (f.far > SWIPE) { const d = Math.hypot(x - f.x0, y - f.y0) || 1; pulse(THROW, t, (x - f.x0) / d, (f.y0 - y) / d); mark(f.b, false); f.b = null; f.role = GONE; } }
    else if (f.role === TAP && f.far > 18) { letGo(f, t, true); adopt(f, true); }                         // not a tap: a look that began on a button
    f.x = x; f.y = y; f.t = t;
  }
  function letGo(f, t, cancel) {                           // ends what the finger was doing
    const r = f.role, b = f.b; if (f.pair) split(); if (turner === f) turner = null; mark(b, false); f.role = GONE; f.b = null;
    if (f === stick) { stick = null; if (hard[RUN] & 1) hold(RUN, 1, false, t); }
    if (r === GRAB || f.held) { f.held = false; release(USE, t); } else if (r === KEEP) release(b.a, t); else if (r === VAAR) vaarUp(f.p, t, cancel);
    else if (cancel) return; else if (r === TAP) { if (b.kind === 'item') b.svg.animate?.([{ transform: 'none' }, { transform: 'translateY(-9px)' }, { transform: 'none' }], 320); else if (b.a === PAUSE) pause(t); else pulse(b.a, t); }
    else if ((r === STICK || r === WORLD) && !f.spent && t - f.t0 < HOLD - 0.01 && f.far <= SLOP) {
      if (sent[BLOCK]) pulse(PUSH, t); else { ndc(f.x0, f.y0); pulse(USE, t, nx, ny, 1); dot.style.left = f.x0 + 'px'; dot.style.top = f.y0 + 'px'; dot.animate?.([{ opacity: 0.9, transform: 'scale(.55)' }, { opacity: 0, transform: 'scale(1.1)' }], 380); }
    }
  }
  function letAll(t) { for (const f of fingers) if (f.role && f.role !== REST) { letGo(f, t, true); f.role = REST; } }
  function touchTick(t, dt) {
    for (let i = 0; i < fingers.length; i++) {
      const f = fingers[i]; if (!f.role) continue; if (f.role === VAAR) f.p.at(t);
      else if (!f.held && !f.spent && f.far <= SLOP && t - f.t0 >= HOLD && ((f.role === TAP && f.b.a === USE) || (f.role === WORLD && L.use && L.hold))) { f.held = true; if (f.b) press(USE, t); else { ndc(f.x0, f.y0); press(USE, t, nx, ny, 1); } }
    }
    if (pairF && t - pairT > 450) split();
    if (goalT && t >= goalT && !fingers.some((f) => f.role === GONE)) { goalT = 0; hold(GOAL, 1, false, t); }
    stickX = stickY = 0; let run = false;
    if (stick && !stick.pair) {
      let dx = stick.x - sx, dy = stick.y - sy, d = Math.hypot(dx, dy);
      if (d > LEASH) { const k = LEASH / d; sx = stick.x - dx * k; sy = stick.y - dy * k; dx *= k; dy *= k; d = LEASH; }      // the ring comes along, so turning back is quick
      if (d > 6) { const m = Math.min(1, (d - 6) / (FULL - 6)) / d; stickX = dx * m; stickY = -dy * m; run = !lat[CROUCH] && -dy / d > 0.35 && d >= (hard[RUN] & 1 ? RUN_OFF : RUN_ON); }
      if (!learned && (stickSum += dt) > 8) learned = true;
    }
    if (run !== !!(hard[RUN] & 1)) hold(RUN, 1, run, t);
  }
  let pSX = NaN, pSY = 0, pKX = 0, pKY = 0, pOn = false, pRun = false;
  function paint() {
    if (I.mode !== 'touch') return; const s = !!stick && !stick.pair, r = !!(hard[RUN] & 1);
    if (s) {
      const dx = stick.x - sx, dy = stick.y - sy, d = Math.hypot(dx, dy), k = d > RING ? RING / d : 1, x = sx + dx * k, y = sy + dy * k;
      if (sx !== pSX || sy !== pSY) { pSX = sx; pSY = sy; st.style.transform = `translate(${sx}px,${sy}px)`; } if (x !== pKX || y !== pKY) { pKX = x; pKY = y; kn.style.transform = `translate(${x}px,${y}px)`; }
    }
    if (s !== pOn) { pOn = s; st.classList.toggle('on', s); kn.classList.toggle('on', s); rest.classList.toggle('on', !s && !learned && !L.grab && enabled && !I.portrait); } if (r !== pRun) { pRun = r; st.classList.toggle('run', r); }
    for (let i = 0; i < B.length; i++) { const b = B[i]; if (!b.vis) continue; const v = b.kind === 'vaar' ? on[HEAVY] : b.kind === 'hold' ? on[b.a] : 0; if (v !== b.lit) { b.lit = v; b.el.classList.toggle('lit', !!v); } }
    if (L.fight) { const w = L.weapon || ctx.combat?.state?.weapon; if (w !== shownWeapon) { shownWeapon = w; const [word, icon] = WEAPON[String(w).toLowerCase()] || [String(w || ''), null]; dress(WEAP, word, icon); } if (visible(WEAP) !== WEAP.vis) show(); }
  }
  function onTouchStart(e) {
    lastTouch = now(); if (!ours(e.target)) return; box(); const t = stamp(e), c = e.changedTouches;
    if (E.on) { e.preventDefault(); for (let i = 0; i < c.length; i++) editDown(c[i].identifier, c[i].clientX - rx, c[i].clientY - ry, e.target); return; }
    setMode('touch'); if (enabled && awake() && e.cancelable) e.preventDefault();                         // no click, no zoom, no long press menu. Touches on menus never come here
    for (const f of fingers) if (f.role) { let here = false; for (let i = 0; i < e.touches.length; i++) if (e.touches[i].identifier === f.id) here = true; if (!here) { letGo(f, t, true); f.role = 0; } }      // a lift the browser forgot to tell
    for (let i = 0; i < c.length; i++) land(c[i].identifier, c[i].clientX - rx, c[i].clientY - ry, t);
  }
  function onTouchMove(e) {
    lastTouch = now(); const t = stamp(e), c = e.changedTouches; let mine = false;
    for (let i = 0; i < c.length; i++) { const x = c[i].clientX - rx, y = c[i].clientY - ry; if (E.on) { editMove(c[i].identifier, x, y); mine = true; continue; } const f = find(c[i].identifier); if (f) { mine = true; slide(f, x, y, t); } }
    if (mine && e.cancelable) e.preventDefault();                                                         // no scroll, no pull to refresh
  }
  function onTouchEnd(e) {
    lastTouch = now(); const t = stamp(e), c = e.changedTouches, cancel = e.type === 'touchcancel'; let mine = false;
    for (let i = 0; i < c.length; i++) {
      if (E.on) { editUp(c[i].identifier); mine = true; } const f = find(c[i].identifier); if (!f) continue; const x = c[i].clientX - rx, y = c[i].clientY - ry;
      if (f.role !== REST) { mine = true; if (!cancel && (x !== f.x || y !== f.y)) slide(f, x, y, t); letGo(f, t, cancel); } f.role = 0; f.id = -1;
    }
    if (mine && e.cancelable) e.preventDefault();
  }
  const shove = (x, y) => btn('vaar', 'f').svg.animate?.([{ transform: 'none' }, { transform: `translate(${x * 12}px,${-y * 12}px)` }, { transform: 'none' }], 240);

  // ---- moving and scaling the buttons (settings menu) ---------------------------------------------------------------------------------------------
  const E = { on: false, set: 'e', b: null, id: null, id2: null, gx: 0, gy: 0, x: 0, y: 0, x2: 0, y2: 0, d0: 1, s0: 1, done: null };
  const spot = (b) => pos[b.set][b.key] || (pos[b.set][b.key] = { x: 0, y: 0, s: 1 });
  const save = () => ctx.settings?.set?.('touch', JSON.parse(JSON.stringify(pos)));
  function choose(b) { for (const o of B) o.el.classList.toggle('sel', o === b); E.b = b; }
  /** await edit(true): the player moves the buttons and taps "Theek hai". Works while the game is paused. */
  function edit(v = true) {
    if (v === E.on) return Promise.resolve(); const t = now();
    if (v) {
      letAll(t); clear(t); for (const b of [WEAP, ...ITEMS]) if (!b.word) dress(b, b === WEAP ? 'Hathiyar' : 'Cheez', b === WEAP ? null : 'cheez'); shownWeapon = undefined;
      E.on = true; layer.classList.add('edit'); editDo(L.fight ? 'f' : 'e'); measure(); return new Promise((r) => { E.done = r; });
    }
    E.on = false; E.id = E.id2 = null; choose(null); layer.classList.remove('edit'); save(); measure(); ctx.emit?.('edit', false); const d = E.done; E.done = null; d?.(); return Promise.resolve();
  }
  function editDo(w) {
    if (w === 'e' || w === 'f') { E.set = w; choose(null); for (const b of bar.querySelectorAll('[data-do=e],[data-do=f]')) b.classList.toggle('sel', b.dataset.do === w); show(); }
    else if (w === 'done') edit(false); else if (w === 'reset') { pos = { e: {}, f: {} }; place(); save(); }
    else if (E.b) { const o = spot(E.b); o.s = clamp(o.s * (w === 'big' ? 1.12 : 1 / 1.12), 0.7, 1.8); place(); save(); }
  }
  function editDown(id, x, y, target) {
    const w = target?.closest?.('[data-do]'); if (w) return editDo(w.dataset.do);
    if (E.id !== null && E.b) { E.id2 = id; E.x2 = x; E.y2 = y; E.d0 = Math.max(20, Math.hypot(x - E.x, y - E.y)); E.s0 = spot(E.b).s; return; }
    const b = pick(x, y); choose(b); if (b) { E.id = id; E.x = x; E.y = y; E.gx = b.x - x; E.gy = b.y - y; }
  }
  function editMove(id, x, y) {
    if (!E.b || (id !== E.id && id !== E.id2)) return; if (id === E.id) { E.x = x; E.y = y; } else { E.x2 = x; E.y2 = y; } const o = spot(E.b), b = E.b;
    if (E.id2 !== null) o.s = clamp(E.s0 * Math.hypot(E.x2 - E.x, E.y2 - E.y) / E.d0, 0.7, 1.8);
    else { const r = b.px + 4, px = clamp(x + E.gx, r, W - r), py = clamp(y + E.gy, r, H - r); o.x = ((left ? W - px : px) - b.bx) / u; o.y = (py - b.by) / u; }
    place();
  }
  function editUp(id) { if (id === E.id2) E.id2 = null; else if (id === E.id) E.id = E.id2 = null; else return; save(); }

  // ---- everything together --------------------------------------------------------------------------------------------------------------------
  const I = {
    walks(v) { if (v !== walks) { walks = v; if (I.mode === 'touch') show(); } },
    mode: 'desk', move: { x: 0, y: 0 }, look: { x: 0, y: 0 }, dodgeDir: { x: 0, y: -1 }, throwDir: { x: 0, y: 1 }, tap: null, enabled: true, locked: false, free: false, pad: false, portrait: false,
    down: (a) => on[IDX[a]] === 1, hit: (a) => hitF[IDX[a]] === 1, up: (a) => upF[IDX[a]] === 1,
    held: (a) => { const i = IDX[a]; return on[i] ? Math.max(0, last - since[i]) / 1000 : upF[i] ? dur[i] / 1000 : 0; },
    update, end, layout, lock, unlock, enable, rumble, edit, landscape, dispose,
    set(a, v) { const i = IDX[a]; if (latches(i) && !!lat[i] !== !!v) { lat[i] = v ? 1 : 0; sync(i, now()); } },
    beat() { GRABB.svg.animate?.([{ transform: 'scale(1)' }, { transform: 'scale(1.09)' }, { transform: 'scale(1)' }], 260); },
    label: (a) => keyLabel(table[a]?.[0]), keys: () => JSON.parse(JSON.stringify(table)), buttons: () => B.filter((b) => b.vis).map((b) => ({ key: b.key, set: b.set || '', x: b.x, y: b.y, w: b.w, h: b.h })),
    bind(a, code) { const k = { ...opt('keys', {}) }, c = codeName(code), old = table[a]?.[0]; for (const o in table) if (o !== a && table[o][0] === c) k[o] = old || []; k[a] = c; ctx.settings?.set?.('keys', k); bindKeys(k); },      // the key was taken: the two swap
    capture: () => new Promise((done) => {                 // "press a key" in the settings. Esc gives null
      const off = [], end1 = (c) => { off.forEach((f) => f()); done(c); }, eat = (f) => (e) => { e.preventDefault(); e.stopImmediatePropagation(); f(e); }, o = { capture: true, passive: false };
      off.push(listen(window, 'keydown', eat((e) => { if (!e.repeat) end1(e.code === 'Escape' ? null : e.code); }), o), listen(window, 'mousedown', eat((e) => end1('Mouse' + e.button)), o), listen(window, 'wheel', eat((e) => { if (e.deltaY) end1(e.deltaY > 0 ? 'WheelDown' : 'WheelUp'); }), o));
    }),
  };
  function update(dt = 1 / 60) {
    const t = now(), slept = t - last >= SLEEP, live = enabled && !I.portrait; last = t; hitF.fill(0); upF.fill(0); I.tap = null;
    if (slept) { lookX = lookY = 0; askT = 0; if (live) for (const f of fingers) if (f.role === REST) adopt(f); }
    if (pads) pollPad(t, dt, live);
    if (live) {
      hand.at(t); if (askT && t - askT >= 50) dodge(t, true); if (!wDone && wN && wN < 3 && wSum >= 3 && t - wT > 60) wheelStep(t);      // one slow click of a Mac mouse is only 4 px
      touchTick(t, dt);
    }
    drain(); if (I.tap?.direct) ctx.emit?.('tap', tap);
    let x = on[RIGHT] - on[LEFT], y = on[FORWARD] - on[BACK]; const m = Math.hypot(x, y); if (m > 1) { x /= m; y /= m; }
    if (live) { x += stickX + padX; y += stickY + padY; const k = Math.hypot(x, y); if (k > 1) { x /= k; y /= k; } I.move.x = x; I.move.y = y; } else I.move.x = I.move.y = 0;
    if (lat[RUN]) { if (x || y || !runT) runT = t; else if (t - runT > 1500) drop(RUN, t); } else runT = 0;                            // a switched-on run ends when you stand
    let lx = lookX + padLX, ly = lookY + padLY; lookX = lookY = 0;
    if (I.free && armed && I.mode === 'desk') { const k = (gone ? Math.max(0, 1 - (t - gone) / 1200) : 1) * dt * Math.min(1.6, sens); lx += edgeOf(ex, 0.8) * 2.4 * k; ly += edgeOf(ey, 0.86) * 1.1 * k * inv; }
    I.look.x = live ? lx : 0; I.look.y = live ? ly : 0; paint();
  }
  function end() { hitF.fill(0); upF.fill(0); I.look.x = I.look.y = 0; I.tap = null; }
  function enable(v = true) {
    v = !!v; if (v === enabled) return; const t = now(); if (!v) letAll(t); clear(t, !v); enabled = I.enabled = v;
    if (v) {                                               // keys and thumbs that are still down go on: hold W through a cutscene and you walk when it ends
      for (const c of phys) { const l = bind.get(c); if (l?.some(holdable)) { held.set(c, l); for (const a of l) if (holdable(a)) act(a, 1, t); } }
      if (!I.portrait) for (const f of fingers) if (f.role === REST) adopt(f);
    }
    say(); show();
  }
  function setMode(m) {
    if (I.mode === m) return; const t = now(); I.mode = m; if (m === 'desk') { for (const f of fingers) if (f.role) { letGo(f, t, true); f.role = 0; } } else { I.pad = false; keysUp(t); I.free = false; }
    measure(); ctx.emit?.('inputmode', m);
  }
  function rumble(ms = 60, k = 1) {
    k = clamp(k, 0, 1); if (!k || opt('rumble', true) === false) return;
    if (I.pad) { try { thePad?.vibrationActuator?.playEffect?.('dual-rumble', { duration: ms, strongMagnitude: k, weakMagnitude: k * 0.6 })?.catch?.(() => {}); } catch { /* no motor */ } }
    if (I.mode !== 'touch' || !navigator.vibrate || navigator.userActivation?.hasBeenActive === false) return;
    if (k > 0.85 || ms < 30) { navigator.vibrate(Math.max(8, Math.round(ms < 30 ? ms * k : ms))); return; }                              // a phone motor is only on or off: weaker means shorter beats
    const a = Math.round(7 + 14 * k), b = Math.round(20 - 13 * k), l = []; for (let t = 0; t < ms; t += a + b) l.push(a, b); navigator.vibrate(l);
  }
  /** Android: full screen and turned, even when the phone is set to stay upright. iPhones do not offer it. Call it inside a tap. */
  async function landscape() { try { if (!document.fullscreenElement) await document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }); await screen.orientation?.lock?.('landscape'); return true; } catch { return false; } }
  function read() {
    const s = +opt('sens', 1), tg = !!opt('toggle', false), p = opt('touch', null); sens = s > 0 ? clamp(s, 0.1, 6) : 1; inv = opt('invert', false) ? -1 : 1; left = !!opt('left', false);
    if (tg !== toggle) { clear(now()); toggle = tg; } bindKeys(opt('keys', {}));
    if (E.id === null) { pos = { e: {}, f: {} }; for (const k of ['e', 'f']) for (const n in p?.[k] || {}) { const o = p[k][n]; if (o && [o.x, o.y, o.s].every(Number.isFinite)) pos[k][n] = { x: o.x, y: o.y, s: clamp(o.s, 0.7, 1.8) }; } }
    place(); show();
  }
  function dispose() { offs.forEach((f) => f()); offs.length = 0; watch?.disconnect(); clearTimeout(retry); if (I.locked) document.exitPointerLock(); layer.remove(); turnEl.remove(); root.classList.remove('tc-root'); document.documentElement.classList.remove('tc-play'); canvas.style.cursor = canvas.style.touchAction = ''; }

  root.classList.add('tc-root'); canvas.style.touchAction = 'none'; if (root !== document.body && getComputedStyle(root).position === 'static') root.style.position = 'relative';
  if (canvas.parentNode === root) canvas.after(layer); else root.append(layer); root.append(turnEl);      // right after the picture, so every menu lies above it
  if (ctx.q?.phone || matchMedia('(hover: none) and (pointer: coarse)').matches) I.mode = 'touch';
  const loud = { passive: false }, calm = { passive: true };
  listen(window, 'keydown', onKeyDown); listen(window, 'keyup', onKeyUp); listen(window, 'blur', () => { phys.clear(); seen = false; keysUp(now()); });
  listen(document, 'visibilitychange', () => { if (document.hidden) { phys.clear(); for (const f of fingers) if (f.role) { letGo(f, now(), true); f.role = 0; } clear(now(), true); } });
  listen(window, 'mousedown', onMouseDown); listen(window, 'mouseup', onMouseUp); listen(window, 'mousemove', onMouseMove, calm); listen(document.documentElement, 'mouseleave', onLeave); listen(document.documentElement, 'mouseenter', onEnter);
  listen(root, 'wheel', onWheel, loud); listen(document, 'pointerlockchange', onLock); listen(document, 'pointerlockerror', () => { if (asking === 1) refused(); });
  listen(root, 'touchstart', onTouchStart, loud); listen(root, 'touchmove', onTouchMove, loud); listen(root, 'touchend', onTouchEnd, loud); listen(root, 'touchcancel', onTouchEnd, loud);
  for (const ev of ['touchstart', 'touchend']) listen(window, ev, () => { lastTouch = now(); }, { passive: true, capture: true });
  for (const ev of ['contextmenu', 'selectstart', 'dragstart', 'dblclick', 'auxclick']) listen(root, ev, (e) => { if (ours(e.target)) e.preventDefault(); });
  for (const ev of ['gesturestart', 'gesturechange']) listen(document, ev, (e) => { if (enabled) e.preventDefault(); }, loud);     // iOS pinch
  listen(window, 'gamepadconnected', () => { pads++; padSync = true; }); listen(window, 'gamepaddisconnected', () => { pads = Math.max(0, pads - 1); I.pad = false; padWas.fill(0); padX = padY = padLX = padLY = 0; keysUp(now()); });
  listen(window, 'resize', measure); listen(window, 'orientationchange', later); listen(screen.orientation, 'change', later); listen(turnEl, 'click', landscape);
  const watch = globalThis.ResizeObserver ? new ResizeObserver(measure) : null; watch?.observe(root);
  offs.push(ctx.on?.('settings', read) || (() => {}));
  for (const [ev, list] of [['winded', [BREATH, BLOCK, RUN, HEAVY]], ['parry', [BLOCK]], ['grab', [BREATH, BLOCK, RUN, HEAVY]], ['death', [BREATH, BLOCK, RUN, HEAVY, CROUCH]]]) offs.push(ctx.on?.(ev, () => { for (const a of list) drop(a, now()); }) || (() => {}));
  bindKeys({}); read(); measure();
  return I;
}
