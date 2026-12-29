// Interface of "2:15 AM": plain DOM and CSS over the canvas.
// One idea carries every screen: printed type belongs to the house (the Owner's stationery), handwriting belongs to Muskin.
// Nothing runs per frame here. grab(), prompt(…{hold}) and showGoal() may be called every frame: they only touch transform and opacity.
// Game events sent: pause resume restart menu | modal {open,name} | touchedit | suno {vol} | goal {text} | tap {a,down} (phone) | ui {do} (menu sounds)
import './ui.css';
import { createSettings, keyMap, remap, allowedKey } from '../core/settings.js';

// ---------------------------------------------------------------- words
export const WORDS = {
  gate: {
    ear: 'Headphones pehen lo.', ear2: 'Is ghar mein kaan aankhon se pehle dekhte hain.',
    warn: 'Is game mein achanak tez awaazein aur tez chamak hain.', flash: 'Bijli ki chamak band karo', go: 'Theek hai',
  },
  title: { new: 'Shuru', continue: 'Jaari', settings: 'Settings', scenes: 'Scenes', test: 'Sirf testing ke liye', fake: 'Baith jao' },
  diff: {
    ask: 'Kitna darr chahiye?', over: 'Naya shuru karoge to purana save mit jaayega.', back: 'Wapas',
    kahani: ['Kahani', 'Dushman dheere vaar karte hain, aur atko to madad jaldi milti hai.'],
    darr: ['Darr', 'Jaisa socha gaya tha: chaar chot mein maut.'],
    215: ['2:15', 'Do chot mein maut, aur madad kabhi nahi aati.'],
  },
  pause: {
    head: 'Thak gaye?', back: 'Wapas', settings: 'Settings', notes: 'Notes', again: 'Scene dobara', menu: 'Main menu',
    ask: 'Main menu pe chalein? Ye scene phir shuru se khelna padega.', yes: 'Haan, chalo', no: 'Nahi, ruko',
  },
  set: {
    head: 'Settings', back: 'Wapas', on: 'Chalu', off: 'Band', yes: 'Haan', no: 'Nahi', suno: 'Suno',
    groups: { aaram: 'Aaram', dekhna: 'Dekhna', haath: 'Haath', speed: 'Speed', awaaz: 'Awaaz' },
    scareVol: ['Jumpscare ki awaaz', 'Sirf darane wali awaazein kam hongi, baaki game wahi rahega.'],
    flash: ['Bijli ki chamak', 'Band karo to tez safed chamak nahi aayegi.'],
    shake: ['Camera ka hilna'], bob: ['Chalte waqt sar ka hilna'],
    diff: ['Mushkil', 'Agle scene se badlegi.'],
    subs: ['Subtitle ka size'], sizes: ['Chhota', 'Beech ka', 'Bada'], sample: ['OWNER', 'Neend achhi aayi?'],
    plate: ['Subtitle ke peeche kaali patti'],
    bright: ['Brightness', 'Itna rakho ki pehli chaabi na dikhe, doosri mushkil se dikhe, aur teesri saaf.'],
    colorblind: ['Colour blind rang', 'Khatre ka laal rang chamakta narangi ho jaayega.'],
    sens: ['Dekhne ki speed'], invert: ['Upar neeche ulta'],
    left: ['Left hand mode', 'Phone pe stick right mein, buttons left mein.'],
    toggle: ['Dabaye rakhne ki jagah ek tap', 'Daudna, jhukna, saans rokna aur block: ek tap se chalu, doosre se band.'],
    touch: ['Phone ke buttons', 'Jahan ungli pahunche, wahan rakho.', 'Khisko'],
    keys: ['Keys', 'Badalne ke liye kisi bhi line pe click karo.'],
    fps: ['Frame rate', '30 pe laptop aur phone thande rehte hain.'],
    quality: ['Quality', 'Auto khud dekh leta hai ki machine kitna sambhaal legi.'], levels: ['Auto', 'Halki', 'Theek', 'Achhi', 'Poori'],
    voiceVol: ['Baatein'], sfxVol: ['Ghar aur kadam'], musicVol: ['Music'],
    reset: 'Sab pehle jaisa', resetAsk: 'Saari settings pehle jaisi ho jaayengi.', resetYes: 'Haan, kar do', resetNo: 'Rehne do',
    press: 'Key dabao', bad: 'Ye key browser ke kaam ki hai. Koi aur dabao.',
    clash: (key, other, mine) => `${key} abhi “${other}” pe hai. Badal doon? Tab “${other}” ki key ${mine} ho jaayegi.`, swap: 'Badal do', keep: 'Rehne do',
  },
  actions: {
    fwd: 'Aage', back: 'Peeche', left: 'Baayein', right: 'Daayein', run: 'Daudna', crouch: 'Jhukna, chhupna', use: 'Uthana, kholna, chhudana',
    torch: 'Torch', goal: 'Hatheli dekhna', breath: 'Saans rokna', attack: 'Vaar, daba ke bhaari', block: 'Block, parry', push: 'Dhakka',
    dodge: 'Bachna', throw: 'Cheez phenkna', slot1: 'Hathiyar 1', slot2: 'Hathiyar 2', slot3: 'Hathiyar 3', slot4: 'Hathiyar 4',
    next: 'Agla hathiyar', prev: 'Pichhla hathiyar', notes: 'Notes', answer: 'Jawab dena',
  },
  notes: { head: 'Notes', none: 'Abhi tak kuch nahi mila.', back: 'Wapas', close: 'Rakh do', plain: 'Saaf akshar', hand: 'Haath ki likhaai', got: 'Note rakh liya' },
  play: { hold: 'daba ke rakho', free: 'Haath chhudao', beat: 'Dhadkan ke saath', mash: 'Baar baar dabao', tap: 'Tap', answer: 'Jawab do' },
  goal: { hint: 'Hatheli pe kuch likha hai', swipe: 'Do ungli se upar swipe karo' },
  death: { text: 'Phir se do pandrah.', again: 'Dobara' },
  end: { more: 'Aage' },
  turn: ['Phone ghuma lo.', 'Game chaudi screen pe chalta hai.'],
  // the house gets ready for its guest while the files load
  load: ['Mombattiyan jalayi ja rahi hain.', 'Aapka kamra taiyaar ho raha hai.', 'Tasveeron se dhool hatayi ja rahi hai.', 'Ghadi milayi ja rahi hai.', 'Aapke liye ek kursi khaali ki ja rahi hai.'],
  keys: {
    Space: 'Space', Tab: 'Tab', Enter: 'Enter', Backspace: 'Backspace', ShiftLeft: 'Shift', ShiftRight: 'Right Shift', ArrowUp: 'Up', ArrowDown: 'Down', ArrowLeft: 'Left', ArrowRight: 'Right',
    Mouse0: 'Left click', Mouse1: 'Middle click', Mouse2: 'Right click', WheelUp: 'Scroll upar', WheelDown: 'Scroll neeche', Minus: '-', Equal: '=', Comma: ',', Period: '.', Slash: '/', Semicolon: ';', Quote: "'", BracketLeft: '[', BracketRight: ']', Backslash: '\\', Backquote: '`',
  },
};

// Speakers: printed name and their own muted colour (all pass 6:1 on black). Blue greys are kept for the people who are saving him.
export const WHO = {
  MUSKIN: ['Muskin', '#d0ba8c'], OWNER: ['Owner', '#cf9a90'], MAA: ['Maa', '#a4b9cd'], PAPA: ['Papa', '#a4b9cd'], CHALNE: ['Chalne wala', '#a4b9cd'], AWAAZ: ['Awaaz', '#bcb1a0'],
  RADIO: ['Radio', '#a9aca0'], BACHCHE: ['Bachche', '#aebd9c'], BACHCHA: ['Bachcha', '#aebd9c'], LADKA: ['Bachcha', '#aebd9c'], DADI: ['Dadi', '#cda286'], NURSE: ['Nurse', '#a9bfbf'], FRAMEHEAD: ['Frame-head', '#bfa569'],
  CAROUSEL: ['Carousel', '#cb9a78'], FURNACE: ['Furnace-head', '#d39a68'], MEHMAAN: ['Mehmaan', '#aca6b4'], HAMSHAKL: ['Hamshakl', '#b7b48f'], AAINE: ['Aaine wala', '#b2b6bb'], FARIDA: ['Farida', '#c2a9b0'],
  BOODHA: ['Boodha Muskin', '#bcae94'], DADI: ['Dadi', '#c98f86'], AAINA: ['Aaine wala', '#a9c0c4'], MUSKIN10: ['Muskin, 10', '#d0ba8c'], MUSKIN30: ['Muskin, 30', '#c9b186'], MUSKIN70: ['Muskin, 70', '#bcae94'], MACHINE: ['Machine', '#c7a06f'], NOTE: ['Note', '#bcb1a0'],
};

export function keyName(code) {
  if (!code) return ''; if (WORDS.keys[code]) return WORDS.keys[code];
  return code.replace(/^Key/, '').replace(/^Digit/, '').replace(/^Numpad(?=.)/, 'Num ');
}

// ---------------------------------------------------------------- subtitles: cut at natural pauses
const JOIN = /^(aur|par|lekin|magar|kyunki|to|phir|taaki|jab|tab|agar|ya|jo|jaise|warna|bas)$/i;
/** Cuts a line into pieces of at most `max` letters: first at a full stop, then a comma, then before a joining word, else at an even place. */
export function splitText(text, max = 84) {
  const out = []; let rest = String(text).trim().replace(/\s+/g, ' ');
  while (rest.length > max) {
    const parts = Math.ceil(rest.length / max), ideal = rest.length / parts; let best = -1, top = -1e9;
    for (let i = rest.indexOf(' '); i > 0 && i <= max; i = rest.indexOf(' ', i + 1)) {
      const before = rest[i - 1], next = rest.slice(i + 1).split(' ')[0], left = rest.length - i - 1;
      let s = /[.?!…]/.test(before) ? 60 : /[,;:]/.test(before) ? 38 : JOIN.test(next) ? 20 : 0;
      s -= 55 * Math.abs(i - ideal) / ideal; if (i < 12 || left < 12) s -= 50;                      // no crumbs
      if (left > max * (parts - 1)) s -= 25;                                                        // would need one more piece
      if (s > top) { top = s; best = i; }
    }
    if (best < 0) { best = rest.indexOf(' '); if (best < 0) break; }                                  // one giant word
    out.push(rest.slice(0, best)); rest = rest.slice(best + 1);
  }
  out.push(rest); return out;
}
/** Seconds for every piece. With the length of the voice it is shared out by letters and pauses; without it by reading speed. */
export function timeText(parts, sec) {
  if (!(sec > 0)) return parts.map((p) => Math.max(1.6, 0.8 + p.length / 14));
  const w = parts.map((p) => p.length + (/[.?!…]$/.test(p) ? 8 : /[,;:]$/.test(p) ? 4 : 1)), sum = w.reduce((a, b) => a + b, 0);
  return w.map((x) => (sec * x) / sum);
}

// ---------------------------------------------------------------- lines and ribbons (used by the pen and by the logo)
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
function dice(seed) { let a = 2166136261; for (const c of String(seed)) a = Math.imul(a ^ c.charCodeAt(0), 16777619); return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** Smooth curve through points [x, y, (width)]; a point with .c is a sharp corner. */
function curve(p, n) {
  const out = [];
  for (let i = 0; i < p.length - 1; i++) {
    const b = p[i], c = p[i + 1], a = i === 0 || b.c ? b : p[i - 1], d = i + 2 >= p.length || c.c ? c : p[i + 2];
    for (let j = 0; j < n; j++) { const t = j / n, t2 = t * t, t3 = t2 * t; out.push(b.map((_, k) => 0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t2 + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t3))); }
  }
  out.push([...p[p.length - 1]]); return out;
}
/** Outline of a line whose width changes along the way. Always wound the same way round. */
function ribbon(q) {
  const L = [], R = [];
  for (let i = 0; i < q.length; i++) {
    const a = q[Math.max(0, i - 1)], b = q[Math.min(q.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], m = q[i][2] / 2 / (Math.hypot(dx, dy) || 1);
    L.push([q[i][0] - dy * m, q[i][1] + dx * m]); R.push([q[i][0] + dy * m, q[i][1] - dx * m]);
  }
  return L.concat(R.reverse());
}

// ---------------------------------------------------------------- the pen: our own handwriting, so it looks the same on every machine
// "width|stroke|stroke": a stroke is x,y points (small letter height 10, capitals 20, up is +); * marks a sharp corner.
const PEN = {
  a: '10.6|8.6,8.4 6,10 2.3,8.5 .6,4 2.3,.2 5.4,1.5 8.2,6.4 *8.8,9.8 8.2,3.6 8.9,.5 11,1.5', b: '9.4|1.8,21 1.2,10 *.9,1 1.6,6.8 5,10 8.4,7.6 7.9,2.6 4.6,-.1 1.1,1.2',
  c: '8.4|7.8,8.3 5.4,10 1.9,8.1 .6,3.9 2.8,.2 6.2,.6 8.6,2.8', d: '10.8|8.4,8 5.8,9.9 2,8.1 .6,3.7 2.6,.1 5.8,1.8 8.4,7 *9.8,21 8.7,8 8.5,1.8 9.6,.3 11.4,1.7',
  e: '8.8|1,4.7 4.8,5.5 7.4,7.8 5.5,10 2.1,8.5 .7,4 2.9,.2 6.3,.5 9,2.9', f: '6.6|8,19 6,21.3 4,18.4 3.3,8 2.8,-3 1.2,-7.6|.2,9.4 7.2,10.1',
  g: '9.8|8.5,8.5 6,10 2.3,8.5 .8,4.5 2.6,1 5.7,2.3 8.2,6.8 *8.9,9.8 8.5,0 7.2,-7.4 3.8,-9.7 .8,-7.2', h: '10.4|2,21 1.3,10 *.9,.1 1.9,6 5,10 7.6,8.4 7.6,3 8.5,.3 10.6,1.7',
  i: '4.4|1.5,9.7 1.1,3.2 1.9,.3 4,1.7|2.1,14 2.5,14.5', j: '4.6|3.2,9.7 2.9,0 1.9,-7.2 -1,-9.4 -3.4,-7.2|3.6,14 4,14.5',
  k: '9|2,21 1.3,10 .9,0|7.7,9.9 4,6.6 *1.5,4.9 5,3 7.7,.4 9.6,1', l: '4.6|2,21 1.3,8 1.4,1.7 2.6,.2 4.6,1.6',
  m: '14.2|1.1,9.8 *.9,.2 2,7 4.5,10 6.2,8.4 *6.1,.4 7.3,7.2 9.9,10 11.7,8.3 11.6,2.4 12.5,.3 14.4,1.6', n: '10.2|1.1,9.8 *.9,.2 2.2,7 5.1,10 7.3,8.3 7.2,2.6 8.2,.3 10.3,1.6',
  o: '8.8|5.2,10 2,8.6 .6,4.4 2.5,.3 5.9,.6 8,4.7 7,8.8 4.6,10', p: '9.2|1.5,9.8 1.1,0 .8,-9.8|1.2,6 3.1,9.4 6.5,9.8 8.3,6.4 6.7,1.3 3.5,.1 1.2,1.9',
  q: '10|8.4,8.5 5.8,10 2.2,8.5 .7,4.3 2.6,.4 5.7,1.8 8.1,6.6 *8.7,9.8 8.3,0 8.1,-9.2 10.6,-7.4', r: '7|1.1,9.8 *.9,.2 2,6.6 4.3,9.8 6.7,9.3',
  s: '7.4|6.8,8.6 4.4,10 1.9,8.4 2.7,6 5.7,4.2 6.5,1.8 4.2,.1 .8,1.3', t: '6.4|3.8,16.4 2.9,8 2.8,1.9 4.1,.2 6.3,1.6|.3,10.3 6.8,10.9',
  u: '10.4|1.1,9.7 .9,3.2 2.6,.2 5.7,1.8 7.6,7 *8.1,9.7 7.8,3 8.6,.3 10.6,1.6', v: '8.4|1,9.7 2.6,4 *4.2,.2 6.4,5.4 8.3,9.9',
  w: '12|1,9.7 2,3 *3.5,.2 5.4,5 *6.3,8.4 7.2,3 *8.7,.2 10.6,5.2 11.9,9.9', x: '8.4|1,9.7 4,5.2 7.8,.2|7.9,9.8 4,5 .7,.2',
  y: '9.4|1.1,9.7 1.7,5.2 4,2.7 6.6,4.4 *8.6,9.8 7.6,0 5.6,-7.2 2.4,-9.5 0,-7.4', z: '8.4|1,9.4 *7.7,9.7 *.8,.3 4.6,.7 8.5,.3',
  A: '12.4|.4,0 4.8,11 *8.3,20.4 10.4,10 12.6,0|3,7.4 11.2,7.9', B: '11.6|2.2,19.8 1.7,10 1.4,.2|1,19.5 7.2,20.3 10,16 7,11.5 *2,10.5 8.6,10.2 11.4,5.4 8,.6 1,.3',
  C: '12|11.9,16.6 9,20.3 4.3,18.4 1,11 2.7,3 7,.2 12.1,3.4', D: '12.6|2.2,19.8 1.7,10 1.4,.3|.6,19.8 7.4,19.1 12.2,12 10.8,4 6,.5 .8,.3',
  E: '10.2|10,19.8 *2.2,19.8 1.8,10 *1.6,.3 10.3,.6|2,10.3 8.4,10.7', F: '9.6|10.3,20 *2.2,19.7 1.8,10 1.5,0|2,10.3 8.2,10.7',
  G: '12.8|11.8,16.4 9,20.3 4.3,18.3 1,10.8 2.8,2.7 7.4,.2 12,3.2|7.6,8.6 *12.4,8.8 12.2,.2', H: '12|2,20 1.5,10 1.2,0|11.8,20 11.3,10 11.4,0|1.5,10.2 11.3,10.7',
  I: '6|3.2,20 2.9,10 2.7,0|.6,19.8 5.9,20.1|.3,.1 5.4,.3', J: '9.4|8.4,20 8.2,6 5.8,.5 2.3,.6 .4,4.4|4.6,19.9 11.4,20.3', K: '11.4|2,20 1.5,10 1.2,0|10.8,19.8 5.4,13 *1.8,9.6 6,6.2 11.8,.2',
  L: '10|2.4,20 1.7,8 *1.4,.4 6,.4 10.4,1', M: '15.2|1,0 2,10 *2.9,20 5.4,11 *8,5.2 11,12 *13.4,20 14.3,10 15.2,0', N: '12|1.2,0 1.7,10 *2.1,20 6.4,10 *11,.3 11.5,10 11.9,20',
  O: '13|7.2,20.2 2.6,17.4 .9,9.6 3.1,2 7.5,.2 12.1,4.6 12.7,12.6 9.8,18.8 6,20.1', P: '10.8|2.2,19.8 1.7,10 1.4,0|1,19.5 7.4,20.3 10.8,15.6 7.9,10.3 2,9.3',
  Q: '13.4|7.2,20.2 2.6,17.4 .9,9.6 3.1,2 7.5,.2 12.1,4.6 12.7,12.6 9.8,18.8 6,20.1|8.2,5.4 14,-1.6', R: '12|2.2,19.8 1.7,10 1.4,0|1,19.5 7.4,20.3 10.4,15.8 7.5,10.8 *2.4,9.9 7.2,5.6 12.2,.2',
  S: '11|10.4,17.2 7.3,20.3 3,18.5 2.5,14 6.5,10.8 10.3,7 9.2,1.9 5,.1 .7,2.8', T: '10.8|.4,19.6 12,20.4|6.5,20 5.9,10 5.6,0', U: '12.6|1.9,20 1.3,8 3.2,1.1 7,.3 10.7,4 11.9,12 12.2,20',
  V: '12|.8,20 4,9 *6.4,.2 9.4,10 12.6,20.2', W: '16.6|.8,20 2.8,9 *4.6,.3 7,8 *8.7,14.8 10.4,7 *12.2,.3 15,10 17,20.2', X: '11.4|1,20 6,10 11.6,0|11.6,20.2 6,10 .5,0', Y: '11.4|1,20 3.4,13.8 *6.3,10 12,20.2|6.3,10 5.9,0', Z: '11.4|1,19.6 *11.2,20.1 6,10 *.8,.4 11.8,.8',
  0: '10|6,19 2.5,16.4 .9,9 2.7,1.6 5.8,.2 8.9,3.7 9.6,11 8.3,17 5.2,19', 1: '6|1,15.4 *4.4,19 4.2,9 4,0', 2: '10|1.4,15 3.6,18.9 7.5,17.8 8.1,13.4 4.6,6.6 *.8,.6 4.6,1 9.6,.7', 3: '9.4|1.2,17 4.6,19.2 8.1,16.4 6.6,11.7 *3.4,10.4 8,9 8.9,4 5.2,.1 .7,2.2',
  4: '10.4|6.6,19 3.4,12 *.8,6.4 5,6.5 10.3,6.9|7.7,12 7.3,6 7,0', 5: '9.4|8.9,19 *2.7,18.6 *1.9,11 5.4,12 8.7,8.6 7.9,2.4 4.2,.1 .7,2', 6: '9.4|7.8,18.6 3.7,13.6 1.1,6.4 2.8,.7 6.3,.5 8.6,4.4 6.7,8.8 3.4,8.2 1.2,4.8', 7: '9.6|.8,18.5 *9.4,19 6,9.6 3.6,0',
  8: '9|7.6,16.4 4.8,19 2.1,16 4,11.5 7.7,7.5 7.1,1.7 3.8,.2 1.3,3.6 3.4,8.8 7.1,13 7.6,16.8', 9: '9|8.1,15.2 5.2,19 1.7,16 1.9,11.4 5,10.1 7.9,13.4 *8.6,17 7.9,8 5.8,0',
  '.': '3|.8,.3 1.4,.7', ',': '3.2|1.6,.9 1.3,-1 .2,-2.9', '?': '8|1,15.4 3,19.1 6.6,18 6.9,13.4 4,9.4 3.5,5.4|3.4,.4 3.9,.8', '!': '3.4|1.8,19.6 1.5,11 1.3,5.2|1.1,.4 1.6,.8', "'": '2.6|1.4,20 .9,15.6', '"': '5|1.4,20 .9,15.6|4,20 3.5,15.6',
  '-': '6.6|.6,7.4 6,7.9', ':': '3|1.4,8 1.9,8.4|.9,1 1.4,1.4', ';': '3.2|1.6,8 2.1,8.4|1.6,.9 1.3,-1 .2,-2.9', '/': '7.6|7.6,20.6 .6,-1', '(': '5|4.6,21 1.4,14 1.2,6 4,-1.4', ')': '5|.6,21 3.8,14 3.8,6 .8,-1.4', '&': '11|11,1 4.6,13 5,18.6 7.6,18 6.6,13 1.6,7 1.6,1.4 5.6,.2 10.6,7.6',
  '₹': '10|1,19 10.4,19.3|1,14.3 10.2,14.6|3,19 7.4,17.6 7.2,11.4 *2,9.8 8.8,0',
};
const FOLD = { '“': '"', '”': '"', '‘': "'", '’': "'", '–': '-', '—': '-' };
const cut = new Map();
function glyph(ch) {
  let g = cut.get(ch); if (g) return g;
  const [w, ...st] = (PEN[ch] || PEN[FOLD[ch]] || PEN['-']).split('|');
  g = { w: +w, s: st.map((s) => s.split(' ').map((p) => { const c = p[0] === '*', q = (c ? p.slice(1) : p).split(',').map(Number); if (c) q.c = true; return q; })) };
  cut.set(ch, g); return g;
}
// How a person writes. wide: letter width, slant, jit: unsure points, vary: uneven letters, base: line that wanders, w: pen width, soft: up strokes thinner, shake: trembling
const HANDS = {
  muskin: { wide: 1, gap: 1.5, slant: 0.17, jit: 0.55, vary: 0.13, base: 0.5, w: 1.05, soft: 0.2, shake: 0, ink: '#1e2a5e' },
  maa: { wide: 1.12, gap: 2, slant: 0.32, jit: 0.35, vary: 0.07, base: 0.35, w: 1.05, soft: 0.42, shake: 0, ink: '#38241d' },
  bachcha: { wide: 1.12, gap: 2.4, slant: -0.03, jit: 1.5, vary: 0.34, base: 1.5, w: 2.1, soft: 0, shake: 0, wax: true, ink: '#8a3b2b' },
};
const handOf = (o = {}) => { const h = { ...(HANDS[typeof o.hand === 'string' ? o.hand : 'muskin'] || HANDS.muskin) }; if (o.shake) { h.shake = 0.9 * o.shake; h.base += o.shake; } if (o.ink) h.ink = o.ink; return h; };
const tidy = (t) => String(t).replace(/…/g, '...');
const penWidth = (text, k, st) => { let x = 0; for (const c of text) x += c === ' ' ? 6.6 * st.wide : glyph(c).w * st.wide + st.gap; return x * k; };
function penWrap(text, max, k, st) {
  const lines = [];
  for (const par of tidy(text).split('\n')) { let line = ''; for (const w of par.split(/\s+/)) { const t = line ? line + ' ' + w : w; if (line && penWidth(t, k, st) > max) { lines.push(line); line = w; } else line = t; } lines.push(line); }
  return lines;
}
function inkStroke(g, pts, k, st, rnd) {
  const q = curve(pts, 7), n = q.length, f = rnd() * 9;
  if (st.shake) for (let i = 0; i < n; i++) { q[i][0] += Math.sin(i * 1.7 + f) * st.shake * k * 0.5; q[i][1] += Math.cos(i * 1.3 + f * 2) * st.shake * k * 0.45; }
  const draw = (scale, ox, oy) => {
    for (let i = 0; i < n; i++) {
      const a = q[Math.max(0, i - 1)], b = q[Math.min(n - 1, i + 1)], down = (b[1] - a[1]) / (Math.hypot(b[0] - a[0], b[1] - a[1]) || 1), end = Math.min(i, n - 1 - i) / (n * 0.16 + 1);
      q[i][2] = st.w * k * scale * (1 + st.soft * down) * (0.72 + 0.28 * clamp(end)) * (0.92 + 0.16 * Math.sin(i * 0.55 + f));
    }
    const p = ribbon(q); g.beginPath(); p.forEach((v, i) => (i ? g.lineTo(v[0] + ox, v[1] + oy) : g.moveTo(v[0] + ox, v[1] + oy))); g.closePath();
    for (const e of [q[0], q[n - 1]]) { g.moveTo(e[0] + ox + e[2] / 2, e[1] + oy); g.arc(e[0] + ox, e[1] + oy, Math.max(0.01, e[2] / 2), 0, 7); }
    g.fill();
  };
  if (!st.wax) return draw(1, 0, 0);
  const a = g.globalAlpha; g.globalAlpha = a * 0.42; for (let i = 0; i < 5; i++) draw(0.3 + rnd() * 0.3, (rnd() - 0.5) * st.w * k * 0.9, (rnd() - 0.5) * st.w * k * 0.9); g.globalAlpha = a;   // crayon: waxy strands
}
function penLine(g, text, x, y, k, st, rnd) {
  let turn = rnd() * 6;
  for (const ch of text) {
    if (ch === ' ') { x += 6.6 * st.wide * k * (0.9 + rnd() * 0.25); continue; }
    const q = glyph(ch), size = 1 + (rnd() - 0.5) * st.vary, lift = Math.sin((turn += 0.45)) * st.base + (rnd() - 0.5) * st.base * 0.5, lean = st.slant + (rnd() - 0.5) * st.vary * 0.5;
    for (const s of q.s) inkStroke(g, s.map((a) => { const X = a[0] * size * st.wide + (rnd() - 0.5) * st.jit, Y = a[1] * size + lift + (rnd() - 0.5) * st.jit, o = [x + (X + Y * lean) * k, y - Y * k, 0]; if (a.c) o.c = true; return o; }), k, st, rnd);
    x += (q.w * st.wide + st.gap) * k * (1 + (rnd() - 0.5) * st.vary * 0.6);
  }
}
/** Pen on skin, drawn into the canvas that sits on the 3D palm. wash 0..1 = rain is taking it away. */
export function drawGoal(canvas, text, { hand = 'muskin', shake = 0, wash = 0, ink, tilt = -4 } = {}) {
  const g = canvas.getContext('2d'), W = canvas.width, H = canvas.height; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
  if (!text || wash >= 1) return canvas;
  const st = handOf({ hand, shake, ink }), words = tidy(text).split(/\s+/), LH = 27; let best = null;
  for (let w = penWidth(words.reduce((a, b) => (penWidth(b, 1, st) > penWidth(a, 1, st) ? b : a)), 1, st); ; w *= 1.12) {          // try line widths, keep the one with the largest letters
    const lines = penWrap(text, w + 0.01, 1, st), wide = Math.max(...lines.map((l) => penWidth(l, 1, st))), k = Math.min((W * 0.84) / wide, (H * 0.84) / (lines.length * LH), W / 95);
    if (!best || k > best.k) best = { k, lines }; if (lines.length <= String(text).split('\n').length) break;
  }
  const { k, lines } = best, rnd = dice(text), top = H / 2 - (lines.length * LH * k) / 2 + 20.5 * k;
  g.save(); g.translate(W / 2, H / 2); g.rotate((tilt * Math.PI) / 180); g.translate(-W / 2, -H / 2); g.fillStyle = st.ink;
  for (const [a, w, dy] of wash ? [[0.3 * (1 - wash), 2.6, 3], [0.24 * (1 - wash), 3.4, 7], [0.6 * (1 - wash) ** 2, 1, 0]] : [[0.13, 2.1, 0], [0.84, 1, 0]]) {   // first the ink that crept into the skin, then the line
    const r = dice(text); g.globalAlpha = a; lines.forEach((l, i) => penLine(g, l, (W - penWidth(l, k, st)) / 2 + (r() - 0.5) * 5 * k, top + i * LH * k + dy * k * (wash || 0), k, { ...st, w: st.w * w }, r));
  }
  g.restore(); g.globalCompositeOperation = 'destination-out'; g.lineCap = 'round';                                                  // skin lines and pores break the ink
  for (let i = 0; i < 46; i++) { const x = rnd() * W, y = rnd() * H, a = 0.5 + rnd() * 0.5, l = (6 + rnd() * 16) * k; g.globalAlpha = 0.2 + rnd() * 0.35; g.lineWidth = (0.16 + rnd() * 0.22) * k; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l * a, y + l * 0.2, x + l * a * 1.6, y + l * (rnd() - 0.3)); g.stroke(); }
  for (let i = 0; i < 420; i++) { g.globalAlpha = 0.15 + rnd() * 0.4; g.beginPath(); g.arc(rnd() * W, rnd() * H, (0.08 + rnd() * 0.2) * k, 0, 7); g.fill(); }
  g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; return canvas;
}
function drawLetter(canvas, { title, body, hand }, width) {
  const st = handOf({ hand }), ratio = Math.min(2, globalThis.devicePixelRatio || 1), k = (st.wax ? 1.12 : 0.86) * clamp(width / 460, 0.88, 1.08), LH = 31 * k;
  const head = title ? penWrap(title, width / 1.25, k * 1.25, st) : [], lines = penWrap(body, width - 6 * k, k, st), rnd = dice(title + body);
  const h0 = head.length ? head.length * LH * 1.2 + LH * 0.7 : 0, height = Math.ceil(h0 + lines.length * LH + 14 * k);
  canvas.width = Math.round(width * ratio); canvas.height = Math.round(height * ratio); canvas.style.width = width + 'px'; canvas.style.height = height + 'px';
  const g = canvas.getContext('2d'); g.scale(ratio, ratio); g.fillStyle = st.ink; g.globalAlpha = 0.9;
  head.forEach((l, i) => penLine(g, l, 2, 25 * k * 1.25 + i * LH * 1.2, k * 1.25, st, rnd));
  if (head.length) { g.globalAlpha = 0.75; const y = 25 * k * 1.25 + (head.length - 1) * LH * 1.2 + 6 * k, w = penWidth(head.at(-1), k * 1.25, st); inkStroke(g, [[1, y, 0], [w * 0.5, y + 1.6 * k, 0], [w + 4 * k, y - 0.6 * k, 0]], k, st, rnd); g.globalAlpha = 0.9; }
  lines.forEach((l, i) => penLine(g, l, 2 + rnd() * 3 * k, h0 + 24 * k + i * LH + (rnd() - 0.5) * 1.5 * k, k, st, rnd));
}

// ---------------------------------------------------------------- logo: numerals cut like an old dial, under a piece of its minute ring
const FIG = {   // r: ribbons [x, y, width], b: ball ends [x, y, r], p: polygons. Height 100.
  2: { w: 62, r: [[[9, 73, 3], [13, 89, 4], [29, 98.4, 5], [45, 90, 11], [49.5, 73, 14.5], [41, 53, 11.5], [25, 31, 6], [7, 6, 2.6]], [[4, 3, 2], [15, 7.4, 8.5], [33, 5.4, 12.4], [47, 6.4, 9.5], [54, 14, 5], [57, 29, 1.8]]], b: [[15.4, 72, 8]] },
  1: { w: 47, r: [[[25, 0, 30], [25, 2.6, 19], [25, 8, 14.6], [25, 50, 14.4], [25, 98, 14.4]], [[4, 80, 1.8], [14, 84.5, 3.4], [22, 96, 7]], [[7, 1.3, 2.6], [43, 1.3, 2.6]]] },
  5: { w: 60, r: [[[13, 98, 2.8], [12, 74, 2.8], [10.6, 51, 2.8]], [[12, 97, 2.4], [22, 92.4, 8.5], [36, 92.4, 11.4], [47, 97, 6], [51, 103, 1.6]], [[10.6, 51, 2.6], [23, 61.5, 4.2], [39, 57, 10], [48.5, 33, 15], [41, 10, 10.5], [25, 1, 4.6], [10.5, 8, 3.2], [6.4, 21, 2.8]]], b: [[12.6, 22, 8]] },
  ':': { w: 27, b: [[12, 12, 7.6], [12, 56, 7.6]] },
  A: { w: 84, r: [[[11, 0, 3.4], [34, 97, 3.4]], [[19, 33, 3], [52, 33, 3]], [[1, 1.5, 3], [22, 1.5, 3]], [[52, 1.5, 3], [84, 1.5, 3]]], p: [[[30, 101], [38, 101], [76, 0], [60, 0]]] },
  M: { w: 104, r: [[[14, 0, 3.6], [14, 100, 3.6]], [[50, 3, 3.4], [82, 98, 3.4]], [[87, 0, 15], [87, 100, 15]], [[3, 1.5, 3], [25, 1.5, 3]], [[71, 1.5, 3], [104, 1.5, 3]], [[3, 98.5, 3], [24, 98.5, 3]], [[82, 98.5, 3], [104, 98.5, 3]]], p: [[[12, 100], [28, 100], [55, 14], [49, 0]]] },
};
const r1 = (v) => Math.round(v * 10) / 10;
function figure(ch, x, y, s, inline) {
  const f = FIG[ch]; let d = ''; const add = (poly) => { d += 'M' + poly.map((p) => `${r1(x + p[0] * s)} ${r1(y - p[1] * s)}`).join('L') + 'Z'; };
  for (const p of f.r || []) {
    const q = curve(p, 9); add(ribbon(q)); if (!inline) continue;
    let run = []; for (const a of [...q, [0, 0, 0]]) { if (a[2] > 9.2 && a[2] < 17) run.push([a[0], a[1], Math.min(2.2, (a[2] - 9.2) * 0.62)]); else { if (run.length > 5) add(ribbon(run).reverse()); run = []; } }      // the engraver's inner line
  }
  for (const p of f.p || []) add(p);
  for (const [cx, cy, r] of f.b || []) add(Array.from({ length: 28 }, (_, i) => [cx + r * Math.cos((-i * Math.PI) / 14), cy + r * Math.sin((-i * Math.PI) / 14)]));
  return [d, x + f.w * s];
}
export function logoSVG() {
  const at = (deg, r) => { const a = (deg * Math.PI) / 180; return [r1(300 + r * Math.sin(a)), r1(496 - r * Math.cos(a))]; }, arc = (r, w) => `<path d="M${at(-31, r)}A${r} ${r} 0 0 1 ${at(31, r)}" stroke-width="${w}"/>`;
  let ring = arc(468, 1.5) + arc(455, 1);
  for (let deg = -27; deg < 30; deg += 6) ring += `<path d="M${at(deg, 468)}L${at(deg, 455)}" stroke-width="${Math.abs(deg) === 15 ? 4 : 1.4}"/>`;
  for (const [deg, n] of [[-15, 2], [15, 3]]) {                                                   // II and III: the hand never gets past the space between them
    const [x, y] = at(deg, 432); let s = ''; for (let i = 0; i < n; i++) s += `<rect x="${(i - (n - 1) / 2) * 10 - 2.4}" y="-13" width="4.8" height="26"/>`;
    const w = n * 10 + 3; ring += `<g transform="translate(${x} ${y}) rotate(${deg})" class="hour">${s}<rect x="${-w / 2}" y="-14.4" width="${w}" height="1.5"/><rect x="${-w / 2}" y="12.9" width="${w}" height="1.5"/></g>`;
  }
  let x = 135, d = '', p; for (const c of '2:15') { [p, x] = figure(c, x, 226, 1.18, true); d += p; }
  x += 10; const x0 = x; for (const c of 'AM') { [p, x] = figure(c, x, 157, 0.47, false); d += p; x += 4; }
  const rule = `<path d="M${r1(x0)} 170H${r1(x - 4)}M${r1(x0 + 9)} 175.5H${r1(x - 13)}"/>`;
  return `<svg viewBox="0 0 600 240" aria-hidden="true" focusable="false"><defs><linearGradient id="u-dial" gradientUnits="userSpaceOnUse" x1="58" x2="542" y1="0" y2="0"><stop offset="0" stop-color="#b08d57" stop-opacity="0"/><stop offset=".28" stop-color="#b08d57"/><stop offset=".72" stop-color="#b08d57"/><stop offset="1" stop-color="#b08d57" stop-opacity="0"/></linearGradient></defs><g class="dial" stroke="url(#u-dial)">${ring}</g><path class="fig" d="${d}"/><g class="rule">${rule}</g></svg>`;
}

// ---------------------------------------------------------------- watch digits: seven segments, our own drawing
const SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg', ' ': '', '-': 'g' };
const BAR = (() => {
  const A = [6, 6], B = [44, 6], C = [44, 48], D = [6, 48], E = [6, 90], F = [44, 90], t = 5, g = 1.3;
  const bar = ([x, y], [X, Y]) => { const l = Math.hypot(X - x, Y - y), u = (X - x) / l, v = (Y - y) / l, at = (s, o) => `${r1(x + u * s - v * o)},${r1(y + v * s + u * o)}`; return [at(g, 0), at(g + t, t), at(l - g - t, t), at(l - g, 0), at(l - g - t, -t), at(g + t, -t)].join(' '); };
  return { a: bar(A, B), b: bar(B, C), c: bar(C, F), d: bar(E, F), e: bar(D, E), f: bar(A, D), g: bar(D, C) };
})();
const SIDE = { A: 'M0 12V4L4 0L8 4V12M0 7.5H8', P: 'M0 12V0H6L8 2V5L6 7H0', M: 'M12 12V0L16.5 5L21 0V12' };

const ART = {
  ear: '<svg viewBox="0 0 72 60" aria-hidden="true"><path d="M11 37C6 6 66 6 61 37M15 35C12 13 60 13 57 35"/><path d="M12 33c-6 1-8 5-8 10s2 9 8 10l4 0V33zM60 33c6 1 8 5 8 10s-2 9-8 10l-4 0V33z"/><path class="thin" d="M7 38h6M6 41h7M6 44h7M6 47h7M8 50h5M59 38h6M59 41h7M59 44h7M59 47h7M59 50h5"/></svg>',
  chaabi: '<svg viewBox="0 0 30 66" aria-hidden="true"><path fill-rule="evenodd" d="M15 1a13 13 0 0 1 4 25.3V30h3v3h-4.5V60l-2.5 5-2.5-5V33H8v-3h3v-3.7A13 13 0 0 1 15 1zm0 5.5a7.5 7.5 0 1 0 0 15 7.5 7.5 0 0 0 0-15z"/><path d="M17 44h9v4h-4v2h3v5h-8z"/></svg>',
  turn: '<svg viewBox="0 0 90 70" aria-hidden="true"><rect x="8" y="6" width="30" height="54" rx="4"/><path d="M20 11h6"/><path class="thin" d="M48 14c14 2 24 10 27 24M75 38l-6-6M75 38l5-7"/></svg>',
};

// ---------------------------------------------------------------- small helpers
function h(sel, attrs, ...kids) {
  const [tag, ...cls] = sel.split('.'), e = document.createElement(tag || 'div'); if (cls.length) e.className = cls.join(' ');
  for (const k in attrs) { const v = attrs[k]; if (v == null || v === false) continue; if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'html') e.innerHTML = v; else e.setAttribute(k, v === true ? '' : v); }
  e.append(...kids.flat().filter((x) => x != null && x !== false && x !== '')); return e;
}
/** Timers that stand still while the game is paused, so subtitles and voice stay together. */
function makeTimers() {
  const all = new Set(); let held = false; const arm = (t) => { t.at = performance.now(); t.id = setTimeout(() => { all.delete(t); t.fn(); }, t.left); };
  return {
    after(sec, fn) { const t = { left: Math.max(0, sec * 1000), fn }; all.add(t); if (!held) arm(t); return () => { clearTimeout(t.id); all.delete(t); }; },
    hold(on) { if (on === held) return; held = on; for (const t of all) if (on) { clearTimeout(t.id); t.left = Math.max(0, t.left - (performance.now() - t.at)); } else arm(t); },
    clear() { for (const t of all) clearTimeout(t.id); all.clear(); },
  };
}

const ROWS = {
  aaram: [['scareVol', 'vol'], ['flash', 'onoff'], ['shake', 'vol'], ['bob', 'onoff'], ['diff', 'pick', [['kahani', WORDS.diff.kahani[0]], ['darr', WORDS.diff.darr[0]], ['215', WORDS.diff[215][0]]]]],
  dekhna: [['subs', 'pick', WORDS.set.sizes.map((t, i) => [i, t])], ['plate', 'yesno'], ['bright', 'range', [0.5, 2, 0.05]], ['colorblind', 'yesno']],
  haath: [['sens', 'range', [0.2, 3, 0.1]], ['invert', 'yesno'], ['toggle', 'yesno'], ['left', 'yesno'], ['touch', 'open'], ['keys', 'keys']],
  speed: [['fps', 'pick', [[30, '30'], [60, '60']]], ['quality', 'pick', ['auto', 0, 1, 2, 3].map((v, i) => [v, WORDS.set.levels[i]])]],
  awaaz: [['voiceVol', 'vol'], ['sfxVol', 'vol'], ['musicVol', 'vol']],
};

// ================================================================ createUI
export function createUI(ctx = {}, { root } = {}) {
  const S = ctx.settings || createSettings(), W = WORDS, emit = (ev, data) => ctx.emit?.(ev, data);
  root ||= document.body.appendChild(document.createElement('div'));
  root.classList.add('ui'); root.lang = 'hi-Latn'; root.dataset.nav = 'none';
  const coarse = matchMedia('(hover: none) and (pointer: coarse)');
  const isTouch = () => (ctx.input?.mode ? ctx.input.mode === 'touch' : ctx.q?.phone ?? coarse.matches);
  const timers = makeTimers(), offs = [], listen = (t, ev, fn, o) => { t.addEventListener(ev, fn, o); offs.push(() => t.removeEventListener(ev, fn, o)); };
  const st = { fade: 0, bars: false, load: false, clock: null, grab: null, goal: null, hints: 0, noteHints: 0 };
  const kbd = (a) => h('kbd', { 'data-a': a }, keyName(keyMap(S)[a]));

  // ---------------- things that live on the game picture
  const dot = h('i.u-dot'), live = h('p.sr', { 'aria-live': 'polite', 'aria-atomic': 'true' });
  const prompt = { key: kbd('use'), word: h('span'), small: h('small', {}, W.play.hold), bar: h('i.fill') }; prompt.el = h('div.u-prompt', {}, prompt.key, prompt.word, prompt.small, h('i.track', {}, prompt.bar));
  const teeth = Array.from({ length: 10 }, (_, i) => `<g transform="rotate(${i * 36})"><path class="tooth" d="M-7 -97Q0 -92 7 -97L1.5 -64Q0 -60 -1.5 -64Z"/></g>`).join('');
  const grab = { ring: h('div.ring', { html: `<svg viewBox="-100 -100 200 200" aria-hidden="true"><circle r="96"/>${teeth}</svg>` }), key: h('kbd'), how: h('small') };
  grab.el = h('div.u-grab', {}, h('div.eye', {}, grab.ring, h('i.aim'), grab.key), h('p', {}, h('b', {}, W.play.free), grab.how));
  const letters = (text) => [...text].map((c, i) => h('span', { style: `--i:${i};--n:${(i * 7) % 5}` }, c === ' ' ? '\u00a0' : c));
  const answer = h('div.u-answer', { 'aria-label': W.play.answer }, kbd('answer'), h('b', { 'aria-hidden': 'true' }, letters(W.play.answer)));
  const sub = { who: h('b'), text: h('span') }; sub.el = h('div.u-sub', { 'aria-hidden': 'true' }, sub.who, sub.text);
  const goalText = h('p.u-goal', { 'aria-hidden': 'true' }), fadeEl = h('div.u-fade'), clockEl = h('div.u-clock', { role: 'img' }), note = h('p.u-notice', { role: 'status' });
  const cardEl = h('div.u-card', { 'aria-hidden': 'true' }, h('p.big'), h('i'), h('p.small'));
  const load = { say: h('p.say', {}, h('span'), h('span')), bar: h('i') }; load.el = h('div.u-load', { role: 'progressbar', 'aria-valuemin': 0, 'aria-valuemax': 100 }, load.say, h('div.line', {}, load.bar));
  root.append(h('div.u-bars'), dot, prompt.el, grab.el, answer, goalText, fadeEl, clockEl, cardEl, note, sub.el, load.el, live, h('div.u-turn', {}, h('div', { html: ART.turn }), h('p', {}, W.turn[0]), h('p.help', {}, W.turn[1])));
  // On a phone these three words are the buttons: touching them sends 'tap' {a, down}.
  for (const [el, a] of [[prompt.el, 'use'], [answer, 'answer'], [grab.el, 'use']]) { el.addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse' && !isTouch()) return; e.preventDefault(); emit('tap', { a, down: true }); }); for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) el.addEventListener(ev, () => emit('tap', { a, down: false })); }

  // ---------------- open menus: the top one owns the keys, the ones below are inert
  const stack = [], items = (el) => [...el.querySelectorAll('button:not([tabindex="-1"]):not([disabled]),input')].filter((e) => e.offsetParent);
  function layer(cls, o) { const el = h('div.lay.' + cls, { role: 'dialog', 'aria-modal': 'true', 'aria-label': o.label }); root.append(el); return { mouse: true, ...o, el }; }
  function show(L, first) {
    stack.at(-1)?.el.setAttribute('inert', ''); L.from = document.activeElement; const had = stack.some((x) => x.mouse); stack.push(L); void L.el.offsetWidth; L.el.classList.add('on');
    if (L.mouse && !had) ctx.input?.unlock?.(); sync(); emit('modal', { open: true, name: L.name });
    (first || items(L.el)[0])?.focus({ preventScroll: true });
  }
  function hide(L, sec = 0.3) {
    const i = stack.indexOf(L); if (i < 0) return; const top = i === stack.length - 1; stack.splice(i, 1);
    L.el.style.transitionDuration = sec + 's'; L.el.classList.remove('on'); L.el.setAttribute('inert', ''); setTimeout(() => L.el.remove(), sec * 1000 + 60);
    const under = stack.at(-1); if (under && top) { under.el.removeAttribute('inert'); (under.el.contains(L.from) ? L.from : items(under.el)[0])?.focus({ preventScroll: true }); } else if (!under) document.activeElement?.blur?.();
    if (L.mouse && !stack.some((x) => x.mouse)) ctx.input?.lock?.(); sync(); emit('modal', { open: stack.length > 0, name: L.name });
  }
  function sync() {
    const free = !stack.length && !st.bars && st.fade < 0.6 && !st.load && !st.clock;
    dot.classList.toggle('on', free && !st.grab && ctx.player?.locked !== 'all'); root.classList.toggle('no-hud', !free && !st.grab); root.toggleAttribute('data-bars', st.bars);
    root.dataset.modal = stack.length ? (stack.every((x) => x.name === 'read') ? 'read' : 'menu') : '';
    timers.hold(document.hidden || stack.some((x) => x.name === 'pause' || x.name === 'notes'));
  }
  function look() { root.toggleAttribute('data-touch', !!isTouch()); root.dataset.subs = S.get('subs'); root.toggleAttribute('data-plate', S.get('plate')); root.toggleAttribute('data-cb', S.get('colorblind')); }
  function repaintKeys() { const m = keyMap(S); for (const k of root.querySelectorAll('kbd[data-a]')) k.textContent = keyName(m[k.dataset.a]); }

  // ---------------- keyboard: arrows, Enter, Esc
  // only lists scroll. scrollIntoView would also push the whole picture up by the height of the hidden film bar
  function focus(el) { if (!el) return; el.focus({ preventScroll: true }); for (let p = el.parentElement; p && p !== root; p = p.parentElement) if (p.scrollHeight > p.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(p).overflowY)) { const a = el.getBoundingClientRect(), b = p.getBoundingClientRect(); if (a.top < b.top) p.scrollTop -= b.top - a.top + 8; else if (a.bottom > b.bottom) p.scrollTop += a.bottom - b.bottom + 8; break; } }
  root.addEventListener('scroll', () => { root.scrollTop = root.scrollLeft = 0; });
  function move(L, d) {
    const cols = L.cols?.() || [items(L.el)], a = document.activeElement, col = cols.find((c) => c.includes(a)) || cols[0], i = col.indexOf(a) + d;
    if (cols.length > 1) { if (i < 0 && col !== cols[0]) return focus(L.home()); return focus(col[clamp(i, 0, col.length - 1)]); }
    focus(col[(i + col.length) % col.length]);
  }
  function side(L, d, e) {
    const a = document.activeElement; if (a?.type === 'range') return; e.preventDefault();
    if (a?.getAttribute('role') === 'radio') { const all = [...a.parentNode.children], n = all[clamp(all.indexOf(a) + d, 0, all.length - 1)]; if (n !== a) { n.click(); n.focus({ preventScroll: true }); } return; }
    if (!L.cols) return move(L, d); const [one, two] = L.cols(); if (d > 0 && one.includes(a)) focus(two[0]); else if (d < 0 && two.includes(a)) focus(L.home());
  }
  listen(window, 'keydown', (e) => {
    root.dataset.nav = 'key'; const L = stack.at(-1); if (!L) return; e.stopImmediatePropagation();          // the game must not hear keys meant for a menu
    if (L.capture) { e.preventDefault(); if (!e.repeat) L.capture(e.code); return; }
    if (e.key === 'Escape') { e.preventDefault(); if (!e.repeat) L.back?.(); } else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); const d = e.key === 'ArrowDown' ? 1 : -1; if (L.arrow) L.arrow(d); else move(L, d); } else if (e.key === 'ArrowLeft') side(L, -1, e);
    else if (e.key === 'ArrowRight') side(L, 1, e); else if (e.key === 'PageDown' || e.key === 'PageUp') { if (L.page) { e.preventDefault(); L.page(e.key === 'PageDown' ? 1 : -1); } } else if ((e.key === 'Enter' || e.key === ' ') && (e.repeat || !L.el.contains(document.activeElement))) { e.preventDefault(); if (!e.repeat) L.key?.(e); } else if (!e.repeat) L.key?.(e);
  }, true);
  for (const ev of ['pointerdown', 'pointermove']) listen(window, ev, (e) => { const n = e.pointerType === 'touch' ? 'touch' : 'mouse'; if (root.dataset.nav !== n && (ev === 'pointerdown' || e.movementX || e.movementY)) root.dataset.nav = n; }, { passive: true, capture: true });
  let over = null; listen(root, 'pointerover', (e) => { const b = e.target.closest?.('button'); if (b && b !== over && e.pointerType === 'mouse') emit('ui', { do: 'move' }); over = b; }); listen(root, 'focusin', () => root.dataset.nav === 'key' && emit('ui', { do: 'move' })); listen(root, 'click', (e) => e.target.closest?.('button') && emit('ui', { do: 'pick' }), true);
  listen(document, 'visibilitychange', sync); listen(coarse, 'change', look);
  offs.push(S.on ? S.on((e) => { look(); if (e.key === 'keys') repaintKeys(); }) : ctx.on?.('settings', () => { look(); repaintKeys(); }) || (() => {}));

  const word = (text, fn, id) => h('button.w', { type: 'button', 'data-do': id, onclick: fn }, h('span', {}, text));
  /** Small engraved question card. */
  function ask(text, yes, no) {
    return new Promise((done) => {
      const L = layer('u-ask', { name: 'ask', label: text }), end = (v) => { hide(L, 0.2); done(v); }; L.back = () => end(false);
      const n = word(no, () => end(false), 'no'); L.el.append(h('div.plate', {}, h('p', {}, text), h('div.two', {}, word(yes, () => end(true), 'yes'), n))); show(L, n);
    });
  }

  // ---------------- title
  function gate() {
    return new Promise((done) => {
      const L = layer('u-gate', { name: 'gate', label: W.gate.ear }), sw = h('button.switch', { type: 'button', role: 'switch', 'data-do': 'flash', onclick: () => { S.set('flash', !S.get('flash')); paint(); } }, h('i'), h('span', {}, W.gate.flash)), paint = () => sw.setAttribute('aria-checked', String(!S.get('flash')));
      const go = word(W.gate.go, () => { S.set('seen', true); hide(L, 1.8); done(); }, 'go'); paint();
      L.el.append(h('div.in', {}, h('div.ear', { html: ART.ear }), h('h2', {}, W.gate.ear), h('p.help', {}, W.gate.ear2), h('hr'), h('p', {}, W.gate.warn), sw, go)); show(L, go);
    });
  }
  function difficulty(hasSave) {
    return new Promise((done) => {
      const L = layer('u-diff', { name: 'diff', label: W.diff.ask }), end = (v) => { hide(L, 0.3); done(v); }; L.back = () => end(null); let first;
      const rows = ['kahani', 'darr', '215'].map((d) => { const b = h('button.line', { type: 'button', 'data-do': d, onclick: () => end(d) }, h('b', {}, W.diff[d][0]), h('span', {}, W.diff[d][1])); if (d === S.get('diff')) first = b; return b; });
      L.el.append(h('div.plate', {}, h('h2', {}, W.diff.ask), rows, hasSave && h('p.help', {}, W.diff.over), word(W.diff.back, L.back, 'back'))); show(L, first);
    });
  }
  function sceneList(chapters) {
    return new Promise((done) => {
      const L = layer('u-scenes', { name: 'scenes', label: W.title.scenes }), end = (v) => { hide(L, 0.3); done(v); }; L.back = () => end(null);
      L.el.append(h('div.plate', {}, h('h2', {}, W.title.scenes), h('p.help', {}, W.title.test), h('div.list', {}, chapters.map((c, i) => { const o = typeof c === 'string' ? { id: c, title: c } : c; return h('button.dots', { type: 'button', 'data-id': o.id, onclick: () => end(o.id) }, h('span', {}, o.title || o.id), h('i'), h('span', {}, String(o.n ?? i + 1))); })), word(W.diff.back, L.back, 'back'))); show(L);
    });
  }
  let fakeTitle = null;
  /** → {do:'new'|'continue'|'chapter', id, diff}. fake:true is the false menu of loop 7: same picture, three times "Baith jao", ended by breakTitle(). */
  async function title({ hasSave = false, chapters = [], fake = false } = {}) {
    if (!fake && !S.get('seen')) await gate();
    return new Promise((done) => {
      const L = layer('u-title', { name: 'title', label: '2:15 AM' }), end = (r, sec = 0.9) => { hide(L, sec); done(r); }; let first;
      const list = fake ? [0, 1, 2].map((i) => word(W.title.fake, () => {}, 'fake' + i)) : [
        word(W.title.new, async () => { const d = await difficulty(hasSave); if (d) { S.set('diff', d); end({ do: 'new', diff: d }); } }, 'new'),
        hasSave && word(W.title.continue, () => end({ do: 'continue', diff: S.get('diff') }), 'continue'), word(W.title.settings, () => openSettings(), 'settings')].filter(Boolean);
      first = !fake && hasSave ? list[1] : list[0];
      L.el.append(h('h1.logo', { 'aria-label': '2:15 AM', html: logoSVG() }), h('nav.words', {}, list), !fake && chapters.length && h('button.corner', { type: 'button', 'data-do': 'scenes', onclick: async () => { const id = await sceneList(chapters); if (id != null) end({ do: 'chapter', id, diff: S.get('diff') }); } }, W.title.scenes));
      if (fake) fakeTitle = () => { fakeTitle = null; L.el.classList.add('broken'); timers.after(1.5, () => end({ do: 'broken' }, 0.2)); }; show(L, first);
    });
  }

  // ---------------- pause
  let pausing = null;
  function pause() {
    if (pausing) return pausing.promise; let done; const promise = new Promise((r) => (done = r)), L = layer('u-pause', { name: 'pause', label: W.pause.head });
    const end = (what) => { if (!pausing) return; pausing = null; while (stack.length && stack.at(-1) !== L) hide(stack.at(-1), 0); hide(L, 0.22); emit(what); done(what); }; L.back = () => end('resume');
    L.el.append(h('div.plate', {}, h('h2', {}, W.pause.head), word(W.pause.back, () => end('resume'), 'back'), word(W.pause.settings, () => openSettings(), 'settings'), word(W.pause.notes, () => openNotes(), 'notes'), word(W.pause.again, () => end('restart'), 'again'),
      word(W.pause.menu, async () => { if (await ask(W.pause.ask, W.pause.yes, W.pause.no)) end('menu'); }, 'menu')));
    pausing = { promise, end }; emit('pause'); show(L); return promise;
  }

  // ---------------- settings
  function openSettings(start = 'aaram') {
    return new Promise((done) => {
      const L = layer('sheet.u-settings', { name: 'settings', label: W.set.head }), pane = h('div.pane'), T = W.set; let paints = [], tab = '';
      const names = Object.keys(ROWS), tabs = names.map((g) => h('button.tab', { type: 'button', 'data-tab': g, onclick: () => open(g), onfocus: () => root.dataset.nav === 'key' && open(g) }, h('span', {}, T.groups[g])));
      const paint = () => paints.forEach((f) => f()), stop = S.on ? S.on(paint) : () => {}; const close = () => { stop(); hide(L, 0.22); done(); };
      const pick = (k, opts, label) => {
        const g = h('div.pick', { role: 'radiogroup', 'aria-label': label, 'data-k': k }, opts.map(([v, t]) => { const b = h('button', { type: 'button', role: 'radio', 'data-v': String(v), onclick: () => { S.set(k, v); paint(); } }, h('span', {}, t)); paints.push(() => { const on = S.get(k) === v; b.setAttribute('aria-checked', String(on)); b.tabIndex = on ? 0 : -1; }); return b; })); return g;
      };
      const range = (k, [lo, hi, step], label, text) => {
        const out = h('output'), inp = h('input', { type: 'range', min: lo, max: hi, step, 'aria-label': label, 'data-k': k, oninput: () => { S.set(k, +inp.value); paint(); } });
        paints.push(() => { const v = S.get(k); inp.value = v; inp.style.setProperty('--p', ((v - lo) / (hi - lo)) * 100 + '%'); out.textContent = text(v); inp.setAttribute('aria-valuetext', text(v)); }); return [inp, out];
      };
      const keyRow = (a) => { const b = h('button.dots.key', { type: 'button', 'data-key': a, onclick: () => hear(a, b) }, h('span', {}, W.actions[a]), h('i'), h('kbd')); paints.push(() => { if (!b.classList.contains('ask')) b.lastChild.textContent = keyName(keyMap(S)[a]); }); return b; };
      // Wait for the next key, mouse button or wheel; ask before taking a key away from another action.
      function hear(a, b) {
        b.classList.add('ask'); b.lastChild.textContent = T.press; live.textContent = T.press;
        const stopHear = () => { L.capture = null; removeEventListener('pointerdown', mouse, true); removeEventListener('wheel', wheel, true); b.classList.remove('ask'); paint(); };
        const take = async (code) => {
          if (code === 'Escape') return stopHear(); if (!allowedKey(code)) return notice(T.bad, 2.6);
          stopHear(); const r = remap(S.get('keys'), a, code); if (r.done) S.set('keys', r.keys);
          else if (await ask(T.clash(keyName(code), W.actions[r.clash], keyName(keyMap(S)[a])), T.swap, T.keep)) S.set('keys', remap(S.get('keys'), a, code, true).keys); paint(); focus(b);
        };
        const eat = (e) => { e.preventDefault(); e.stopImmediatePropagation(); }, mouse = (e) => { eat(e); for (const ev of ['click', 'contextmenu', 'auxclick']) addEventListener(ev, eat, { capture: true, once: true }); setTimeout(() => ['click', 'contextmenu', 'auxclick'].forEach((ev) => removeEventListener(ev, eat, true)), 350); take('Mouse' + e.button); };
        const wheel = (e) => { eat(e); take(e.deltaY < 0 ? 'WheelUp' : 'WheelDown'); }; L.capture = take; addEventListener('pointerdown', mouse, true); addEventListener('wheel', wheel, { capture: true, passive: false });
      }
      const pct = (v) => String(Math.round(v * 100)), row = ([k, type, opt]) => {
        const [label, help, act] = T[k]; let ctl, below = null;
        if (type === 'vol') ctl = range(k, [0, 1, 0.05], label, pct); else if (type === 'range') ctl = range(k, opt, label, (v) => v.toFixed(1)); else if (type === 'pick') ctl = pick(k, opt, label);
        else if (type === 'onoff') ctl = pick(k, [[true, T.on], [false, T.off]], label); else if (type === 'yesno') ctl = pick(k, [[true, T.yes], [false, T.no]], label);
        else if (type === 'open') ctl = h('button.act', { type: 'button', 'data-k': k, 'data-do': 'touchedit', onclick: () => emit('touchedit') }, act);
        else if (type === 'keys') return h('div.row.keys', { 'data-k': k }, h('div.lab', {}, h('span', {}, label), h('small', {}, help)), h('div.list', {}, Object.keys(W.actions).map(keyRow)));
        if (k === 'scareVol') ctl.unshift(h('button.act', { type: 'button', 'data-do': 'suno', onclick: () => emit('suno', { vol: S.get('scareVol') }) }, T.suno));
        if (k === 'subs') { below = h('p.sample', {}, h('b', { style: `color:${WHO[T.sample[0]][1]}` }, WHO[T.sample[0]][0]), h('span', {}, T.sample[1])); }
        if (k === 'bright') { const m = [6, 17, 46].map((v) => { const e = h('span', { html: ART.chaabi }); paints.push(() => { const s = Math.round(255 * Math.pow(Math.pow(v / 255, 2.2) * S.get('bright'), 1 / 2.2)); e.style.color = `rgb(${s},${s},${s})`; }); return e; }); below = h('div.marks', { 'aria-hidden': 'true' }, m); }
        return h('div.row', {}, h('div.lab', {}, h('span', {}, label), help && h('small', {}, help)), h('div.ctl', {}, ctl), below);
      };
      function open(g) { if (g === tab) return; tab = g; paints = []; pane.replaceChildren(...ROWS[g].map(row)); pane.scrollTop = 0; tabs.forEach((b, i) => b.setAttribute('aria-current', String(names[i] === g))); pane.dataset.pane = g; paint(); }
      const index = h('nav.index', {}, h('h2', {}, T.head), tabs, h('i.gap'), h('button.tab.minor', { type: 'button', 'data-do': 'reset', onclick: async () => { if (await ask(T.resetAsk, T.resetYes, T.resetNo)) { S.reset(); paint(); } } }, h('span', {}, T.reset)), h('button.tab', { type: 'button', 'data-do': 'back', onclick: close }, h('span', {}, T.back)));
      L.back = close; L.cols = () => [items(index), items(pane)]; L.home = () => tabs[names.indexOf(tab)]; L.page = (d) => { const n = names[clamp(names.indexOf(tab) + d, 0, names.length - 1)]; open(n); focus(items(pane)[0]); };
      L.el.append(h('div.in', {}, index, pane)); open(names.includes(start) ? start : 'aaram'); show(L, tabs[names.indexOf(tab)]);
    });
  }

  // ---------------- paper: letters, cards, notes
  function paper({ title: head = '', body = '', hand = true }) {
    const can = h('canvas', { 'aria-hidden': 'true' }), box = h('article.paper' + (hand ? '' : '.printed'), { tabindex: '-1' }, can, h('div.type', {}, head && h('h3', {}, head), String(body).split('\n').map((t) => h('p', {}, t || '\u00a0'))));
    const r = dice(head + body), edge = [], n = 26, j = () => r1(r() * r() * 5); for (let i = 0; i < n; i++) edge.push(`${r1((i / n) * 100)}% ${j()}px`); for (let i = 0; i < n; i++) edge.push(`calc(100% - ${j()}px) ${r1((i / n) * 100)}%`); for (let i = n; i > 0; i--) edge.push(`${r1((i / n) * 100)}% calc(100% - ${j()}px)`); for (let i = n; i > 0; i--) edge.push(`${j()}px ${r1((i / n) * 100)}%`);
    if (hand) box.style.clipPath = `polygon(${edge.join(',')})`;
    box.draw = () => { const pen = !!hand && !S.get('plain'); box.classList.toggle('pen', pen); if (!pen || !box.isConnected) return; const c = getComputedStyle(box), w = Math.floor(box.clientWidth - parseFloat(c.paddingLeft) - parseFloat(c.paddingRight)); if (w > 40) drawLetter(can, { title: head, body, hand }, w); };
    return box;
  }
  const plainWord = (redraw) => { const b = h('button.act', { type: 'button', 'data-do': 'plain', onclick: () => { S.set('plain', !S.get('plain')); paint(); redraw(); } }), paint = () => { b.textContent = S.get('plain') ? W.notes.hand : W.notes.plain; }; paint(); return b; };
  /** A letter in the hand. hand: true | 'maa' | 'bachcha' (crayon) = handwriting, false = the Owner's printed card. Resolves when it is put down. */
  function read({ title: head = '', body = '', hand = true } = {}) {
    return new Promise((done) => {
      const L = layer('u-read', { name: 'read', label: head || W.notes.head, mouse: false }), p = paper({ title: head, body, hand }), born = performance.now(); let shut = false;
      const close = () => { if (shut || performance.now() - born < 250) return; shut = true; removeEventListener('resize', p.draw); emit('ui', { do: 'page' }); hide(L, 0.28); setTimeout(done, 300); }, put = h('button.w.put', { type: 'button', 'data-do': 'close', onclick: close }, isTouch() ? null : kbd('use'), h('span', {}, W.notes.close));
      L.back = close; L.key = (e) => { if (e.code === keyMap(S).use) close(); }; L.arrow = (d) => p.scrollBy({ top: d * 90, behavior: 'smooth' });
      L.el.append(h('div.hold', {}, p), h('div.foot', {}, put, hand && plainWord(p.draw))); L.el.addEventListener('click', (e) => { if (!e.target.closest('button') && !(p.contains(e.target) && p.scrollHeight > p.clientHeight + 4)) close(); });
      addEventListener('resize', p.draw); emit('ui', { do: 'page' }); show(L, put); p.draw();
    });
  }
  const noteList = () => (ctx.flags ? (ctx.flags.notes ||= []) : (st.notes ||= []));                         // kept in the saved flags
  function openNotes() {
    return new Promise((done) => {
      const own = !stack.length, L = layer('sheet.u-notes', { name: 'notes', label: W.notes.head }), list = noteList(), pane = h('div.pane'); let p = null, at = -1; const draw = () => p?.draw();
      const close = () => { removeEventListener('resize', draw); hide(L, 0.22); if (own) emit('resume'); done(); }, open = (i) => { if (i === at) return; at = i; tabs.forEach((b, n) => b.setAttribute('aria-current', String(n === i))); p = paper(list[i]); pane.replaceChildren(p); pane.scrollTop = 0; draw(); };
      const tabs = list.map((n, i) => h('button.tab', { type: 'button', 'data-note': n.id, onclick: () => open(i), onfocus: () => root.dataset.nav === 'key' && open(i) }, h('span', {}, n.title || n.id)));
      L.back = close; L.key = (e) => { if (e.code === keyMap(S).notes) close(); }; L.el.append(h('div.in', {}, h('nav.index', {}, h('h2', {}, W.notes.head), h('div.scroll', {}, tabs), h('i.gap'), list.length ? plainWord(draw) : null, h('button.tab', { type: 'button', 'data-do': 'back', onclick: close }, h('span', {}, W.notes.back))), pane));
      if (own) emit('pause'); addEventListener('resize', draw); show(L, tabs.at(-1)); if (list.length) open(list.length - 1); else pane.append(h('p.none', {}, W.notes.none));
    });
  }
  const notes = {
    add(n) { const l = noteList(); if (!n || l.some((x) => x.id === n.id)) return false; l.push({ id: n.id, title: n.title || '', body: n.body || '', hand: n.hand ?? true }); if (st.noteHints++ < 2 && !n.quiet) notice(W.notes.got, 3, { key: 'notes' }); return true; },
    has: (id) => noteList().some((x) => x.id === id), all: () => [...noteList()], open: () => (stack.some((x) => x.name === 'notes') ? null : openNotes()), clear() { noteList().length = 0; },
  };

  // ---------------- subtitles
  let subOff = null, subDone = null;
  function fit(text) {                                                                                 // real width decides how much fits on two lines
    const two = 2.4 * parseFloat(getComputedStyle(sub.text).lineHeight); let parts;
    for (const max of [84, 74, 64, 54, 46, 38, 30]) { parts = splitText(text, max); if (parts.every((p) => { sub.text.textContent = p; return sub.text.offsetHeight < two; })) break; } return parts;
  }
  function endSub() { subOff?.(); subOff = null; const d = subDone; subDone = null; d?.(); }
  /** Shows a line for `sec` seconds (length of the voice). Resolves when it is over or replaced. subtitle(null) clears it. */
  function subtitle(who, text, sec) {
    endSub(); if (!text) { sub.el.classList.remove('on'); return Promise.resolve(); }
    const [name, colour] = who ? WHO[who] || [who[0] + who.slice(1).toLowerCase(), '#bcb1a0'] : ['', '']; sub.who.textContent = name; sub.who.style.color = colour; sub.el.classList.toggle('bare', !name);
    look(); live.textContent = name ? `${name}: ${text}` : text; sub.text.style.width = ''; const parts = fit(text), times = timeText(parts, sec); let i = 0;
    return new Promise((done) => {
      subDone = done; const next = () => {
        if (i >= parts.length) { sub.el.classList.remove('on'); subOff = null; if (subDone === done) subDone = null; return done(); }
        sub.text.style.width = ''; sub.text.textContent = parts[i]; const r = document.createRange(); r.selectNodeContents(sub.text); sub.text.style.width = Math.ceil(r.getBoundingClientRect().width) + 1 + 'px';      // the block is centred on what is really there
        sub.el.classList.remove('on'); void sub.el.offsetWidth; sub.el.classList.add('on'); subOff = timers.after(times[i] + (++i >= parts.length ? 0.3 : 0), next);
      }; next();
    });
  }

  // ---------------- small signs on the picture
  let pText; function setPrompt(text, { hold } = {}) {
    const t = isTouch(), need = hold != null && hold !== false; if (text !== pText || prompt.touch !== t || prompt.need !== need) {
      pText = text; prompt.touch = t; prompt.need = need; look(); prompt.el.classList.toggle('on', !!text); dot.classList.toggle('near', !!text); if (text) { prompt.word.textContent = text; prompt.el.classList.toggle('hold', need); }
    }
    if (need) prompt.bar.style.transform = `scaleX(${typeof hold === 'number' ? clamp(hold) : 0})`;
  }
  /** Every frame. beat: k 0..1 runs up to the heartbeat, press at 1. mash: k = how free he is. got/need (optional) = beats already hit. */
  function setGrab(g) {
    if (!g) { if (st.grab) { st.grab = null; grab.el.classList.remove('on', 'hot'); sync(); } return; }
    const mode = g.mode === 'mash' ? 'mash' : 'beat', k = clamp(g.k || 0);
    if (!st.grab || st.grab.mode !== mode) { st.grab = { mode, hot: null, off: -1 }; look(); grab.el.dataset.mode = mode; grab.key.textContent = isTouch() ? W.play.tap : keyName(keyMap(S).use); grab.how.textContent = W.play[mode]; grab.el.classList.add('on'); grab.teeth ||= [...grab.ring.querySelectorAll('.tooth')]; sync(); }
    if (mode === 'beat') { grab.ring.style.transform = `scale(${1 - 0.61 * k * k})`; grab.ring.style.opacity = 0.35 + 0.65 * k; } else { grab.ring.style.transform = 'scale(.52)'; grab.ring.style.opacity = 1; }
    const hot = mode === 'beat' && k > 0.84; if (hot !== st.grab.hot) { st.grab.hot = hot; grab.el.classList.toggle('hot', hot); }
    const off = mode === 'mash' ? Math.floor(k * 10) : g.need ? Math.floor((10 * (g.got || 0)) / g.need) : 0; if (off !== st.grab.off) { st.grab.off = off; grab.teeth.forEach((t, i) => t.classList.toggle('gone', (i * 3) % 10 < off)); }      // the fingers let go one by one
  }
  const queue = []; let telling = false;
  function notice(text, sec = 3, { key, small } = {}) { return new Promise((done) => { queue.push([text, sec, key, small, done]); if (!telling) tell(); }); }
  function tell() {
    const n = queue.shift(); if (!n) { telling = false; return; } telling = true; const [text, sec, key, small, done] = n;
    note.replaceChildren(...[key && !isTouch() ? kbd(key) : null, h('span', {}, text), small ? h('small', {}, small) : null].filter(Boolean)); void note.offsetWidth; note.classList.add('on'); timers.after(sec, () => { note.classList.remove('on'); done(); timers.after(0.4, tell); });
  }
  /** What is written on the palm. opts: shake 0..1 (trembling hand), hand 'maa' (someone else wrote it), quiet. The 3D palm draws it with goalTexture(). */
  function goal(text, opts = {}) {
    if (st.goal?.text === text) return; st.goal = text ? { ...opts, text } : null; goalText.textContent = text || ''; emit('goal', { text: text || '' });
    if (text && !opts.quiet) { live.textContent = text; if (st.hints++ < 2) notice(W.goal.hint, 4, { key: 'goal', small: isTouch() ? W.goal.swipe : null }); }
  }
  const goalTexture = (canvas, opts) => drawGoal(canvas, st.goal?.text, { ...st.goal, ...opts });
  /** k 0..1 = how far the palm is up. Printed copy for readers who need it: with large subtitles, or while there are no 3D hands. */
  function showGoal(k) { goalText.style.opacity = st.goal && (S.get('subs') === 2 || !ctx.hands) ? clamp(k) : 0; }

  // ---------------- big moments
  const wait = (sec) => new Promise((r) => timers.after(sec, r));
  function fade(k, sec = 1, color) { if (color) fadeEl.style.backgroundColor = Array.isArray(color) ? `rgb(${color.map((c) => Math.round(c * 255)).join()})` : color; fadeEl.style.transitionDuration = sec + 's'; void fadeEl.offsetWidth; fadeEl.style.opacity = k; st.fade = k; sync(); return wait(sec); }
  let cardOff = null; function card(big, small = '', sec = 5) {
    cardOff?.(); const b = cardEl.children[0], n = [...String(big)]; b.replaceChildren(...n.map((c, i) => h('span', { style: `--d:${r1(i - (n.length - 1) / 2)};--a:${Math.abs(r1(i - (n.length - 1) / 2))}` }, c === ' ' ? '\u00a0' : c)));
    cardEl.children[2].textContent = small; cardEl.style.setProperty('--sec', sec + 's'); cardEl.classList.remove('on'); void cardEl.offsetWidth; cardEl.classList.add('on'); live.textContent = small ? `${big}. ${small}` : big;
    return new Promise((done) => { const stop = timers.after(sec, () => { cardEl.classList.remove('on'); cardOff = null; done(); }); cardOff = () => { stop(); done(); }; });
  }
  let shape = ''; function clock(text) {
    st.clock = text || null; clockEl.classList.toggle('on', !!text); sync(); if (!text) return; const m = String(text).trim().match(/^([\d\s:-]+?)\s*(AM|PM)?$/i) || [0, '--:--'], chars = m[1], form = chars.replace(/\d/g, '0') + (m[2] || '').toUpperCase();
    if (form !== shape) {
      shape = form; let x = 0, s = ''; for (const c of chars) { if (c === ':') { s += `<g class="colon" transform="translate(${x} 0)"><rect x="4" y="25" width="10" height="10"/><rect x="4" y="61" width="10" height="10"/></g>`; x += 20; } else { s += `<g class="d" transform="translate(${x} 0)">${Object.entries(BAR).map(([n, p]) => `<polygon data-s="${n}" points="${p}"/>`).join('')}</g>`; x += 60; } }
      if (m[2]) { s += `<g class="ap" transform="translate(${x + 4} 77) scale(1.15)"><path d="${SIDE[m[2][0].toUpperCase()]}"/><path d="${SIDE.M}"/></g>`; x += 34; } clockEl.innerHTML = `<svg viewBox="-4 -2 ${x + 4} 100" aria-hidden="true">${s}</svg>`;
    }
    const nums = chars.replace(/:/g, ''); clockEl.querySelectorAll('.d').forEach((d, i) => { const on = SEG[nums[i]] || ''; for (const p of d.children) p.classList.toggle('lit', on.includes(p.dataset.s)); }); clockEl.setAttribute('aria-label', text);
  }
  let said = -1, saidAt = 0, flip = 0;
  /** Real progress 0..1. loading(1) finishes the line and leaves; loading(null) leaves at once. */
  function loading(k, text) {
    if (k == null || k === false) { st.load = false; said = -1; load.el.classList.remove('on'); sync(); return Promise.resolve(); } k = clamp(k); if (!st.load) { st.load = true; saidAt = 0; load.max = 0; load.el.classList.add('on'); sync(); }
    load.max = Math.max(load.max, k); load.bar.style.transform = `scaleX(${load.max})`; load.el.setAttribute('aria-valuenow', Math.round(load.max * 100));
    const n = Math.min(W.load.length - 1, Math.floor(load.max * W.load.length)), now = performance.now(), say = text || W.load[n];
    if (say !== said && (text || now - saidAt > 1800)) { said = say; saidAt = now; const [a, b] = [load.say.children[flip], load.say.children[(flip ^= 1)]]; a.classList.remove('on'); b.textContent = say; b.classList.add('on'); }
    return k >= 1 ? wait(0.7).then(() => { if (load.max >= 1) return loading(null); }) : Promise.resolve();
  }
  /** Black, one sentence, the line of breath closes. Resolves after 5 s or at a key / tap; the fight then starts again. */
  function death(text = W.death.text) {
    return new Promise((done) => {
      const L = layer('u-death', { name: 'death', label: text, mouse: false }), born = performance.now(); let over = false, stop; const end = () => { if (over || performance.now() - born < 900) return; over = true; stop(); hide(L, 0.8); done(); };
      const b = h('button.w', { type: 'button', 'data-do': 'again', onclick: end }, isTouch() ? null : kbd('use'), h('span', {}, W.death.again)); L.back = end; L.key = end; L.el.addEventListener('click', end); L.el.append(h('p.big', {}, text), h('i.breath'), b); setGrab(null); setPrompt(null); answer.classList.remove('on'); subtitle(null); show(L, b); stop = timers.after(5, end);
    });
  }
  /** Last words on black, one after the other. lines: 'text' or {t, big, hand, sec}. Resolves after the last one (key or tap goes on). */
  function end({ lines = [], hold = true } = {}) {
    return new Promise((done) => {
      const L = layer('u-end', { name: 'end', label: '2:15 AM', mouse: false }); let i = -1, stop = null, last = 0; const box = h('div.say'); L.el.append(box); const fin = () => { stop?.(); hide(L, 1.2); done(); };
      const next = () => {
        stop?.(); if (++i >= lines.length) return fin(); const o = typeof lines[i] === 'string' ? { t: lines[i] } : lines[i], el = h('p' + (o.big ? '.big' : ''), {}, o.hand ? null : o.t); if (o.hand) { const c = h('canvas', { role: 'img', 'aria-label': o.t }); drawLetter(c, { title: '', body: o.t, hand: o.hand }, Math.min(520, root.clientWidth * 0.8)); el.classList.add('ink'); el.append(c); }
        box.firstChild?.classList.remove('on'); const put = () => { box.replaceChildren(el); void el.offsetWidth; el.classList.add('on'); live.textContent = o.t; last = performance.now(); }; if (box.firstChild) stop = timers.after(0.9, () => { put(); stop = timers.after(o.sec || 2.6 + o.t.length / 15, i === lines.length - 1 && hold ? () => {} : next); }); else { put(); stop = timers.after(o.sec || 2.6 + o.t.length / 15, i === lines.length - 1 && hold ? () => {} : next); }
      }; const skip = () => performance.now() - last > 600 && last && next(); L.back = skip; L.key = skip; L.el.addEventListener('click', skip); show(L); next();
    });
  }

  look(); sync();
  const ui = {
    title, breakTitle: () => fakeTitle?.(), loading, subtitle, goal, showGoal, goalTexture, prompt: setPrompt, notice, card, fade, letterbox(on) { st.bars = !!on; sync(); }, read, notes, grab: setGrab,
    answer(on) { look(); answer.classList.toggle('on', !!on); }, pause, resume: () => pausing?.end('resume'), death, end, clock, settings: openSettings, ask,
    /** true while a menu, a letter or a note is open */ get open() { return stack.length > 0; }, get paused() { return !!pausing; }, get goalText() { return st.goal?.text || ''; }, root,
    dispose() { offs.forEach((f) => f()); timers.clear(); root.replaceChildren(); },
  };
  return ui;
}
