/** Every asset in the library must be complete and refer only to things that exist. */
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import { beforeAll, describe, expect, it } from 'vitest';
import type { AssetMeta, ModelStats, StyleEntry } from '../src/catalog/types';
import { lights } from '../src/engine/lights';

const root = join(import.meta.dirname, '..', 'library');
const json = <T>(p: string) => JSON.parse(readFileSync(p, 'utf8')) as T;
const ids = readdirSync(join(root, 'assets'));
const styles = readdirSync(join(root, 'styles')).map((f) => f.replace('.json', ''));
const hex = /^#[0-9a-f]{6}$/i;

describe.each(styles)('style %s', (id) => {
  const s = json<StyleEntry>(join(root, 'styles', `${id}.json`));
  it('is complete', () => {
    expect(s.name).toBeTruthy();
    expect(['probe', 'favorit', 'verworfen']).toContain(s.status);
    expect(s.rules.length).toBeGreaterThan(0);
    for (const c of s.palette) expect(c.hex).toMatch(hex);
  });
});

describe.each(ids)('asset %s', (id) => {
  const dir = join(root, 'assets', id);
  const meta = json<AssetMeta>(join(dir, 'asset.json'));
  const stats = json<ModelStats>(join(dir, 'model.json'));
  const clips = new Map(stats.clips.map((c) => [c.name, c]));
  let nodes: string[] = [];
  let animations: string[] = [];
  let materials: string[] = [];

  beforeAll(async () => {
    await MeshoptDecoder.ready;
    const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
    const g = (await io.read(join(dir, 'model.glb'))).getRoot();
    nodes = g.listNodes().map((n) => n.getName());
    animations = g.listAnimations().map((a) => a.getName());
    materials = g.listMaterials().map((m) => m.getName().replace(/\.\d+$/, ''));
  });

  it('has readable metadata', () => {
    expect(id).toMatch(/^[a-z0-9-]+$/);
    expect(meta.name && meta.summary).toBeTruthy();
    expect(['character', 'monster', 'prop', 'environment']).toContain(meta.kind);
    expect(['wip', 'review', 'approved']).toContain(meta.status);
    expect(meta.added).toMatch(/^\d{4}-\d\d-\d\d(T\d\d:\d\d)?$/);
    expect(meta.niche).toMatch(hex);
    expect(styles).toContain(meta.style);
    expect(lights.map((l) => l.id)).toContain(meta.light);
  });

  it('ships its library pictures', () => {
    for (const f of ['thumb.webp', 'turntable.webp']) expect(existsSync(join(dir, f)), f).toBe(true);
    for (const r of meta.references ?? []) expect(existsSync(join(dir, 'reference', r.file)), r.file).toBe(true);
  });

  it('stays light enough for the web', () => {
    expect(statSync(join(dir, 'model.glb')).size).toBe(stats.bytes);
    expect(stats.bytes).toBeLessThan(3 * 1024 * 1024);
    expect(stats.triangles).toBeLessThan(60_000);
  });

  it('contains the clips it lists', () => {
    expect([...animations].sort()).toEqual([...clips.keys()].sort());
    expect(clips.has(meta.defaultClip)).toBe(true);
    const mentioned = [...Object.keys(meta.after ?? {}), ...Object.values(meta.after ?? {}), ...Object.keys(meta.clipNotes ?? {}), ...Object.keys(meta.events ?? {})];
    for (const c of mentioned) if (c !== 'hold') expect(clips.has(c), `clip ${c}`).toBe(true);
    if (meta.portrait) expect(clips.has(meta.portrait.clip ?? meta.defaultClip)).toBe(true);
  });

  it('anchors effects to existing bones, inside the clip', () => {
    const anchor = (a: unknown, what: string) => typeof a === 'string' && expect(nodes, what).toContain(a);
    for (const fx of meta.vfx ?? []) {
      if ('at' in fx) anchor(fx.at, `${fx.type} at ${fx.at}`);
      if ('scaleBy' in fx && fx.scaleBy) anchor(fx.scaleBy, `${fx.type} scaleBy`);
    }
    for (const [clip, list] of Object.entries(meta.events ?? {})) for (const e of list) {
      expect(e.t, `${clip} ${e.fx}`).toBeLessThanOrEqual(clips.get(clip)!.duration);
      if ('at' in e) anchor(e.at, `${clip} ${e.fx} at ${e.at}`);
      if ('to' in e && e.fx !== 'trail') anchor(e.to, `${clip} ${e.fx} to ${e.to}`);
      if (e.fx === 'trail') [e.from, e.to].forEach((n) => anchor(n, `${clip} trail ${n}`));
    }
  });

  it('plays a clip for every ability of a hero', () => {
    if (!meta.hero) return;
    for (const a of meta.hero.abilities) {
      expect(a.name && a.text).toBeTruthy();
      expect(clips.has(a.clip), `clip ${a.clip}`).toBe(true);
    }
    // basic attack included; the first ability is the basic attack and has no cooldown
    const [least, most] = { common: [2, 2], uncommon: [2, 2], rare: [3, 3], epic: [3, 4], legendary: [4, 4] }[meta.hero.rarity];
    expect(meta.hero.abilities.length).toBeGreaterThanOrEqual(least);
    expect(meta.hero.abilities.length).toBeLessThanOrEqual(most);
    expect(meta.hero.abilities[0].cooldown).toBeUndefined();
    for (const a of meta.hero.abilities.slice(1)) expect(a.cooldown, a.name).toBeGreaterThan(1);
  });

  it('uses only materials the engine knows', () => {
    const src = readFileSync(join(root, '..', 'src', 'engine', 'materials.ts'), 'utf8');
    for (const m of materials) expect(src, m).toMatch(new RegExp(`\\n  ${m}: \\{`));
  });
});
