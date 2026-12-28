import { stage } from './stage.js';
import { createFrameHead } from '../src/actors/framehead.js';
import { createPortraits } from '../src/fx/portraits.js';
import { v3 } from '../src/core/space.js';
const U = new URLSearchParams(location.search), ctx = await stage({ place: 'hall_b', cam: [0, 5, 1.65], to: [0, 9, 1.7] }); ctx.pauseStage(); window.__ready = false;
const fh = window.fh = await createFrameHead(ctx); const at = (U.get('at') ?? '0,8.4').split(',').map(Number); fh.place(v3(at[0], at[1], 0), +(U.get('yaw') ?? 180) * Math.PI / 180); fh.show();
if (U.has('pose')) { fh.pose = U.get('pose'); fh.bt = fh.bT; } if (U.has('scream')) fh.faces.scream = +U.get('scream'); if (U.has('walk')) { const w = U.get('walk').split(',').map(Number); fh.walkTo(v3(w[0], w[1], 0), w[2] ?? 1); }
const pics = window.pics = await createPortraits(ctx, ctx.places.get('hall_b')); if (U.has('pics')) pics.all(JSON.parse(U.get('pics')), true); ctx.tick((dt) => pics.update(dt)); if (U.has('nofh')) fh.show(false);
ctx.tick((dt) => fh.update(dt, ctx.camera.position)); ctx.advance(+(U.get('sec') ?? 0.5)); window.__ready = true;
