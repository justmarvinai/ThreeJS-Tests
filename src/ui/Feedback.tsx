import { useEffect, useRef, useState } from 'react';
import { Check, Copy, ExternalLink, X } from 'lucide-react';
import { styleById } from '../catalog/catalog';
import type { AssetEntry } from '../catalog/types';

export interface FeedbackContext {
  clip: string;
  t: number;
  look: string;
  light: string;
  inspect: string;
  az: number;
  el: number;
  distance: number;
  target: [number, number, number];
}

const REPO = 'https://github.com/justmarvinai/ThreeJS-Tests';
type Verdict = 'passt' | 'ändern' | 'stil';

const verdicts: { id: Verdict; name: string }[] = [
  { id: 'passt', name: 'Passt so' },
  { id: 'ändern', name: 'Bitte ändern' },
  { id: 'stil', name: 'Stil gefällt mir' },
];

/** The text Claude gets: what, where exactly, and a shot description for tools/shoot.mjs. */
export function feedbackText(asset: AssetEntry, c: FeedbackContext, verdict: Verdict | null, note: string) {
  const style = styleById(asset.style)?.name ?? asset.style;
  const { inspect, ...rest } = c;
  const shot = inspect === 'none' ? rest : c;
  return [
    `Feedback zu ${asset.name} (${asset.id}), Stil ${style}`,
    verdict && `Urteil: ${verdicts.find((v) => v.id === verdict)!.name}`,
    note.trim() && `\n${note.trim()}\n`,
    `Ansicht: ${JSON.stringify(shot)}`,
  ].filter(Boolean).join('\n');
}

export function Feedback({ asset, context, onClose }: { asset: AssetEntry; context: FeedbackContext; onClose: () => void }) {
  const key = `feedback:${asset.id}`;
  const dialog = useRef<HTMLDialogElement>(null);
  const [verdict, setVerdict] = useState<Verdict | null>(null);
  const [note, setNote] = useState(() => localStorage.getItem(key) ?? '');
  const [copied, setCopied] = useState(false);
  const [blocked, setBlocked] = useState(false);

  useEffect(() => dialog.current?.showModal(), []);
  useEffect(() => {
    if (note) localStorage.setItem(key, note);
    else localStorage.removeItem(key);
    setCopied(false);
  }, [key, note, verdict]);

  const text = feedbackText(asset, context, verdict, note);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
    } catch {
      setBlocked(true);
    }
  };
  const issue = `${REPO}/issues/new?${new URLSearchParams({ title: `Feedback: ${asset.name}`, body: text })}`;

  return (
    <dialog ref={dialog} className="feedback" onClose={onClose} aria-labelledby="feedback-title" onClick={(e) => e.target === e.currentTarget && dialog.current?.close()}>
      <div>
        <header>
          <h2 id="feedback-title">Feedback zu {asset.name}</h2>
          <button className="icon" onClick={() => dialog.current?.close()} aria-label="Schließen"><X size={18} /></button>
        </header>
        <div className="verdicts" role="group" aria-label="Urteil">
          {verdicts.map((v) => (
            <button key={v.id} aria-pressed={verdict === v.id} onClick={() => setVerdict(verdict === v.id ? null : v.id)}>{v.name}</button>
          ))}
        </div>
        <label>
          Was fällt dir auf?
          <textarea rows={5} value={note} onChange={(e) => setNote(e.target.value)} placeholder="Zum Beispiel: Die Hände sind zu klein, der Schlag darf wuchtiger sein." autoFocus />
        </label>
        <p className="hint">Animation ({context.clip}, {context.t.toLocaleString('de-DE')} s), Licht, Look und Blickwinkel werden mitgeschickt, damit sich deine Ansicht genau nachstellen lässt.</p>
        {blocked && <textarea readOnly rows={6} value={text} onFocus={(e) => e.currentTarget.select()} aria-label="Text zum Kopieren" />}
        <footer>
          <a className="button" href={issue} target="_blank" rel="noreferrer">Als GitHub-Issue <ExternalLink size={15} /></a>
          <button className="button main" onClick={copy} disabled={!note.trim() && !verdict}>
            {copied ? <Check size={16} /> : <Copy size={16} />} {copied ? 'Kopiert, jetzt im Chat einfügen' : 'Für Claude kopieren'}
          </button>
        </footer>
      </div>
    </dialog>
  );
}
