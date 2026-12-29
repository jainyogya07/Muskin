// ?place=&at=x,y&yaw=&pose=&walk=&open=0..1&fig=&sec=
import { stage } from './stage.js'; import { createOwner } from '../src/actors/owner.js'; import { v3 } from '../src/core/space.js';
const U = new URLSearchParams(location.search), ctx = await stage({ place: 'hall_b', cam: [0, 5, 1.65], to: [0, 9, 1.7] }); ctx.pauseStage(); window.__ready = false;
const o = window.own = await createOwner(ctx); const at = (U.get('at') ?? '0,8.4').split(',').map(Number); o.place(v3(at[0], at[1], 0), +(U.get('yaw') ?? 180) * Math.PI / 180); o.show();
if (U.has('pose')) { o.pose = U.get('pose'); o.bt = o.bT; } if (U.has('open')) { o.open(+U.get('open')); o.leaf[0] = o.leaf[1] = +U.get('open'); } if (U.has('fig')) o.fig = o.figTo = +U.get('fig'); if (U.has('walk')) { const w = U.get('walk').split(',').map(Number); o.walkTo(v3(w[0], w[1], 0), w[2] ?? 1); }
if (U.has('nolook')) o.look = false; ctx.tick((dt) => o.update(dt, ctx.camera.position)); ctx.advance(+(U.get('sec') ?? 0.5)); window.__ready = true;
