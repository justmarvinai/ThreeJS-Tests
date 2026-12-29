import { expect, it } from 'vitest';
import type { AssetEntry } from '../src/catalog/types';
import { feedbackText } from '../src/ui/Feedback';

const context = { clip: 'Slam', t: 1.3, look: 'original', light: 'atelier', inspect: 'none', az: 20, el: 8, distance: 6.1, target: [0, 1.5, 0] as [number, number, number] };

it('gives Claude the verdict, the note and a shot that tools/shoot.mjs understands', () => {
  const text = feedbackText({ id: 'moosgolem', name: 'Moosgolem', style: 'facetten' } as AssetEntry, context, 'ändern', '  Hände größer  ');
  expect(text).toContain('Moosgolem (moosgolem), Stil Facetten');
  expect(text).toContain('Urteil: Bitte ändern');
  expect(text).toContain('\nHände größer\n');
  const shot = JSON.parse(text.split('Ansicht: ')[1]);
  expect(shot).toMatchObject({ clip: 'Slam', t: 1.3, az: 20, target: [0, 1.5, 0] });
  expect(shot).not.toHaveProperty('inspect');
});
