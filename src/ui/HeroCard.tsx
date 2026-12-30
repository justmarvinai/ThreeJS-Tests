import { rarityLabel } from '../catalog/catalog';
import type { AssetEntry, Hero } from '../catalog/types';

const NUMERALS = ['I', 'II', 'III', 'IV', 'V', 'VI'];

/** Who the hero is in the game, and the abilities as buttons: pressing one plays its clip. */
export function HeroCard({ asset, hero, clip, play, ready }: { asset: AssetEntry; hero: Hero; clip: string; play: (name: string) => void; ready: boolean }) {
  return (
    <section className={`hero ${hero.rarity}`} aria-label={`Fähigkeiten von ${asset.name}`}>
      <header>
        <h2>{hero.title}</h2>
        <p><b>{rarityLabel[hero.rarity]}</b> {hero.role}, {hero.faction}</p>
      </header>
      <ol>
        {hero.abilities.map((a, i) => (
          <li key={a.clip}>
            <button type="button" aria-pressed={clip === a.clip} disabled={!ready} onClick={() => play(a.clip)}>
              <i aria-hidden>{NUMERALS[i]}</i>
              <span>
                <strong>{a.name}</strong>
                <small>{a.cooldown ? `Alle ${a.cooldown} Runden` : 'Grundangriff'}</small>
              </span>
            </button>
            {clip === a.clip && <p>{a.text}</p>}
          </li>
        ))}
      </ol>
    </section>
  );
}
