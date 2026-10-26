// Renders ad.html frame by frame with the installed Chrome and encodes it with ffmpeg.
//   node capture.mjs                 -> out/video.mp4 (60 fps) + out/events.json (sound cues)
//   node capture.mjs --stills 1,2.5  -> out/still-1.png, out/still-2.5.png (quick look)
import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdirSync, writeFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = join(HERE, 'out');
const FPS = 60;
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const ffDir = join(HERE, '..', '.tools', 'ffmpeg');
const ffmpegPath = () => join(ffDir, readdirSync(ffDir).find((d) => d.startsWith('ffmpeg-')), 'bin', 'ffmpeg.exe');

mkdirSync(OUT, { recursive: true });
const stillsArg = process.argv.indexOf('--stills');
const stills = stillsArg > 0 ? process.argv[stillsArg + 1].split(',').map(Number) : null;

const browser = await chromium.launch({ executablePath: CHROME, args: ['--force-color-profile=srgb', '--hide-scrollbars', '--font-render-hinting=none'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(join(HERE, 'ad.html')).href);
await page.evaluate(() => window.ready);

if (stills) {
  for (const t of stills) {
    await page.evaluate((tt) => window.render(tt), t);
    await page.screenshot({ path: join(OUT, `still-${t}.png`) });
  }
  console.log('stills written');
  await browser.close();
  process.exit(0);
}

const duration = await page.evaluate(() => window.DURATION);
writeFileSync(join(OUT, 'events.json'), JSON.stringify(await page.evaluate(() => window.SFX), null, 1));
if (process.argv.includes('--events')) { await browser.close(); console.log('events written'); process.exit(0); }

const ff = spawn(ffmpegPath(), [
  '-y', '-loglevel', 'error',
  '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
  '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p',
  '-profile:v', 'high', '-movflags', '+faststart',
  join(OUT, 'video.mp4'),
], { stdio: ['pipe', 'inherit', 'inherit'] });

const frames = Math.round(duration * FPS);
const started = Date.now();
for (let i = 0; i < frames; i++) {
  await page.evaluate((tt) => window.render(tt), i / FPS);
  const png = await page.screenshot({ type: 'png' });
  if (!ff.stdin.write(png)) await once(ff.stdin, 'drain');
  if (i % 120 === 0) console.log(`frame ${i}/${frames}  ${((Date.now() - started) / 1000).toFixed(0)} s`);
}
ff.stdin.end();
await once(ff, 'close');
await browser.close();
console.log(`done: ${frames} frames in ${((Date.now() - started) / 1000).toFixed(0)} s`);
