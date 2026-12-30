import type { AssetEntry, AssetMeta, ModelStats, StyleEntry, Rarity } from './types';

const metas = import.meta.glob<AssetMeta>('/library/assets/*/asset.json', { eager: true, import: 'default' });
const stats = import.meta.glob<ModelStats>('/library/assets/*/model.json', { eager: true, import: 'default' });
const models = import.meta.glob<string>('/library/assets/*/model.glb', { eager: true, query: '?url', import: 'default' });
const thumbs = import.meta.glob<string>('/library/assets/*/{thumb,turntable}.webp', { eager: true, query: '?url', import: 'default' });
const refs = import.meta.glob<string>('/library/assets/*/reference/*.{png,jpg,jpeg,webp}', { eager: true, query: '?url', import: 'default' });
const styleFiles = import.meta.glob<Omit<StyleEntry, 'id'>>('/library/styles/*.json', { eager: true, import: 'default' });

export const assets: AssetEntry[] = Object.entries(metas)
  .flatMap(([path, meta]) => {
    const dir = path.slice(0, path.lastIndexOf('/'));
    const model = models[`${dir}/model.glb`];
    const stat = stats[`${dir}/model.json`];
    if (!model || !stat) return [];
    return [
      {
        ...meta,
        id: dir.split('/').at(-1)!,
        model,
        stats: stat,
        thumb: thumbs[`${dir}/thumb.webp`],
        turntable: thumbs[`${dir}/turntable.webp`],
        referenceUrls: (meta.references ?? []).flatMap((r) => {
          const url = refs[`${dir}/reference/${r.file}`];
          return url ? [{ url, view: r.view, note: r.note }] : [];
        }),
      },
    ];
  })
  .sort((a, b) => b.added.localeCompare(a.added) || a.name.localeCompare(b.name));

export const styles: StyleEntry[] = Object.entries(styleFiles).map(([path, s]) => ({
  ...s,
  id: path.split('/').at(-1)!.replace('.json', ''),
}));

export const assetById = (id: string) => assets.find((a) => a.id === id);
export const styleById = (id: string) => styles.find((s) => s.id === id);

export const rarityLabel: Record<Rarity, string> = { common: 'Gewöhnlich', uncommon: 'Ungewöhnlich', rare: 'Selten', epic: 'Episch', legendary: 'Legendär' };
export const kindLabel: Record<AssetEntry['kind'], [one: string, many: string]> = {
  character: ['Charakter', 'Charaktere'],
  monster: ['Monster', 'Monster'],
  prop: ['Prop', 'Props'],
  environment: ['Umgebung', 'Umgebungen'],
};
