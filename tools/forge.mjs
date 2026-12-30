/**
 * Build assets end to end: Blender (forge/build.py) -> optimised GLB + stats.
 *
 *   npm run forge -- moosgolem                 full build
 *   npm run forge -- moosgolem --draft --sheet preview only, no GLB
 *   npm run forge -- all                       every asset, in parallel
 */
import { spawn } from 'node:child_process';
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, meshopt, prune, resample, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';

const root = resolve(import.meta.dirname, '..');
const assets = join(root, 'library', 'assets');
const args = process.argv.slice(2);
const values = new Set(['rest', 'clips']);
let ids = args.filter((a) => !a.startsWith('--') && !values.has(a));
const flags = args.filter((a) => a.startsWith('--') || values.has(a));
if (ids[0] === 'all') ids = readdirSync(assets).filter((d) => existsSync(join(assets, d, 'build.py')));
if (!ids.length) {
  console.error('usage: npm run forge -- <id|all> [--draft] [--audit] [--sheet [rest|clips]]');
  process.exit(1);
}

const python = join(root, '.venv', 'bin', 'python');
if (!existsSync(python)) {
  console.error('No .venv. Run: python3 -m venv .venv && .venv/bin/pip install -r forge/requirements.txt');
  process.exit(1);
}

const run = (id) =>
  new Promise((ok, fail) => {
    const p = spawn(python, ['forge/build.py', id, ...flags], { cwd: root });
    let log = '';
    p.stdout.on('data', (d) => (log += d));
    p.stderr.on('data', (d) => (log += d));
    p.on('close', (code) => {
      const noise = /Saved:|^\s*$|Draco is not available|MeshOptimizer is not available|INFO/;
      const text = log.split('\n').filter((l) => !noise.test(l)).join('\n');
      if (code) fail(new Error(`${id}: Blender exited with ${code}\n${text}`));
      else ok(text);
    });
  });

/** A track that never leaves the rest pose says nothing: the mixer shows the rest pose anyway. */
const dropResting = () => (doc) => {
  for (const clip of doc.getRoot().listAnimations()) {
    for (const channel of clip.listChannels()) {
      const node = channel.getTargetNode();
      const rest = { translation: node?.getTranslation(), rotation: node?.getRotation(), scale: node?.getScale() }[channel.getTargetPath()];
      const out = channel.getSampler()?.getOutput()?.getArray();
      if (!rest || !out) continue;
      const n = rest.length;
      // q and -q are the same rotation
      const same = (i, sign) => rest.every((v, k) => Math.abs(out[i + k] - v * sign) < 1e-5);
      let still = true;
      for (let i = 0; i < out.length && still; i += n) still = same(i, 1) || (n === 4 && same(i, -1));
      if (still) channel.dispose();
    }
    const used = new Set(clip.listChannels().map((c) => c.getSampler()));
    for (const sampler of clip.listSamplers()) if (!used.has(sampler)) sampler.dispose();
  }
};

async function optimise(id) {
  await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
  const io = new NodeIO()
    .registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
  const doc = await io.read(join(root, '.forge', id, 'raw.glb'));
  await doc.transform(
    dedup(),
    weld(),
    dropResting(),
    resample({ tolerance: 2e-5 }),
    prune({ keepAttributes: true, keepLeaves: true }),
    // linear colour needs more than 8 bits, they band visibly in the shadows; 12 are enough
    meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeNormal: 10, quantizeColor: 12, quantizeWeight: 8 }),
  );
  const out = join(assets, id, 'model.glb');
  await io.write(out, doc);
  const stats = JSON.parse(readFileSync(join(root, '.forge', id, 'stats.json'), 'utf8'));
  const { triangles, bones, materials, size, clips } = stats;
  const bytes = statSync(out).size;
  writeFileSync(join(assets, id, 'model.json'), JSON.stringify({ triangles, bones, materials, size, bytes, clips }, null, 2) + '\n');
  return `${id}: ${triangles} tris, ${bones} bones, ${clips.length} clips, ${(bytes / 1024).toFixed(0)} KB`;
}

const results = await Promise.allSettled(
  ids.map(async (id) => {
    const log = await run(id);
    console.log(log);
    if (!flags.includes('--draft')) console.log(await optimise(id));
  }),
);
const failed = results.filter((r) => r.status === 'rejected');
failed.forEach((f) => console.error(f.reason.message));
process.exit(failed.length ? 1 : 0);
