/** node tools/montage.mjs out.png a.png b.png ... : contact sheet, at most 4 per row. */
import sharp from 'sharp';
const [out, ...files] = process.argv.slice(2);
const imgs = await Promise.all(files.map((f) => sharp(f).metadata()));
const w = Math.max(...imgs.map((i) => i.width)), h = Math.max(...imgs.map((i) => i.height));
const cols = Math.min(files.length, 4), rows = Math.ceil(files.length / cols);
await sharp({ create: { width: w * cols, height: h * rows, channels: 4, background: '#222' } })
  .composite(files.map((input, i) => ({ input, left: (i % cols) * w, top: Math.floor(i / cols) * h })))
  .png().toFile(out);
