// The way through the whole first part, for the test player (dev/bot.js). Every scene: which labels to use, where to walk, special cases.
export function walk(ctx, bot) {
  const free = () => ctx.player.locked === 'none';
  const punch = (dt) => { bot.cool = (bot.cool ?? 0) - dt; if (!ctx.combat.state.fighting || !free()) return false; const p = ctx.guest?.pos; if (!p) return false; const a = bot.face(p, 1.5), d = bot.go(p, 1.05); if (d < 1.5 && a < 0.4 && bot.cool < 0) { bot.n = (bot.n ?? 0) + 1; bot.st.hit[bot.n % 4 === 0 ? 'push' : 'attack'] = true; bot.cool = 0.8 + 0.8 * (bot.n % 3 === 0); } return true; };
  const W = {
    s01: { auto: ['Phone uthao', 'Chaabi ghumao', 'Sheesha theek karo'], reach: 9 },
    s02: { auto: ['Gate kholo', 'Jhoola chhuo', 'Awaaz do', 'Card padho', 'Paise rakho', 'Andar jao'], reach: 1.4, path: [[0, -23], [-1.5, -18.3], [-6.5, -18.2], [-9.4, -18.7], [-8.6, -13.5], [-3.6, -6.6], [0, -5], [0, -2.4], [0, -2.0], [0, 1.0], [0, 2.2], [0.6, 1.4], [0.4, 2.4]], start() { ctx.player.torch(true); } },
    s03: { auto: ['Let jao'], reach: 1.0 },
    s04: { auto: ['Biscuit', 'Darwaza'], reach: 1.1, path: [[-2.4, 2.75], [-1.0, 2.75]] },
    s05: { auto: ['Dekho'], reach: 1.1, path: [[0, 2.7], [0.9, 1.6], [-0.4, 3.4], [-0.9, 5.7, -1.88, 7.02, 0.62, 3], [-0.8, 5.9]] },
    s06: { auto: ['Biscuit todo'], reach: 2.3, path: [[-0.2, 4.6], [-0.9, 6.0], [-1.3, 6.7], [-1.45, 8.0]] , n: 0 },
    s10: { auto: ['Darwaza'], reach: 1.1, path: [[-4.5, 2.9], [-4.5, 1.2, -5.37, 0, 1.6, 6], [-4.5, 2.7], [-2.4, 2.75], [-1.0, 2.75]] },
    s11: { auto: ['Chhed se dekho'], reach: 0.9, path: [[0, 11.6], [0.6, 12.2, 1.5, 15.9, 2.2, 2.5], [-0.6, 6.2], [-1.2, 4.45], [-2.55, 4.45], [-2.55, 6.4], [-2.55, 7.2], [-2.55, 9.2]] },
    s12: { auto: ['Tasveer ban jao'], reach: 1.2, path: [[-2.55, 9.6]], script() { bot.hold = bot.t < 11; if (ctx.player.hidden) { const d = Math.hypot(ctx.actorsFH.pos.x + 0.35, ctx.actorsFH.pos.z + 10.42); if (d < 0.35) bot.st.down.breath = true; return true; } } },
    s13: { auto: ['Darwaza'], reach: 1.4, path: [[-6.6, 10.5], [-7.4, 10.42], [-9.9, 10.42]], script: punch },
    s14: { auto: ['Darwaza'], reach: 1.0, path: [[-20.6, 10.65], [-23.2, 12.2]], script(dt) { const u = [...ctx.script.uses].find((x) => x.label === 'Kheencho'); if (u && free()) { const a = bot.face(u.o, u.o.y), d = bot.go(u.o, 1.35); bot.k = 1; if (a < 0.3 && d < 2 && (window.sk?.cover ?? 1) > 0) { bot.cool = (bot.cool ?? 0) - dt; if (bot.cool < 0) { bot.st.hit.use = true; bot.cool = 0.8; } } return true; } if (bot.k === 1 && !u && ctx.combat.state.weapon === 'axe') { bot.k = 2; bot.path = [[-23.0, 14.0], [-22.6, 16.2], [-20, 18.4], [-14.5, 19.2], [-8, 18.9], [-2.5, 18.9], [0, 18.6], [0, 16.6], [0, 14.4]]; } } },
    s26: { auto: ['Sunehra tukda', 'Uska hook'], reach: 1.2, path: [[0, 4], [0, 6.6]] },
  }; W.s27 = { auto: ['Sunehra tukda', 'Uska hook'], reach: 1.2 };
  let id = null; bot.strict = true; bot.when = free; bot.seen = [];
  bot.script = (dt) => { if (ctx.sceneId !== id) { id = ctx.sceneId; const w = W[id] ?? {}; Object.assign(bot, { auto: w.auto ?? [], reach: w.reach ?? 1.1, path: (w.path ?? []).map((q) => q.slice()), hold: false, there: false, lookT: 0, last: null, cool: 0, k: 0, n: 0, t: 0, own: w.script }); w.start?.(); bot.log.push([+ctx.clock.t.toFixed(1), '======', id]); bot.seen.push(id); } bot.t += dt; const r = bot.own?.(dt); return r === true; };
  ctx.on('scare', (n) => { if (n === '5') bot.path = [[-2.55, 8.4], [-2.55, 9.4]]; }); return bot;
}
