// ?place=baithak_b&at=x,y&yaw=180&pose=fuStand&walk=x,y,speed&door=0..1&scream=&sec=
import { stage } from './stage.js'; import { createFurnace } from '../src/actors/furnace.js'; import { createSmall } from '../src/fx/small.js'; import { v3 } from '../src/core/space.js';
const U = new URLSearchParams(location.search), ctx = await stage({ place: 'hall_b', cam: [0, 5, 1.65], to: [0, 9, 1.7] }); ctx.pauseStage(); window.__ready = false; ctx.small ??= createSmall(ctx);
const fu = window.fu = await createFurnace(ctx); const at = (U.get('at') ?? '0,8.4').split(',').map(Number); fu.place(v3(at[0], at[1], 0), +(U.get('yaw') ?? 180) * Math.PI / 180); fu.show(); fu.door = fu.doorTo = +(U.get('door') ?? 1);
if (U.has('pose')) { fu.pose = U.get('pose'); fu.bt = fu.bT; } if (U.has('scream')) fu.scream = +U.get('scream'); if (U.has('walk')) { const w = U.get('walk').split(',').map(Number); fu.walkTo(v3(w[0], w[1], 0), w[2] ?? 1); }
ctx.tick((dt) => { fu.update(dt, ctx.camera.position); ctx.small.update(dt); }); ctx.advance(+(U.get('sec') ?? 0.5)); window.__ready = true;
