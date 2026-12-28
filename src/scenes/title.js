// The picture behind the menu: the hallway at night. Now and then something at the far end is a little closer.
import { dressHall, at } from './hallkit.js';
export default {
  id: 'title', title: 'Menu', places: ['hall_b'], exposure: 11, fog: { d: 0.02, c: 0x020203 }, sounds: ['score_title', 'bed_hall', 'fh_nail_one', 'fh_breath'],
  async run(ctx, s) {
    ctx.player.lock('all'); ctx.audio?.music?.('score_title', { sec: 4 }); s.keep(() => ctx.audio?.music?.(null, { sec: 1.6 })); ctx.hands && (ctx.hands.object.visible = false); s.cam([{ p: [-0.55, 0.9, 1.5], to: [0.55, 9, 1.75], fov: 52, t: 0 }, { p: [-0.35, 2.6, 1.45], to: [0.5, 11, 1.8], fov: 48, t: 60 }], { hand: 0.5 }); const { P, pics, fh } = await dressHall(ctx, s, {});
    for (let i = 0; i < 3; i++) P.setLight(i, 0.8); P.setLight(3, 0.35); fh.place(at(0.1, 16.4), Math.PI); fh.show(); fh.look = true; let y = 16.4; for (;;) { await s.wait(9 + Math.random() * 5); for (let i = 0; i < 4; i++) P.lightTo(i, 0.06, 0.05); await s.wait(0.22); y = y < 9 ? 16.4 : y - 1.5; fh.place(at((Math.random() - 0.5) * 0.5, y), Math.PI); pics.all({ lid: Math.random() < 0.3 ? 1 : 0 }); for (let i = 0; i < 4; i++) P.lightTo(i, i === 3 ? 0.35 : 0.8, 0.5); }
  },
};
