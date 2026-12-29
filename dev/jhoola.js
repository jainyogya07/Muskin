// ?what=pram|tiny|kid|brolly|cycle|prints &place=… : one thing of the third loop on the stage
import { stage } from './stage.js';
import { createJhoola, seatKid } from '../src/fx/jhoola.js';
import { createScript } from '../src/core/script.js';
import { v3, rad } from '../src/core/space.js';
const U = new URLSearchParams(location.search), what = U.get('what') ?? 'pram', at = (U.get('at') ?? '0,6,0').split(',').map(Number), yaw = rad(+(U.get('yaw') ?? 180));
const ctx = await stage({ place: 'hall_b', cam: [0, 3.6, 1.65], to: [0, 6, 0.6], lights: { 0: 1, 1: 1, 2: 1, 3: 1 } }); const s = createScript(ctx, { id: 'dev' }); ctx.tick((dt) => s.update(dt)); const J = await createJhoola(ctx, s), wet = +(U.get('wet') ?? 0);
if (what === 'prints') { const P = J.prints(); P.walk([[0, 3], [0, 6], [1, 8], [0, 12]], { life: 60 }); }
else if (what === 'maze') { const { createMaze, centre } = await import('../src/fx/maze.js'), { createSky } = await import('../src/fx/sky.js'), { createRain } = await import('../src/fx/rain.js'); ctx.scene.fog.density = 0.03; const P = ctx.places.get('maze'), sky = s.fx(createSky(ctx, { places: [P], level: 0.55, every: [2, 3] })); s.fx(createRain(ctx, { sky })); const M = await createMaze(ctx, s, { seed: 5 }); window.M = M; const F = J.prints(); window.F = F; if (U.has('row')) { for (let c = 1; c < 5; c++) { const e = M.edge('v', c, 2); e.to = e.k = 0; e.col.set({ on: false }); } } if (U.has('hide')) M.show(false); if (U.has('way')) { const p = ctx.player.pos; F.walk(M.way(p.x, -p.z), { life: 90, speed: 40 }); } if (U.has('top')) sky.mesh.visible = false; void centre; }
else if (what === 'dawn') { const { createDawn, dawnLight } = await import('../src/fx/dawn.js'); const P = ctx.places.get('sunroom'); s.fx(window.D = createDawn(ctx, P)); dawnLight(P); ctx.scene.fog.density = 0; }
else if (what === 'swing') { const k = J.kid(); await J.ready(); k.show(); k.wet = wet; window.k = seatKid(ctx, s, k, ctx.places.node(U.get('node') ?? 'swing_3'), { a: 0.3 }); }
else { const t = J[what](); await J.ready(); t.wet = wet; t.place(v3(...at), yaw).show(); window.t = t; if (what === 'pram' && U.has('bump')) { t.b1.set(0.05, 0.02, 0.05, 0.07); } if (what === 'tiny') t.grip = +(U.get('grip') ?? 0); if (what === 'pram') t.nodes.band.visible = U.has('band'); }
