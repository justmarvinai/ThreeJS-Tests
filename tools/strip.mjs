/**
 * Film strip of a clip: many small pictures in one, for judging motion.
 *
 *   npm run strip -- <id> --clip Walk [--n 12] [--from 0] [--to 1.2] [--az 90,0] [--el 6] [--size 300]
 *                    [--cols 6] [--distance 4.5] [--target 0,1,0] [--light studio] [--full]
 *
 * Several clips or azimuths, separated by commas, end up below each other. --full renders with all
 * effects; without it a plain, fast picture. Output: .forge/<id>/strip.png (or --out).
 */
import { mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { parseArgs } from 'node:util';
import sharp from 'sharp';
import { grab, open, root } from './browser.mjs';

const keys = ['clip', 'n', 'from', 'to', 'az', 'el', 'size', 'cols', 'distance', 'target', 'light', 'out'];
const { values: o, positionals } = parseArgs({ allowPositionals: true, options: { ...Object.fromEntries(keys.map((k) => [k, { type: 'string' }])), full: { type: 'boolean' } } });
const id = positionals[0];
if (!id) throw new Error('usage: npm run strip -- <id> --clip Walk [options]');
const n = Number(o.n ?? 12), size = Number(o.size ?? 300), cols = Number(o.cols ?? Math.min(n, 8));
const t0 = Date.now();
const s = await open({ width: size, height: size, path: `/capture.html?dpr=1${o.full ? '' : '&quality=spar'}` });
const tiles = [];
try {
  await s.page.waitForFunction('window.ready', null, { timeout: 60000 });
  const info = await s.page.evaluate((id) => window.api.load(id), id);
  await s.page.evaluate(([light, full]) => {
    const { stage } = window.api;
    if (light) stage.setLight(light);
    stage.setEffects(full);
  }, [o.light, !!o.full]);
  for (const name of (o.clip ?? info.clips[0].name).split(',')) for (const az of (o.az ?? '30').split(',').map(Number)) {
    const clip = info.clips.find((c) => c.name === name);
    if (!clip) throw new Error(`no clip "${name}", there are: ${info.clips.map((c) => c.name).join(', ')}`);
    const from = Number(o.from ?? 0), to = Math.min(Number(o.to ?? clip.duration), clip.duration);
    for (let i = 0; i < n; i++) {
      const t = from + ((to - from) * i) / (clip.loop && !o.to ? n : Math.max(n - 1, 1));
      await s.page.evaluate(async ([clip, t, view]) => {
        window.api.stage.frame(view);
        await window.api.run(clip, t);
      }, [name, t, { azimuth: az, elevation: Number(o.el ?? 6), distance: o.distance && Number(o.distance), target: o.target?.split(',').map(Number) }]);
      const label = Buffer.from(`<svg width="${size}" height="20"><text x="6" y="15" font-family="monospace" font-size="13" fill="#d0206a">${name} ${t.toFixed(2)}</text></svg>`);
      tiles.push(await sharp(await grab(s.page)).composite([{ input: label, left: 0, top: 0 }]).png().toBuffer());
    }
  }
} finally {
  if (s.errors.length) console.log('browser log:\n' + [...new Set(s.errors)].slice(0, 6).join('\n'));
  await s.close();
}
const out = o.out ?? join(root, '.forge', id, 'strip.png');
mkdirSync(dirname(out), { recursive: true });
await sharp({ create: { width: size * cols, height: size * Math.ceil(tiles.length / cols), channels: 3, background: '#fff' } })
  .composite(tiles.map((input, i) => ({ input, left: (i % cols) * size, top: Math.floor(i / cols) * size }))).png().toFile(out);
console.log(`${out}\n${tiles.length} pictures, ${((Date.now() - t0) / 1000).toFixed(1)}s`);
