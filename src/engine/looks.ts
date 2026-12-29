/** Looks re-render the same model in another art style; inspection modes show how it is built. */
export type LookId = 'original' | 'comic' | 'gemaelde' | 'pixel' | 'ton';
export type InspectId = 'none' | 'farbe' | 'normalen' | 'gitter';

export const looks: { id: LookId; name: string; hint: string }[] = [
  { id: 'original', name: 'Original', hint: 'Volle Materialien und Beleuchtung' },
  { id: 'comic', name: 'Comic', hint: 'Harte Schattenstufen mit Tuschelinien' },
  { id: 'gemaelde', name: 'Gemälde', hint: 'Flächige Pinselstriche' },
  { id: 'pixel', name: 'Pixel', hint: 'Grobes Raster, reduzierte Farben' },
  { id: 'ton', name: 'Ton', hint: 'Einfarbig: nur Form und Licht' },
];

export const inspections: { id: InspectId; name: string; hint: string }[] = [
  { id: 'none', name: 'Aus', hint: 'Normale Ansicht' },
  { id: 'farbe', name: 'Farbe', hint: 'Grundfarben ohne Licht' },
  { id: 'normalen', name: 'Normalen', hint: 'Ausrichtung der Flächen' },
  { id: 'gitter', name: 'Gitter', hint: 'Alle Dreiecke' },
];
