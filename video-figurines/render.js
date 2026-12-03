// Rendu image par image de index.html (Three.js) vers MP4 avec la bande-son.
// Usage : node render.js [fps=30] [début] [fin] [sortie]
// ex. aperçu : node render.js 30 10 12 build/apercu.mp4
const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');
const { chromium } = require('playwright');

const ROOT = __dirname;
const FPS = +(process.argv[2] || 30);
const T0 = process.argv[3] !== undefined ? +process.argv[3] : 0;
const T1 = process.argv[4] !== undefined ? +process.argv[4] : null;
const OUT = process.argv[5] || path.join(ROOT, 'build', 'video.mp4');
const PAGE = process.env.PAGE || 'index.html';

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.wav': 'audio/wav', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise(r => server.listen(0, r));
  const port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 720, height: 1280 } });
  page.on('console', m => { if (m.type() === 'error') console.error('[page]', m.text()); });
  page.on('pageerror', e => console.error('[page error]', e.message));
  await page.goto(`http://127.0.0.1:${port}/${PAGE}`);
  await page.waitForFunction('window.READY === true', null, { timeout: 120000 });
  const total = await page.evaluate('window.TOTAL');
  const end = T1 === null ? total : Math.min(T1, total);
  const n = Math.round((end - T0) * FPS);
  const audio = process.env.AUDIO || path.join(ROOT, 'build', 'soundtrack.wav');

  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error',
    '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-ss', String(T0), '-t', String(end - T0), '-i', audio,
    '-vf', 'scale=1080:1920:flags=lanczos,format=yuv420p',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-profile:v', 'high',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });

  const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    const t = T0 + i / FPS;
    await page.evaluate(tt => window.renderAt(tt), t);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) process.stdout.write(`\r${i}/${n} images (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  console.log(`\nOK → ${OUT}`);
  await browser.close();
  server.close();
})().catch(e => { console.error(e); process.exit(1); });
