// Renders video.html to an mp4, frame by frame (deterministic: every frame is window.seek(t)).
// Usage (from demo-video/):
//   node tools/render.cjs                 full render -> out/bondhu-features.mp4 (needs ffmpeg on PATH)
//   node tools/render.cjs --stills 3,20   only save PNG stills at those seconds -> out/stills/
//   node tools/render.cjs --fps 30 --from 0 --to 154
const {chromium} = require('playwright-core');
const http = require('http'), fs = require('fs'), path = require('path'), {spawn, execFileSync} = require('child_process');
const ROOT = path.resolve(__dirname, '..', '..');          // the Bondhu folder: video.html uses ../fonts.css and ../bondhu-logo.png
const HERE = path.resolve(__dirname, '..');
const OUT = path.join(HERE, 'out');
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const FPS = +arg('--fps', 30);
const TYPES = {'.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2'};

const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, {'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream'});
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const url = `http://127.0.0.1:${server.address().port}/demo-video/video.html`;
  fs.mkdirSync(OUT, {recursive: true});
  const b = await chromium.launch({executablePath: CHROME, args: ['--font-render-hinting=none']});
  const p = await b.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  p.on('pageerror', e => console.log('pageerror', e.message));
  await p.goto(url, {waitUntil: 'networkidle'});
  await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))); });
  const DUR = await p.evaluate(() => window.DURATION);
  fs.writeFileSync(path.join(OUT, 'timeline.json'), JSON.stringify(await p.evaluate(() => ({duration: window.DURATION, sfx: window.SFX, captions: window.CAPS})), null, 1));

  const stills = arg('--stills');
  if (stills) {
    fs.mkdirSync(path.join(OUT, 'stills'), {recursive: true});
    for (const t of stills.split(',').map(Number)) {
      await p.evaluate(t => window.seek(t), t);
      await p.screenshot({path: path.join(OUT, 'stills', `t${String(t).padStart(6, '0')}.png`)});
    }
    console.log('stills saved');
  } else {
    const from = +arg('--from', 0), to = +arg('--to', DUR);
    const n = Math.round((to - from) * FPS);
    const silent = path.join(OUT, 'video-silent.mp4');
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', silent], {stdio: ['pipe', 'inherit', 'inherit']});
    const t0 = Date.now();
    for (let i = 0; i < n; i++) {
      await p.evaluate(t => window.seek(t), from + i / FPS);
      const buf = await p.screenshot({type: 'jpeg', quality: 94});
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 150 === 0) console.log(`frame ${i}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)} s`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    console.log('video done', silent);
  }
  await b.close(); server.close();
})();
