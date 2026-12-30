import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, type CSSProperties, type ReactNode } from 'react';
import { ArrowLeft, Camera, ChevronLeft, ChevronRight, Image as ImageIcon, MessageSquareText, Pause, Play, Repeat, SlidersHorizontal, Sparkles, X } from 'lucide-react';
import { assets, kindLabel, styleById } from '../catalog/catalog';
import type { AssetEntry } from '../catalog/types';
import { lights } from '../engine/lights';
import { inspections, looks, type InspectId, type LookId } from '../engine/looks';
import { Stage, type Quality } from '../engine/Stage';
import { Feedback, type FeedbackContext } from './Feedback';
import { HeroCard } from './HeroCard';
import { Link } from './router';
import './viewer.css';

const nf = new Intl.NumberFormat('de-DE');
const metres = (x: number) => (x < 1 ? `${Math.round(x * 100)} cm` : `${x.toLocaleString('de-DE', { maximumFractionDigits: 2 })} m`);
const seconds = (x: number) => x.toLocaleString('de-DE', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const FRAME = 1 / 30;

function Choice<T extends string>({ label, options, value, onChange }: { label: string; options: { id: T; name: string; hint?: string; swatch?: string }[]; value: T; onChange: (v: T) => void }) {
  return (
    <fieldset className="choice">
      <legend>{label}</legend>
      <div>
        {options.map((o) => (
          <button key={o.id} type="button" aria-pressed={value === o.id} title={o.hint} onClick={() => onChange(o.id)}>
            {o.swatch && <i style={{ background: o.swatch }} aria-hidden />}
            {o.name}
          </button>
        ))}
      </div>
    </fieldset>
  );
}

function Toggle({ on, set, children, hint }: { on: boolean; set: (v: boolean) => void; children: ReactNode; hint?: string }) {
  return (
    <label className="toggle" title={hint}>
      <span>{children}</span>
      <input type="checkbox" role="switch" checked={on} onChange={(e) => set(e.target.checked)} />
    </label>
  );
}

export function Viewer({ asset }: { asset: AssetEntry }) {
  const q = useMemo(() => new URLSearchParams(location.search), []);
  const calm = useMemo(() => matchMedia('(prefers-reduced-motion: reduce)').matches, []);
  const holder = useRef<HTMLDivElement>(null);
  const dock = useRef<HTMLDivElement>(null);
  const side = useRef<HTMLElement>(null);
  const scrub = useRef<HTMLInputElement>(null);
  const clock = useRef<HTMLSpanElement>(null);
  const stage = useRef<Stage | null>(null);

  const [phase, setPhase] = useState<'loading' | 'ready' | 'failed'>('loading');
  const [problem, setProblem] = useState('');
  const [clip, setClip] = useState(asset.defaultClip);
  const [paused, setPaused] = useState(false);
  const [repeat, setRepeat] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [look, setLook] = useState<LookId>((looks.find((l) => l.id === q.get('look'))?.id ?? 'original') as LookId);
  const [light, setLight] = useState(lights.find((l) => l.id === q.get('light'))?.id ?? asset.light);
  const [inspect, setInspect] = useState<InspectId>('none');
  const [skeleton, setSkeleton] = useState(false);
  const [effects, setEffects] = useState(true);
  const [turntable, setTurntable] = useState(false);
  const [quality, setQuality] = useState<Quality | 'auto'>(() => (['hoch', 'mittel', 'spar'] as const).find((x) => x === q.get('quality')) ?? 'auto');
  const [info, setInfo] = useState({ backend: '', quality: '' as Quality | '' });
  const [panel, setPanel] = useState(() => matchMedia('(min-width: 1000px)').matches);
  const [reference, setReference] = useState(false);
  const [feedback, setFeedback] = useState<FeedbackContext | null>(null);
  const [bare, setBare] = useState(false);

  // ---------------------------------------------------------------- stage
  useEffect(() => {
    // a canvas can only ever hold one kind of context, so every mount gets a new one
    const canvas = document.createElement('canvas');
    canvas.setAttribute('aria-label', `3D-Ansicht: ${asset.name}. Ziehen dreht, Mausrad oder zwei Finger zoomen.`);
    holder.current!.append(canvas);
    let gone = false;
    let mine: Stage | null = null;
    (async () => {
      try {
        const s = await Stage.create(canvas, { webgl: q.has('webgl'), quality: quality === 'auto' ? undefined : quality });
        if (gone) return s.dispose();
        mine = stage.current = s;
        if (import.meta.env.DEV) (window as unknown as { stage: Stage }).stage = s;
        let seen = '';
        s.onState = (st) => {
          const k = st.duration > 0.05 ? st.time / st.duration : 0;
          if (scrub.current && document.activeElement !== scrub.current) scrub.current.value = String(st.time);
          scrub.current?.style.setProperty('--k', String(k));
          if (clock.current) clock.current.textContent = `${seconds(st.time)} / ${seconds(st.duration)} s`;
          const now = `${st.clip}|${st.paused}|${st.backend}|${s.quality}`;
          if (now === seen) return;
          seen = now;
          setClip(st.clip);
          setPaused(st.paused);
          setInfo({ backend: st.backend, quality: s.quality });
        };
        s.setInsets(insets());
        await s.show(asset, !calm);
        if (gone) return;
        s.setLight(light);
        s.setLook(look);
        const first = q.get('clip');
        if (first) s.play(first);
        s.start();
        setPhase('ready');
      } catch (e) {
        if (gone) return;
        console.error(e);
        setProblem(e instanceof Error ? e.message : String(e));
        setPhase('failed');
      }
    })();
    return () => {
      gone = true;
      mine?.dispose();
      stage.current = null;
      canvas.remove();
    };
    // the stage is set up once per model; later changes go through the effects below
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [asset]);

  const insets = useCallback(() => {
    if (bare) return { right: 0, bottom: 0, top: 0 };
    const wide = innerWidth >= 1000;
    const below = panel && !wide ? side.current : dock.current;
    return { right: panel && wide ? 312 : 0, bottom: (below?.offsetHeight ?? 0) + (wide ? 34 : 8), top: wide ? 0 : 60 };
  }, [bare, panel]);

  useLayoutEffect(() => {
    const apply = () => stage.current?.setInsets(insets());
    apply();
    // on phones the settings sheet takes half the screen: fit the model into the rest
    const s = stage.current;
    if (s?.model && innerWidth < 1000) s.frame({ azimuth: s.shot.azimuth, elevation: s.shot.elevation }, true);
    addEventListener('resize', apply);
    return () => removeEventListener('resize', apply);
  }, [insets]);

  const ready = phase === 'ready';
  useEffect(() => void (ready && stage.current?.setLight(light)), [light, ready]);
  useEffect(() => void (ready && stage.current?.setLook(look)), [look, ready]);
  useEffect(() => void (ready && stage.current?.setInspect(inspect)), [inspect, ready]);
  useEffect(() => void (ready && stage.current?.setSkeleton(skeleton)), [skeleton, ready]);
  useEffect(() => void (ready && stage.current?.setEffects(effects)), [effects, ready]);
  useEffect(() => {
    if (stage.current) stage.current.turntable = turntable;
  }, [turntable, ready]);
  useEffect(() => {
    if (stage.current?.model) stage.current.model.repeat = repeat;
  }, [repeat, ready]);
  useEffect(() => {
    if (stage.current?.model) stage.current.model.speed = speed;
  }, [speed, ready]);
  // on phones the clips form one long row: keep the playing one in sight
  useEffect(() => {
    const row = dock.current?.querySelector('.clips');
    const on = row?.querySelector<HTMLElement>('[aria-pressed=true]');
    if (row && on) row.scrollTo({ left: on.offsetLeft - (row.clientWidth - on.offsetWidth) / 2, behavior: 'smooth' });
  }, [clip, ready]);
  useEffect(() => void (ready && stage.current?.fixQuality(quality === 'auto' ? null : quality)), [quality, ready]);

  // ---------------------------------------------------------------- actions
  const clips = asset.stats.clips;
  const play = useCallback((name: string) => stage.current?.play(name), []);
  const toggle = useCallback(() => {
    const s = stage.current;
    if (s?.model) s.setPaused(!s.model.paused);
  }, []);
  const step = useCallback((d: number) => {
    const s = stage.current;
    if (s?.model) s.seek(Math.min(Math.max(s.model.time + d, 0), s.model.duration));
  }, []);
  const save = async () => {
    const blob = await stage.current?.snapshot();
    if (!blob) return;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `${asset.id}-${clip.toLowerCase()}.png`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };
  const openFeedback = () => {
    const s = stage.current;
    if (!s?.model) return;
    const { azimuth: az, elevation: el, distance, target } = s.shot;
    setFeedback({ clip: s.model.clip, t: +s.model.time.toFixed(2), look, light, inspect, az, el, distance, target });
  };

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement;
      if (e.metaKey || e.ctrlKey || e.altKey || el.closest('textarea, dialog, input:not([type=range]):not([type=checkbox])')) return;
      if (e.code === 'Space' && !el.closest('button, a, input')) toggle();
      else if (e.key === 'ArrowRight' && el.tagName !== 'INPUT') step(FRAME);
      else if (e.key === 'ArrowLeft' && el.tagName !== 'INPUT') step(-FRAME);
      else if (/^[1-9]$/.test(e.key) && clips[+e.key - 1]) play(clips[+e.key - 1].name);
      else if (e.key === 'f') stage.current?.frame(undefined, true);
      else if (e.key === 'r') setTurntable((x) => !x);
      else if (e.key === 'h') setBare((x) => !x);
      else return;
      e.preventDefault();
    };
    addEventListener('keydown', key);
    return () => removeEventListener('keydown', key);
  }, [clips, play, step, toggle]);

  const at = assets.indexOf(asset);
  const prev = assets[(at - 1 + assets.length) % assets.length];
  const next = assets[(at + 1) % assets.length];
  const style = styleById(asset.style);
  const active = clips.find((c) => c.name === clip);
  const marks = (asset.events?.[clip] ?? []).filter((e) => e.fx !== 'shake');
  const ref = asset.referenceUrls[0];
  const { stats, hero } = asset;
  const card = hero && <HeroCard asset={asset} hero={hero} clip={clip} play={play} ready={ready} />;

  return (
    <main className={`viewer${bare ? ' bare' : ''}${panel ? ' open' : ''}${reference && ref ? ' split' : ''}`} style={{ '--paint': asset.niche } as CSSProperties}>
      <div className="stage" ref={holder} />
      {reference && ref && (
        <figure className="reference">
          <img src={ref.url} alt={`Vorlage für ${asset.name}`} />
        </figure>
      )}

      {phase === 'loading' && <p className="notice" role="status">{asset.name} wird aufgebaut …</p>}
      {phase === 'failed' && (
        <div className="notice failed" role="alert">
          <p>Die 3D-Ansicht konnte nicht starten. Meist hilft es, die Hardwarebeschleunigung im Browser einzuschalten oder einen aktuellen Browser zu verwenden.</p>
          <code>{problem}</code>
        </div>
      )}

      <header className="head">
        <Link href="/" className="icon" aria-label="Zur Bibliothek" title="Zur Bibliothek"><ArrowLeft size={19} /></Link>
        <div className="plate">
          <strong>{asset.name}</strong>
          <span>{kindLabel[asset.kind][0]}{style && `, Stil ${style.name}`}</span>
        </div>
        {assets.length > 1 && (
          <nav aria-label="Weitere Modelle">
            <Link href={`/modell/${prev.id}`} className="icon" aria-label={`Vorheriges: ${prev.name}`} title={prev.name}><ChevronLeft size={19} /></Link>
            <Link href={`/modell/${next.id}`} className="icon" aria-label={`Nächstes: ${next.name}`} title={next.name}><ChevronRight size={19} /></Link>
          </nav>
        )}
        <div className="tools">
          {ref && <button className="icon" aria-pressed={reference} onClick={() => setReference(!reference)} aria-label="Vorlage daneben zeigen" title="Vorlage daneben zeigen"><ImageIcon size={18} /></button>}
          <button className="icon" onClick={save} disabled={!ready} aria-label="Bild speichern" title="Bild speichern"><Camera size={18} /></button>
          <button className="icon" aria-pressed={panel} onClick={() => setPanel(!panel)} aria-label="Einstellungen" title="Einstellungen"><SlidersHorizontal size={18} /></button>
        </div>
      </header>

      <aside className="panel" ref={side} aria-label="Einstellungen" hidden={!panel}>
        <button className="icon close" onClick={() => setPanel(false)} aria-label="Einstellungen schließen"><X size={18} /></button>
        <button className="button main" onClick={openFeedback} disabled={!ready}><MessageSquareText size={17} /> Feedback geben</button>
        {card && <div className="hero-inside">{card}</div>}
        <Choice label="Look" options={looks} value={look} onChange={setLook} />
        <Choice label="Licht" options={lights.map((l) => ({ id: l.id, name: l.name, swatch: `linear-gradient(135deg, ${l.key.color} 50%, ${l.sky.horizon} 50%)` }))} value={light} onChange={setLight} />
        <fieldset className="choice">
          <legend>Kamera</legend>
          <div>
            <button type="button" onClick={() => stage.current?.frame(undefined, true)} title="Taste F">Ganz</button>
            <button type="button" onClick={() => stage.current?.frame({ azimuth: 0, elevation: 2 }, true)}>Vorne</button>
            <button type="button" onClick={() => stage.current?.frame({ azimuth: 90, elevation: 2 }, true)}>Seite</button>
            <button type="button" onClick={() => stage.current?.frame({ azimuth: 180, elevation: 2 }, true)}>Hinten</button>
            {asset.views?.map((v) => (
              <button key={v.name} type="button" onClick={() => stage.current?.frame(v, true)}>{v.name}</button>
            ))}
          </div>
        </fieldset>
        <div className="toggles">
          <Toggle on={turntable} set={setTurntable} hint="Taste R">Langsam drehen</Toggle>
          <Toggle on={effects} set={setEffects}>Effekte</Toggle>
          <Toggle on={skeleton} set={setSkeleton}>Skelett zeigen</Toggle>
        </div>
        <Choice label="Aufbau prüfen" options={inspections} value={inspect} onChange={setInspect} />
        <button className="button" onClick={() => stage.current?.materialise()} disabled={!ready}><Sparkles size={16} /> Erscheinen abspielen</button>

        <section className="about">
          <p>{asset.summary}</p>
          <dl>
            <div><dt>Dreiecke</dt><dd>{nf.format(stats.triangles)}</dd></div>
            <div><dt>Knochen</dt><dd>{stats.bones}</dd></div>
            <div><dt>Höhe</dt><dd>{metres(stats.size[1])}</dd></div>
            <div><dt>Datei</dt><dd>{(stats.bytes / 1048576).toLocaleString('de-DE', { maximumFractionDigits: 2 })} MB</dd></div>
          </dl>
          <label className="quality">
            <span>Qualität</span>
            <select value={quality} onChange={(e) => setQuality(e.target.value as Quality | 'auto')}>
              <option value="auto">Automatisch{quality === 'auto' && info.quality ? ` (${info.quality})` : ''}</option>
              <option value="hoch">Hoch</option>
              <option value="mittel">Mittel</option>
              <option value="spar">Sparsam</option>
            </select>
          </label>
          {info.backend && <p className="backend">Gerendert mit {info.backend}</p>}
        </section>
      </aside>

      {card && !(reference && ref) && <div className="hero-beside">{card}</div>}

      <div className="dock" ref={dock}>
        <div className="clips" role="group" aria-label="Animationen">
          {clips.map((c, i) => (
            <button key={c.name} aria-pressed={clip === c.name} onClick={() => play(c.name)} disabled={!ready} title={[asset.clipNotes?.[c.name], i < 9 ? `Taste ${i + 1}` : ''].filter(Boolean).join(' · ')}>
              {c.name}
            </button>
          ))}
        </div>
        <div className="time">
          <button className="icon" onClick={toggle} disabled={!ready} aria-label={paused ? 'Abspielen' : 'Anhalten'} title={paused ? 'Abspielen (Leertaste)' : 'Anhalten (Leertaste)'}>
            {paused ? <Play size={19} fill="currentColor" /> : <Pause size={19} fill="currentColor" />}
          </button>
          <div className="track">
            {active && active.duration > 0.05 && marks.map((m, i) => <i key={i} style={{ left: `${(m.t / active.duration) * 100}%` }} aria-hidden />)}
            <input
              ref={scrub} type="range" min={0} max={active?.duration ?? 1} step={0.001} defaultValue={0} disabled={!ready || (active?.duration ?? 0) < 0.05}
              aria-label="Zeitpunkt in der Animation" onChange={(e) => stage.current?.seek(Number(e.target.value))} onPointerUp={(e) => e.currentTarget.blur()}
            />
          </div>
          <span className="clock" ref={clock} />
          <select aria-label="Geschwindigkeit" title="Geschwindigkeit" value={speed} onChange={(e) => setSpeed(Number(e.target.value))}>
            {[0.1, 0.25, 0.5, 1, 1.5, 2].map((s) => <option key={s} value={s}>{s.toLocaleString('de-DE')}×</option>)}
          </select>
          <button className="icon" aria-pressed={repeat} onClick={() => setRepeat(!repeat)} aria-label="Animation wiederholen" title="Animation wiederholen"><Repeat size={17} /></button>
        </div>
      </div>

      {feedback && <Feedback asset={asset} context={feedback} onClose={() => setFeedback(null)} />}
    </main>
  );
}
