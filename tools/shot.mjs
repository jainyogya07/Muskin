// node tools/shot.mjs PAGE OUT.png [--size=960x540] [--dpr=1] [--phone] [--wait=ms] [--eval="js"] [--seq=n,ms] [--timeout=ms]
// Opens http://127.0.0.1:5173/PAGE in headless Chromium (software WebGL2), waits for window.__ready (if the page sets __ready=false first) and takes pictures.
// Prints console errors. Real speed cannot be measured here: this is a CPU renderer.
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
const require = createRequire(import.meta.url); let pw;
try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const [page_, out, ...rest] = process.argv.slice(2); const o = Object.fromEntries(rest.map((a) => { const [k, ...v] = a.replace(/^--/, '').split('='); return [k, v.length ? v.join('=') : true]; }));
const [w, h] = (o.size || (o.phone ? '844x390' : '960x540')).split('x').map(Number);
const b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +(o.dpr || 1), isMobile: !!o.phone, hasTouch: !!o.phone }); const p = await c.newPage(); let errs = 0;
p.on('console', (m) => { if (['error', 'warning'].includes(m.type()) || o.log) { const t = m.text(); if (!/GPU stall|GL Driver Message|AudioContext/.test(t)) { console.log(`[${m.type()}] ${t.slice(0, 600)}`); if (m.type() === 'error') errs++; } } });
p.on('pageerror', (e) => { console.log('[pageerror]', (e.stack || e.message).slice(0, 900)); errs++; }); p.on('requestfailed', (r) => console.log('[failed]', r.url()));
await p.goto((process.env.BASE || 'http://127.0.0.1:5173/') + page_); const T = +(o.timeout || 90000);
let dead; p.on('pageerror', () => { dead ??= setTimeout(() => p.evaluate(() => { window.__ready = true; }).catch(() => {}), 1500); });      // a page that threw will not get ready: do not wait for it
await p.waitForFunction(() => window.__ready !== false, null, { timeout: T }).catch(() => console.log('[timeout] __ready never became true')); if (o.wait) await p.waitForTimeout(+o.wait);
if (o.eval) console.log('eval:', JSON.stringify(await p.evaluate(o.eval)));
if (o.seq) { const [n, ms] = o.seq.split(',').map(Number); for (let i = 0; i < n; i++) { await p.screenshot({ path: out.replace(/(\.\w+)$/, `_${i}$1`), timeout: T }); await p.waitForTimeout(ms); } } else await p.screenshot({ path: out, timeout: T });
await b.close(); console.log(errs ? `done with ${errs} errors` : 'done, no errors');
