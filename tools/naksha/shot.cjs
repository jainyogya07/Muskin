// node shot.cjs in.svg out.png|out.jpg [width]   an SVG as a picture (Chromium)   |   node shot.cjs --pdf out.pdf a.svg b.svg …   one page per SVG
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const a = process.argv.slice(2), b = await chromium.launch();
  const size = (t) => { const m = /<svg[^>]*width="(\d+)" height="(\d+)"/.exec(t); return [+m[1], +m[2]]; };
  if (a[0] === '--pdf') {
    const p = await b.newPage(); const s = a.slice(2).map((f) => fs.readFileSync(f, 'utf8')), W = 1587; // 420 mm at 96 px per inch
    const css = s.map((t, i) => { const [w, h] = size(t); return `@page p${i}{size:${W}px ${Math.ceil(W * h / w)}px;margin:0}`; }).join('');
    await p.setContent(`<style>${css}body{margin:0}div{break-after:page;line-height:0}div:last-child{break-after:auto}svg{width:${W}px;height:auto;display:block}</style>` + s.map((t, i) => `<div style="page:p${i}">${t}</div>`).join(''), { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready); await p.pdf({ path: a[1], preferCSSPageSize: true, printBackground: true });
  } else {
    const t = fs.readFileSync(a[0], 'utf8'), [w, h] = size(t), W = +(a[2] || w), k = W / w; const p = await b.newPage({ viewport: { width: Math.round(W), height: Math.round(h * k) } });
    await p.setContent(`<style>body{margin:0;line-height:0}svg{width:${Math.round(W)}px;height:${Math.round(h * k)}px;display:block}</style>${t}`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: a[1], type: /jpe?g$/.test(a[1]) ? 'jpeg' : 'png', ...(/jpe?g$/.test(a[1]) ? { quality: 92 } : {}) });
  }
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
