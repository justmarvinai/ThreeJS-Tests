/**
 * Model next to its reference image, scaled to the same height, plus the model's
 * outline drawn over the reference. The main check while modelling.
 *
 *   npm run compare -- <id> [--view front|side|back] [--ref path.png] [--crop x,y,w,h]
 *                      [--az 0] [--el 2] [--clip A-Pose] [--t 0] [--light mittag] [--part 0,0,1,0.4]
 *
 * --crop cuts one figure out of a sheet (pixels of the reference), --part zooms into
 * a region of both pictures (fractions x,y,w,h). --tolerance (default 28) is how far a pixel
 * must differ from the backdrop to count as figure. Output: .forge/<id>/compare.png
 */
import { existsSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import sharp from 'sharp';
import { grab, open, root } from './browser.mjs';

const keys = ['tolerance', 'view', 'ref', 'crop', 'az', 'el', 'clip', 't', 'light', 'part'];
const { values: o, positionals } = parseArgs({ allowPositionals: true, options: Object.fromEntries(keys.map((k) => [k, { type: 'string' }])) });
const id = positionals[0];
if (!id) throw new Error('usage: npm run compare -- <id> [options]');
const dir = join(root, 'library', 'assets', id);
const meta = JSON.parse(readFileSync(join(dir, 'asset.json'), 'utf8'));
const stats = JSON.parse(readFileSync(join(dir, 'model.json'), 'utf8'));
const entry = meta.references?.find((r) => !o.view || r.view === o.view) ?? meta.references?.[0];
const ref = o.ref ?? (entry && join(dir, 'reference', entry.file));
if (!ref || !existsSync(ref)) throw new Error('no reference image: add one to asset.json "references" or pass --ref');
const view = o.view ?? entry?.view ?? 'front';
const az = Number(o.az ?? { front: 0, side: 90, back: 180 }[view] ?? 0);
const clip = o.clip ?? stats.clips.find((c) => /-Pose$/.test(c.name))?.name ?? meta.defaultClip;
const H = 1000;

/** Cut the figure out of its plain backdrop, scale it to height H; returns picture and mask. */
async function figure(input, tolerance) {
  const { data, info } = await sharp(input).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  const { width: w, height: h } = info;
  const clear = data[3] < 128; // transparent backdrop
  const solid = (i) => (clear ? data[i + 3] > 128 : Math.hypot(data[i] - data[0], data[i + 1] - data[1], data[i + 2] - data[2]) > tolerance);
  const mask = Buffer.alloc(w * h), cols = new Uint32Array(w), rows = new Uint32Array(h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (solid((y * w + x) * 4)) (mask[y * w + x] = 255, cols[x]++, rows[y]++);
  // a few stray pixels (dust, sparks, compression) do not count
  const first = (a) => a.findIndex((n) => n > 3), last = (a) => a.findLastIndex((n) => n > 3);
  const box = { left: first(cols), top: first(rows), width: last(cols) - first(cols) + 1, height: last(rows) - first(rows) + 1 };
  if (box.left < 0) throw new Error('no figure found: is the backdrop plain? try --tolerance');
  const png = await sharp(await sharp(input).extract(box).png().toBuffer()).resize({ height: H }).png().toBuffer();
  const m = await sharp(await sharp(mask, { raw: { width: w, height: h, channels: 1 } }).extract(box).png().toBuffer()).resize({ height: H }).extractChannel(0).raw().toBuffer({ resolveWithObject: true });
  return { png, mask: m.data, width: m.info.width };
}
let source = await sharp(ref).png().toBuffer();
if (o.crop) {
  const [x, y, w, h] = o.crop.split(',').map(Number);
  source = await sharp(source).extract({ left: x, top: y, width: w, height: h }).png().toBuffer();
}
const want = await figure(source, Number(o.tolerance ?? 28));

const s = await open({ width: 1100, height: 1100 });
let shot;
try {
  await s.page.evaluate(async ([id, c]) => {
    const { api } = window;
    await api.load(id);
    if (c.light) api.stage.setLight(c.light);
    api.stage.setCutout(true);
    api.stage.setEffects(false); // floating sparks would widen the outline
    api.stage.frame({ azimuth: c.az, elevation: c.el });
    await api.run(c.clip, c.t);
  }, [id, { az, el: Number(o.el ?? 2), clip, t: Number(o.t ?? 0), light: o.light }]);
  shot = await grab(s.page);
} finally {
  await s.close();
}
const have = await figure(shot, 0);

// slide the model sideways to where both masks overlap best
let shift = 0, best = -1;
const span = Math.round(Math.max(want.width, have.width) / 2);
for (let dx = -span; dx <= span; dx += 2) {
  let both = 0;
  for (let y = 4; y < H; y += 8) for (let x = 0; x < have.width; x += 4) {
    const q = x + dx;
    if (q >= 0 && q < want.width && have.mask[y * have.width + x] > 127 && want.mask[y * want.width + q] > 127) both++;
  }
  if (both > best) (best = both, shift = dx);
}
const x0 = Math.min(0, shift), W = Math.max(want.width, shift + have.width) - x0 + 40;
const refX = 20 - x0, modelX = refX + shift;

// outline of the model: just outside its mask
const line = Buffer.alloc(W * (H + 12) * 4);
const inside = (x, y) => x >= 0 && y >= 0 && x < have.width && y < H && have.mask[y * have.width + x] > 127;
let same = 0, any = 0;
for (let y = 0; y < H + 12; y++) for (let x = 0; x < W; x++) {
  const mx = x - modelX, my = y - 6, rx = x - refX;
  const m = inside(mx, my), r = my >= 0 && my < H && rx >= 0 && rx < want.width && want.mask[my * want.width + rx] > 127;
  if (m && r) same++;
  if (m || r) any++;
  if (m) continue;
  let near = false;
  for (let v = -2; v <= 2 && !near; v++) for (let q = -2; q <= 2; q++) if (inside(mx + q, my + v)) { near = true; break; }
  if (near) line.set([230, 0, 120, 255], (y * W + x) * 4);
}
const outline = await sharp(line, { raw: { width: W, height: H + 12, channels: 4 } }).png().toBuffer();
const tile = (layers) => sharp({ create: { width: W, height: H + 12, channels: 4, background: '#ffffff' } }).composite(layers).png().toBuffer();
let tiles = await Promise.all([
  tile([{ input: want.png, left: refX, top: 6 }]),
  tile([{ input: have.png, left: modelX, top: 6 }]),
  tile([{ input: want.png, left: refX, top: 6 }, { input: outline, left: 0, top: 0 }]),
]);
let [tw, th] = [W, H + 12];
if (o.part) {
  const [x, y, w, h] = o.part.split(',').map(Number);
  const box = { left: Math.round(x * tw), top: Math.round(y * th), width: Math.round(w * tw), height: Math.round(h * th) };
  tiles = await Promise.all(tiles.map((t) => sharp(t).extract(box).resize({ height: H }).png().toBuffer()));
  ({ width: tw, height: th } = await sharp(tiles[0]).metadata());
}
const out = join(root, '.forge', id, 'compare.png');
mkdirSync(join(root, '.forge', id), { recursive: true });
await sharp({ create: { width: tw * 3, height: th, channels: 4, background: '#fff' } }).composite(tiles.map((input, i) => ({ input, left: i * tw, top: 0 }))).png().toFile(out);
console.log(`${out}\nsilhouette match ${((same / any) * 100).toFixed(1)}%, width/height: reference ${(want.width / H).toFixed(3)}, model ${(have.width / H).toFixed(3)} (${clip}, azimuth ${az})`);
