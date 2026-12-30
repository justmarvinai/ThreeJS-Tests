/**
 * Library pictures: thumb.webp and turntable.webp (24 angles), both on a transparent ground.
 *
 *   npm run thumbs -- <id|all> [--clip Idle] [--t 0.8] [--az 28]
 *
 * A pose for the thumbnail can be fixed in asset.json: "portrait": { "clip": "Opened", "t": 0, "azimuth": 24 }
 */
import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import sharp from 'sharp';
import { grab, open, root } from './browser.mjs';

const FRAMES = 24, CELL = 320, THUMB = 720, RENDER = 720;
const { values: o, positionals } = parseArgs({ allowPositionals: true, options: { clip: { type: 'string' }, t: { type: 'string' }, az: { type: 'string' } } });
const dir = join(root, 'library', 'assets');
const ids = positionals[0] === 'all' ? readdirSync(dir).filter((d) => existsSync(join(dir, d, 'model.glb'))) : positionals;
if (!ids.length) throw new Error('usage: npm run thumbs -- <id|all>');

/** smallest box around everything visible, over all frames */
async function bounds(frames) {
  let x0 = RENDER, y0 = RENDER, x1 = 0, y1 = 0;
  for (const f of frames) {
    const { data, info } = await sharp(f).ensureAlpha().extractChannel(3).raw().toBuffer({ resolveWithObject: true });
    // count per row and column, so that single floating sparks do not widen the box
    const cols = new Uint16Array(info.width), rows = new Uint16Array(info.height);
    for (let y = 0; y < info.height; y++) for (let x = 0; x < info.width; x++) {
      if (data[y * info.width + x] > 200) (cols[x]++, rows[y]++);
    }
    // from there on outwards as long as something is there: thin tips belong to the model
    const first = (a) => { let i = a.findIndex((n) => n > 5); while (i > 0 && a[i - 1]) i--; return i; };
    const last = (a) => { let i = a.findLastIndex((n) => n > 5); while (i < a.length - 1 && a[i + 1]) i++; return i; };
    x0 = Math.min(x0, first(cols));
    x1 = Math.max(x1, last(cols));
    y0 = Math.min(y0, first(rows));
    y1 = Math.max(y1, last(rows));
  }
  return { x0, y0, x1, y1 };
}

async function shoot(id) {
  const meta = JSON.parse(readFileSync(join(dir, id, 'asset.json'), 'utf8'));
  const pose = { clip: meta.defaultClip, t: 0.8, azimuth: 28, elevation: 7, ...meta.portrait };
  if (o.clip) pose.clip = o.clip;
  if (o.t) pose.t = Number(o.t);
  if (o.az) pose.azimuth = Number(o.az);
  const s = await open({ width: RENDER, height: RENDER });
  try {
    await s.page.evaluate(async ([id, p]) => {
      const { api } = window;
      await api.load(id);
      // the picture is cut to the figure anyway: no stepping back for clips that reach far
      delete api.stage.model.asset.reach;
      api.stage.setCutout(true);
      api.stage.frame({ azimuth: p.azimuth, elevation: p.elevation });
      api.warm(3);
      await api.run(p.clip, p.t);
    }, [id, pose]);
    const frames = [];
    for (let i = 0; i < FRAMES; i++) {
      await s.page.evaluate(([a, e, zoom]) => window.api.stage.frame({ azimuth: a, elevation: e, zoom }), [pose.azimuth + (i * 360) / FRAMES, pose.elevation, 0.86]);
      frames.push(await grab(s.page));
    }
    const b = await bounds(frames);
    // square cell, model centred on its axis and standing on the lower edge
    const half = Math.max(RENDER / 2 - b.x0, b.x1 - RENDER / 2);
    const side = Math.ceil(Math.max(half * 2, b.y1 - b.y0 + 1));
    const cell = async (png, size) => {
      const bottom = b.y1 + 1, left = Math.round(RENDER / 2 - side / 2), top = bottom - side;
      const pad = { left: Math.max(-left, 0), top: Math.max(-top, 0), right: Math.max(left + side - RENDER, 0), bottom: 0, background: '#0000' };
      const big = await sharp(png).extend(pad).png().toBuffer();
      return sharp(big).extract({ left: left + pad.left, top: top + pad.top, width: side, height: side }).resize(size, size).png().toBuffer();
    };
    const cells = await Promise.all(frames.map((f) => cell(f, CELL)));
    await sharp({ create: { width: CELL * FRAMES, height: CELL, channels: 4, background: '#0000' } })
      .composite(cells.map((input, i) => ({ input, left: i * CELL, top: 0 })))
      .webp({ quality: 78, alphaQuality: 85, effort: 5 })
      .toFile(join(dir, id, 'turntable.webp'));
    writeFileSync(join(dir, id, 'thumb.webp'), await sharp(await cell(frames[0], THUMB)).webp({ quality: 88, effort: 5 }).toBuffer());
    console.log(`${id}: thumb and turntable written`);
  } finally {
    if (s.errors.length) console.log([...new Set(s.errors)].slice(0, 6).join('\n'));
    await s.close();
  }
}
const done = await Promise.allSettled(ids.map(shoot));
for (const d of done) if (d.status === 'rejected') console.error(d.reason.message);
process.exit(done.some((d) => d.status === 'rejected') ? 1 : 0);
