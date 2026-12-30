import { useDeferredValue, useMemo, useState, type CSSProperties, type PointerEvent } from 'react';
import { Search } from 'lucide-react';
import { assets, kindLabel, rarityLabel, styleById, styles } from '../catalog/catalog';
import type { AssetEntry, AssetKind, Rarity } from '../catalog/types';
import { Link } from './router';
import './library.css';

/** frames in turntable.webp, see tools/thumbs.mjs */
const FRAMES = 24;
const RARITIES = Object.keys(rarityLabel) as Rarity[];

const statusLabel = { wip: 'In Arbeit', review: 'Wartet auf dein Urteil', approved: 'Abgenommen' } as const;
const styleStatus = { probe: 'Im Test', favorit: 'Favorit', verworfen: 'Verworfen' } as const;

function Niche({ asset, large }: { asset: AssetEntry; large: boolean }) {
  const [frame, setFrame] = useState<number | null>(null);
  const turn = (e: PointerEvent<HTMLElement>) => {
    if (e.pointerType === 'touch' || !asset.turntable) return;
    const r = e.currentTarget.getBoundingClientRect();
    const k = (e.clientX - r.left) / r.width;
    // the middle of the niche shows the resting angle, one sweep is a full turn
    setFrame((Math.round((k - 0.5) * FRAMES) + FRAMES) % FRAMES);
  };
  const n = asset.stats.clips.length;
  return (
    <li className={['niche', large && 'large', asset.hero?.rarity].filter(Boolean).join(' ')} style={{ '--paint': asset.niche } as CSSProperties}>
      <Link href={`/modell/${asset.id}`} onPointerMove={turn} onPointerLeave={() => setFrame(null)}>
        <span className="box">
          {asset.thumb && <img src={asset.thumb} alt="" className={frame === null ? '' : 'away'} />}
          {asset.turntable && (
            <span
              className={frame === null ? 'turntable away' : 'turntable'}
              style={{ backgroundImage: `url(${asset.turntable})`, backgroundPosition: `${((frame ?? 0) / (FRAMES - 1)) * 100}% 0` }}
            />
          )}
        </span>
        <span className="plate">
          {asset.hero && (
            <span className="tier" aria-hidden>
              {Array.from({ length: RARITIES.indexOf(asset.hero.rarity) + 1 }, (_, i) => <i key={i} />)}
            </span>
          )}
          <strong>{asset.name}</strong>
          <span>
            {asset.hero ? `${rarityLabel[asset.hero.rarity]}er Held` : kindLabel[asset.kind][0]}, {n} {n === 1 ? 'Animation' : 'Animationen'}
          </span>
        </span>
        <span className={`state ${asset.status}`}>{statusLabel[asset.status]}</span>
      </Link>
    </li>
  );
}

export function Library() {
  const [kind, setKind] = useState<AssetKind | 'all'>('all');
  const [tier, setTier] = useState<Rarity | null>(null);
  const [query, setQuery] = useState('');
  const needle = useDeferredValue(query.trim().toLowerCase());

  const kinds = useMemo(() => (Object.keys(kindLabel) as AssetKind[]).map((k) => ({ k, n: assets.filter((a) => a.kind === k).length })).filter((x) => x.n), []);
  const tiers = useMemo(() => RARITIES.map((r) => ({ r, n: assets.filter((a) => a.hero?.rarity === r).length })).filter((x) => x.n), []);
  const shown = assets.filter(
    (a) => (kind === 'all' || a.kind === kind) && (!tier || a.hero?.rarity === tier) && (!needle || [a.name, a.summary, a.hero?.title ?? '', ...(a.hero?.abilities.map((x) => x.name) ?? []), ...a.tags, styleById(a.style)?.name ?? ''].some((s) => s.toLowerCase().includes(needle))),
  );
  const filtered = kind !== 'all' || !!tier || !!needle;
  // the newest model gets the big compartment; empty ones complete the last shelf
  const cells = filtered ? shown.length : shown.length + 3;
  const empty = filtered ? 0 : ((4 - (cells % 4)) % 4) || 4;

  return (
    <div className="library">
      <header>
        <h1>Vitrine</h1>
        <nav aria-label="Kategorie">
          <button aria-pressed={kind === 'all'} onClick={() => setKind('all')}>
            Alle <small>{assets.length}</small>
          </button>
          {kinds.map(({ k, n }) => (
            <button key={k} aria-pressed={kind === k} onClick={() => setKind(k)}>
              {kindLabel[k][1]} <small>{n}</small>
            </button>
          ))}
        </nav>
        <label className="search">
          <Search size={16} aria-hidden />
          <input type="search" placeholder="Name, Stil oder Stichwort" value={query} onChange={(e) => setQuery(e.target.value)} aria-label="Modelle suchen" />
        </label>
        {tiers.length > 1 && (
          <nav className="tiers" aria-label="Seltenheit">
            {tiers.map(({ r, n }) => (
              <button key={r} aria-pressed={tier === r} onClick={() => setTier(tier === r ? null : r)} style={{ '--tier': `var(--${r})` } as CSSProperties}>
                <i aria-hidden />
                {rarityLabel[r]} <small>{n}</small>
              </button>
            ))}
          </nav>
        )}
      </header>

      <main>
        {shown.length ? (
          <ul className="cabinet">
            {shown.map((a, i) => (
              <Niche key={a.id} asset={a} large={!filtered && i === 0} />
            ))}
            {Array.from({ length: empty }, (_, i) => (
              <li key={i} className="niche vacant" aria-hidden={i > 0}>
                <span className="box">{i === 0 && <span>Platz für dein nächstes Bild</span>}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="nothing">
            Kein Modell passt dazu.{' '}
            <button className="link" onClick={() => (setQuery(''), setKind('all'), setTier(null))}>
              Filter zurücksetzen
            </button>
          </p>
        )}

        <section className="styles" aria-labelledby="styles">
          <h2 id="styles">Stile</h2>
          {styles.map((s) => {
            const members = assets.filter((a) => a.style === s.id);
            return (
              <article key={s.id}>
                <div className="swatches" aria-hidden>
                  {s.palette.map((c) => (
                    <span key={c.hex} style={{ background: c.hex }} title={`${c.name} ${c.hex}`} />
                  ))}
                </div>
                <h3>
                  {s.name} <span className={`verdict ${s.status}`}>{styleStatus[s.status]}</span>
                </h3>
                <p>{s.verdict ?? s.summary}</p>
                <ul>
                  {s.rules.map((r) => (
                    <li key={r}>{r}</li>
                  ))}
                </ul>
                <p className="members">
                  {members.map((a, i) => (
                    <span key={a.id}>
                      {i > 0 && ', '}
                      <Link href={`/modell/${a.id}`}>{a.name}</Link>
                    </span>
                  ))}
                </p>
              </article>
            );
          })}
        </section>
      </main>
    </div>
  );
}
