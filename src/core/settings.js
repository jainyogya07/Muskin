// Player settings: defaults, checks, localStorage, change event. No DOM needed, so it also runs in node tests.
//   const settings = createSettings({ emit: ctx.emit });     // emit is optional: sends the game event 'settings'
//   settings.get('subs'); settings.set('subs', 2); settings.on(({ key, value, old }) => …); settings.reset();
const STORE = 'muskin.settings';

/** Where each action sits. Values: KeyboardEvent.code, Mouse0 (left) Mouse1 (middle) Mouse2 (right), WheelUp, WheelDown.
 *  settings.get('keys') holds only what the player changed: use keyMap(settings) for the full list. `heavy` = attack held. */
export const DEFAULT_KEYS = Object.freeze({
  fwd: 'KeyW', back: 'KeyS', left: 'KeyA', right: 'KeyD', run: 'ShiftLeft', crouch: 'KeyC', use: 'KeyE', torch: 'KeyF', goal: 'Tab',
  breath: 'Space', attack: 'Mouse0', block: 'Mouse2', push: 'KeyV', dodge: 'KeyQ', throw: 'KeyG',
  slot1: 'Digit1', slot2: 'Digit2', slot3: 'Digit3', slot4: 'Digit4', next: 'WheelDown', prev: 'WheelUp', notes: 'KeyJ', answer: 'KeyT',
});
export const keyMap = (settings) => ({ ...DEFAULT_KEYS, ...settings?.get('keys') });

/** Keys the browser needs (Ctrl+W would close the game while walking) can not be used. */
export const allowedKey = (code) => !!code && !/^(Escape|Control|Alt|Meta|OS|ContextMenu|CapsLock|NumLock|ScrollLock|PrintScreen|Pause|F\d+$|Unidentified)/.test(code);

/** Put `action` on `code`. If another action already has it nothing changes and `clash` names it; with swap=true the two trade places. */
export function remap(keys, action, code, swap = false) {
  const full = { ...DEFAULT_KEYS, ...keys }, old = full[action];
  if (old === code) return { keys, clash: null, done: true };
  const clash = Object.keys(full).find((a) => a !== action && full[a] === code) || null;
  if (clash && !swap) return { keys, clash, done: false };
  full[action] = code; if (clash) full[clash] = old;
  return { keys: Object.fromEntries(Object.entries(full).filter(([a, c]) => DEFAULT_KEYS[a] !== c)), clash, done: true };
}

const asks = (q) => typeof matchMedia === 'function' && matchMedia(q).matches;
/** Fresh defaults. A phone starts at 30 fps (04 PDF); a player whose system asks for less motion starts with a still head. */
export function defaults() {
  const calm = asks('(prefers-reduced-motion: reduce)'), phone = asks('(hover: none) and (pointer: coarse)');
  return {
    scareVol: 1, musicVol: 0.8, voiceVol: 1, sfxVol: 1,       // 0..1
    flash: true,                                              // lightning and white flashes allowed
    shake: calm ? 0.2 : 1, bob: !calm,                        // camera motion
    subs: 1, plate: false,                                    // subtitle size 0 1 2, dark plate behind them
    bright: 1,                                                // multiplies the exposure, 0.5..2
    colorblind: false, fps: phone ? 30 : 60, quality: 'auto', // 'auto' | 0..3
    sens: 1, invert: false, left: false, toggle: false,       // look speed 0.2..3, flipped y, left handed touch, tap instead of hold
    keys: {}, touch: {}, diff: 'darr',
    seen: false, plain: false,                                // ui: first screens shown, notes in printed letters
  };
}

const num = (lo, hi) => (v) => (typeof v === 'number' && Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : undefined);
const bool = (v) => (typeof v === 'boolean' ? v : undefined);
const oneOf = (...list) => (v) => (list.includes(v) ? v : undefined);
const plainObject = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? Object.freeze({ ...v }) : undefined);
const RULES = {
  scareVol: num(0, 1), musicVol: num(0, 1), voiceVol: num(0, 1), sfxVol: num(0, 1), flash: bool, shake: num(0, 1), bob: bool,
  subs: oneOf(0, 1, 2), plate: bool, bright: num(0.5, 2), colorblind: bool, fps: oneOf(30, 60), quality: oneOf('auto', 0, 1, 2, 3),
  sens: num(0.2, 3), invert: bool, left: bool, toggle: bool, touch: plainObject, diff: oneOf('kahani', 'darr', '215'), seen: bool, plain: bool,
  keys: (v) => plainObject(v) && Object.freeze(Object.fromEntries(Object.entries(v).filter(([a, c]) => a in DEFAULT_KEYS && typeof c === 'string'))),
};
const clean = (k, v) => (RULES[k] ? RULES[k](v) : v);

export function createSettings({ emit, storage } = {}) {
  const base = defaults(), now = { ...base }, fns = new Set();
  let store = storage; try { store ??= globalThis.localStorage; } catch { store = null; }        // blocked in some embedded pages
  try {
    const saved = JSON.parse(store?.getItem(STORE) || '{}');
    for (const k in saved) { const v = clean(k, saved[k]); if (v !== undefined) now[k] = v; }
  } catch { /* broken or missing save: the defaults stay */ }

  // Only changed values are written, so a better default later still reaches old players.
  function save() {
    const out = {}; for (const k in now) if (JSON.stringify(now[k]) !== JSON.stringify(base[k])) out[k] = now[k];
    try { store?.setItem(STORE, JSON.stringify(out)); return true; } catch { return false; }
  }
  function put(k, v) {
    const old = now[k]; if (v === old || JSON.stringify(v) === JSON.stringify(old)) return false;
    now[k] = v; const e = { key: k, value: v, old };
    for (const f of [...fns]) f(e);
    emit?.('settings', e); return true;
  }
  return {
    get: (k) => now[k],
    /** Wrong values are ignored, numbers are clamped. Returns true when something changed. */
    set(k, v) { const c = clean(k, v); if (c === undefined) return false; const did = put(k, c); if (did) save(); return did; },
    /** on(fn) or on('settings', fn): fn({key, value, old}). Returns a function that stops it. */
    on(ev, fn) { const f = typeof ev === 'function' ? ev : fn; fns.add(f); return () => fns.delete(f); },
    /** reset() puts everything back (not the "first screens seen" mark), reset('keys') only one. One event per changed key. */
    reset(k) { for (const n of k ? [k] : Object.keys(base)) if (k || n !== 'seen') put(n, base[n]); save(); },
    all: () => ({ ...now }), save,
  };
}
