// Captures d'images fixes pour contrôle : node stills.js t1 t2 ... (sortie build/stills/)
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = __dirname, PAGE = process.env.PAGE || 'index.html';
const OUTD = process.env.OUTD || path.join(ROOT, 'build', 'stills');
fs.mkdirSync(OUTD, { recursive: true });
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(res);
});
(async () => {
  await new Promise(r => server.listen(0, r));
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 720, height: 1280 } });
  p.on('pageerror', e => console.error('[page error]', e.message));
  p.on('console', m => { if (m.type() === 'error') console.error('[page]', m.text()); });
  await p.goto(`http://127.0.0.1:${server.address().port}/${PAGE}`);
  await p.waitForFunction('window.READY === true', null, { timeout: 120000 });
  for (const t of process.argv.slice(2)) {
    const t0 = Date.now();
    await p.evaluate(tt => window.renderAt(+tt), t);
    await p.screenshot({ path: path.join(OUTD, `t${(+t).toFixed(2).padStart(6, '0')}.jpg`), type: 'jpeg', quality: 85 });
    console.log(t, Date.now() - t0, 'ms');
  }
  await b.close(); server.close();
})().catch(e => { console.error(e); process.exit(1); });
