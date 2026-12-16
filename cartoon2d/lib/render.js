// Renders the episode in the current folder (film.js) to frames/ at 1080x1920, 30 fps.
// usage (inside an episode folder): node ../../lib/render.js all | node ../../lib/render.js 0.5,3.2,7
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const F = require(path.resolve('film.js'));
const font = (n, f) => `@font-face{font-family:'${n}';src:url(data:font/ttf;base64,${fs.readFileSync(path.join(__dirname, 'fonts', f)).toString('base64')}) format('truetype');}`;
const HEAD = `<style>${font('Patrick Hand', 'PatrickHand.ttf')}${font('Luckiest Guy', 'LuckiestGuy.ttf')}body{margin:0;overflow:hidden}</style>`;
(async () => {
  const FPS = 30; const arg = process.argv[2] || 'all'; const only = arg !== 'all' ? arg.split(',').map(Number) : null;
  const N = Math.ceil(F.TOTAL * FPS);
  const jobs = only ? only.map((t, i) => ({ t, out: `check_${i}.jpg` })) : [...Array(N).keys()].map(i => ({ t: i / FPS, out: `frames/${String(i).padStart(5, '0')}.jpg` }));
  fs.mkdirSync('frames', { recursive: true }); const b = await chromium.launch();
  const W = only ? 1 : Math.min(6, require('os').cpus().length); let next = 0;
  await Promise.all([...Array(W)].map(async () => {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.setContent(`<html><head>${HEAD}</head><body><div id="s"></div><span style="font-family:'Patrick Hand'">a</span><span style="font-family:'Luckiest Guy'">a</span></body></html>`);
    await p.evaluate(() => document.fonts.ready);
    while (next < jobs.length) {
      const j = jobs[next++]; await p.evaluate(s => { document.getElementById('s').innerHTML = s; }, F.frame(j.t));
      await p.evaluate(() => Promise.all([...document.images].map(im => im.decode ? im.decode().catch(() => 0) : 0)));
      await p.screenshot({ path: j.out, type: 'jpeg', quality: 92, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
    }
  }));
  await b.close(); console.log('frames', jobs.length, 'total', F.TOTAL.toFixed(2));
  // timeline for the mixer: when each line starts
  fs.writeFileSync('timeline.json', JSON.stringify({ total: F.TOTAL, vo: F.SH.map(s => s.vo) }));
})();
