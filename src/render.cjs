// node src/render.cjs <bölüm-id> [--stills]   -> output/<id>.mp4 + .tr.srt + .en.srt  (2160x3840, 30 fps)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { spawn, execFileSync } = require('child_process');
const { buildTimeline } = require('./timeline.js');
const root = path.join(__dirname, '..'), id = process.argv[2], stills = process.argv.includes('--stills');
const ep = JSON.parse(fs.readFileSync(`${root}/episodes/${id}.json`)), tl = buildTimeline(ep), FPS = 30, WORKERS = 4;
const out = `${root}/output`, tmp = `${out}/tmp-${id}`; fs.mkdirSync(tmp, { recursive: true });
const ts = s => new Date(Math.round(s * 1000)).toISOString().slice(11, 23).replace('.', ',');
async function open(scale) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: scale });
  p.on('pageerror', e => { console.error(e); process.exit(1); });
  await p.goto('file://' + __dirname + '/template.html'); await p.evaluate(e => init(e), ep); return [b, p];
}
(async () => {
  if (stills) {
    const [b, p] = await open(1); let i = 0;
    for (const c of [...tl.visuals, tl.shots.find(s => s.type === 'countdown')]) { await p.evaluate(t => render(t), c.end - .25); await p.screenshot({ path: `${tmp}/still-${String(i++).padStart(2, '0')}.png` }); }
    return b.close();
  }
  for (const l of ['tr', 'en']) fs.writeFileSync(`${out}/${id}.${l}.srt`, tl.cues.map((c, i) => `${i + 1}\n${ts(c.start)} --> ${ts(c.end)}\n${c[l]}\n`).join('\n'));
  const used = [...new Set(tl.visuals.map(v => v.photo).filter(Boolean))];
  fs.writeFileSync(`${out}/${id}.kaynaklar.txt`, 'Görsel kaynakları / Image credits (kırpıldı ve boyutlandırıldı / cropped and resized)\n\n' + used.map(k => `- ${ep.photos[k].credit}\n  ${ep.photos[k].url}`).join('\n') + '\n- Uydu haritası / Satellite map: NASA Visible Earth\n  https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans_12000.jpg\n- Kıyı çizgileri / Coastlines: Natural Earth\n');
  fs.writeFileSync(`${tmp}/tl.json`, JSON.stringify(tl)); execFileSync('python3', [`${__dirname}/audio.py`, `${tmp}/tl.json`, String(ep.key), `${tmp}/a.wav`, ...(fs.existsSync(`${root}/voice/${id}`) ? [`${root}/voice/${id}`] : [])]);
  const total = Math.round(tl.duration * FPS), cut = i => Math.round(total * i / WORKERS); let done = 0;
  await Promise.all(Array.from({ length: WORKERS }, async (_, w) => {
    const [b, p] = await open(2);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', FPS, '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-threads', '2', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', `${tmp}/${w}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] });
    const end = new Promise((ok, no) => ff.on('close', c => c ? no(Error('ffmpeg ' + c)) : ok()));
    for (let f = cut(w); f < cut(w + 1); f++) {
      await p.evaluate(t => render(t), f / FPS);
      const buf = await p.screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (++done % 100 === 0) console.log(`${id}: ${done}/${total}`);
    }
    ff.stdin.end(); await end; await b.close();
  }));
  fs.writeFileSync(`${tmp}/list.txt`, Array.from({ length: WORKERS }, (_, w) => `file '${w}.mp4'`).join('\n'));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-i', `${tmp}/list.txt`, '-i', `${tmp}/a.wav`, '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', `${out}/${id}.mp4`]);
  fs.rmSync(tmp, { recursive: true }); console.log('tamam', `${out}/${id}.mp4`);
})().catch(e => { console.error(e); process.exit(1); });
