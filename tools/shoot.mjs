/**
 * Screenshot an asset in the real engine.
 *
 *   npm run shoot -- <id> [--clip Slam] [--t 1.35] [--az 30] [--el 10] [--zoom 1] [--look comic]
 *                    [--inspect gitter] [--light mondnacht] [--view Gesicht] [--skeleton] [--webgl] [--size 900x900] [--out file.png]
 *
 * --tile 4 lays all pictures of a call out in one sheet with that many columns (--out sheet.jpg).
 * --prefix path/ puts numbered pictures elsewhere, so that two calls can run side by side.
 * Several frames in one go: --shots '[{"clip":"Idle","t":1},{"clip":"Slam","t":1.35,"az":60}]'
 * Feedback from the viewer carries such an object, with exact camera: {"clip":..,"t":..,"az":..,"el":..,"distance":..,"target":[x,y,z]}
 */
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { parseArgs } from 'node:util';
import sharp from 'sharp';
import { grab, open, root } from './browser.mjs';

const { values: o, positionals } = parseArgs({
  allowPositionals: true,
  options: Object.fromEntries(['clip', 't', 'az', 'el', 'zoom', 'look', 'inspect', 'light', 'view', 'size', 'out', 'prefix', 'shots', 'tile'].map((k) => [k, { type: 'string' }]).concat([['webgl', { type: 'boolean' }], ['skeleton', { type: 'boolean' }]])),
});
const id = positionals[0];
if (!id) throw new Error('usage: npm run shoot -- <id> [options]');
const [width, height] = (o.size ?? '900x900').split('x').map(Number);
const shots = o.shots ? JSON.parse(o.shots) : [o];
const t0 = Date.now();
const s = await open({ width, height, webgl: o.webgl });
try {
  const info = await s.page.evaluate((id) => window.api.load(id), id);
  let i = 0;
  const tiles = [];
  for (const raw of shots) {
    const shot = { ...o, ...raw };
    await s.page.evaluate(async (c) => {
      const { api } = window;
      const st = api.stage;
      st.setLight(c.light ?? st.model.asset.light);
      st.setInspect(c.inspect ?? 'none');
      st.setLook(c.look ?? 'original');
      st.setSkeleton(!!c.skeleton);
      const v = c.view && st.model.asset.views?.find((v) => v.name === c.view);
      st.frame(v ?? { azimuth: Number(c.az ?? 28), elevation: Number(c.el ?? 9), zoom: Number(c.zoom ?? 1), target: c.target, distance: c.distance });
      api.warm(3);
      await api.run(c.clip ?? st.model.asset.defaultClip, Number(c.t ?? 0.8));
    }, shot);
    if (o.tile) {
      tiles.push(await grab(s.page));
      continue;
    }
    const out = o.out && shots.length === 1 ? o.out : `${o.prefix ?? join(root, '.forge', id) + '/'}shot_${i}.png`;
    mkdirSync(dirname(out), { recursive: true });
    writeFileSync(out, await grab(s.page));
    console.log(out);
    i++;
  }
  if (o.tile) {
    const cols = Math.min(Number(o.tile), tiles.length), out = o.out ?? join(root, '.forge', id, 'look.jpg');
    mkdirSync(dirname(out), { recursive: true });
    await sharp({ create: { width: cols * width, height: Math.ceil(tiles.length / cols) * height, channels: 3, background: '#000' } })
      .composite(tiles.map((input, k) => ({ input, left: (k % cols) * width, top: Math.floor(k / cols) * height })))
      .jpeg({ quality: 88 })
      .toFile(out);
    console.log(out);
  }
  console.log(`${info.backend}, ${((Date.now() - t0) / 1000).toFixed(1)}s`);
} finally {
  if (s.errors.length) console.log('browser log:\n' + [...new Set(s.errors)].slice(0, 12).join('\n'));
  await s.close();
}
