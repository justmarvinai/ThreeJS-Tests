/** Lighting presets. Everything is procedural: no HDRI downloads, full colour control. */
export interface LightPreset {
  id: string;
  name: string;
  sky: { top: string; horizon: string; floor: string };
  key: { color: string; intensity: number; azimuth: number; elevation: number };
  rims: { color: string; intensity: number; azimuth: number; elevation: number }[];
  /** softboxes in the reflection environment */
  panels: { color: string; power: number; azimuth: number; elevation: number; size: [number, number] }[];
  env: { sky: string; ground: string; intensity: number };
  exposure: number;
  bloom: number;
  vignette: number;
  /** flickering warm light as from torches */
  flicker?: number;
}

export const lights: LightPreset[] = [
  {
    id: 'atelier',
    name: 'Atelier',
    sky: { top: '#2b3a4a', horizon: '#6d8291', floor: '#4b5c69' },
    key: { color: '#fff3e2', intensity: 2.9, azimuth: 38, elevation: 48 },
    rims: [
      { color: '#9fd4ff', intensity: 2.6, azimuth: 208, elevation: 30 },
      { color: '#ffd2a3', intensity: 1.2, azimuth: 140, elevation: 18 },
    ],
    panels: [
      { color: '#fff4e4', power: 9, azimuth: 45, elevation: 45, size: [5, 3] },
      { color: '#cfe6ff', power: 6, azimuth: -80, elevation: 20, size: [2, 6] },
      { color: '#dff0ff', power: 7, azimuth: 190, elevation: 30, size: [7, 1.6] },
      { color: '#ffffff', power: 4, azimuth: 0, elevation: 85, size: [5, 5] },
    ],
    env: { sky: '#8fa3b5', ground: '#6b686a', intensity: 1.0 },
    exposure: 0.92,
    bloom: 0.3,
    vignette: 0.32,
  },
  {
    id: 'studio',
    name: 'Studio',
    sky: { top: '#dfe3e8', horizon: '#f3f4f6', floor: '#d5d8dc' },
    key: { color: '#fffaf4', intensity: 1.45, azimuth: 14, elevation: 52 },
    rims: [
      { color: '#eef4ff', intensity: 0.55, azimuth: 205, elevation: 40 },
      { color: '#f4f6ff', intensity: 0.4, azimuth: -70, elevation: 26 },
    ],
    panels: [
      { color: '#ffffff', power: 5, azimuth: 20, elevation: 60, size: [6, 4] },
      { color: '#eef3fa', power: 2.4, azimuth: -90, elevation: 25, size: [3, 6] },
      { color: '#eef3fa', power: 2.4, azimuth: 95, elevation: 25, size: [3, 6] },
    ],
    env: { sky: '#c0c6cf', ground: '#b4b2b4', intensity: 1.35 },
    exposure: 0.86,
    bloom: 0.12,
    vignette: 0.1,
  },
  {
    // true colours like Studio, but on a dark ground where effects can shine
    id: 'arena',
    name: 'Arena',
    sky: { top: '#1a2029', horizon: '#525d6a', floor: '#3a434d' },
    key: { color: '#fff5e8', intensity: 2.35, azimuth: 26, elevation: 50 },
    rims: [
      { color: '#dcebff', intensity: 2.3, azimuth: 205, elevation: 34 },
      { color: '#ffd9ac', intensity: 1.3, azimuth: -122, elevation: 20 },
    ],
    panels: [
      { color: '#fffaf2', power: 7, azimuth: 28, elevation: 52, size: [5, 3.5] },
      { color: '#eef3fa', power: 3.2, azimuth: -85, elevation: 24, size: [2.5, 6] },
      { color: '#eef3fa', power: 3.2, azimuth: 100, elevation: 24, size: [2.5, 6] },
      { color: '#ffffff', power: 5, azimuth: 188, elevation: 34, size: [6, 1.8] },
    ],
    env: { sky: '#b2b7c0', ground: '#8d8c90', intensity: 1.15 },
    exposure: 0.9,
    bloom: 0.3,
    vignette: 0.34,
  },
  {
    id: 'abendsonne',
    name: 'Abendsonne',
    sky: { top: '#5b6f9c', horizon: '#ffb98a', floor: '#b98569' },
    key: { color: '#ffc27a', intensity: 3.4, azimuth: 62, elevation: 24 },
    rims: [
      { color: '#ff9a62', intensity: 3.0, azimuth: 160, elevation: 16 },
      { color: '#8fa6ff', intensity: 1.6, azimuth: 250, elevation: 35 },
    ],
    panels: [
      { color: '#ffb46a', power: 14, azimuth: 62, elevation: 18, size: [3, 3] },
      { color: '#ffd9b8', power: 3, azimuth: 0, elevation: 10, size: [12, 1.6] },
      { color: '#a9b8ff', power: 3, azimuth: 230, elevation: 45, size: [6, 4] },
    ],
    env: { sky: '#9aa3cf', ground: '#a5694c', intensity: 0.85 },
    exposure: 0.9,
    bloom: 0.34,
    vignette: 0.3,
  },
  {
    id: 'mittag',
    name: 'Mittag',
    sky: { top: '#4fa5de', horizon: '#cdeaf5', floor: '#a9c4a1' },
    key: { color: '#fff7e6', intensity: 3.2, azimuth: 30, elevation: 58 },
    rims: [{ color: '#d8f0ff', intensity: 1.6, azimuth: 200, elevation: 35 }],
    panels: [
      { color: '#ffffff', power: 12, azimuth: 30, elevation: 60, size: [2, 2] },
      { color: '#d5efff', power: 2.6, azimuth: 180, elevation: 25, size: [12, 4] },
    ],
    env: { sky: '#9fd2f2', ground: '#87a06e', intensity: 0.95 },
    exposure: 0.86,
    bloom: 0.2,
    vignette: 0.16,
  },
  {
    id: 'mondnacht',
    name: 'Mondnacht',
    sky: { top: '#0c1730', horizon: '#2f5470', floor: '#1b3040' },
    key: { color: '#a9ccff', intensity: 2.3, azimuth: -48, elevation: 46 },
    rims: [
      { color: '#6ff0e0', intensity: 2.0, azimuth: 150, elevation: 24 },
      { color: '#8a7dff', intensity: 1.5, azimuth: 215, elevation: 34 },
    ],
    panels: [
      { color: '#bcd8ff', power: 7, azimuth: -48, elevation: 50, size: [2.4, 2.4] },
      { color: '#4fd6d0', power: 2.4, azimuth: 150, elevation: 14, size: [8, 1.4] },
    ],
    env: { sky: '#24446a', ground: '#16242c', intensity: 1.1 },
    exposure: 1.12,
    bloom: 0.5,
    vignette: 0.42,
  },
  {
    id: 'verlies',
    name: 'Verlies',
    sky: { top: '#140f14', horizon: '#4a2b22', floor: '#33221d' },
    key: { color: '#ffd0a6', intensity: 3.0, azimuth: -36, elevation: 38 },
    rims: [
      { color: '#ff9e63', intensity: 2.0, azimuth: 140, elevation: 20 },
      { color: '#b9a3d8', intensity: 0.8, azimuth: 222, elevation: 40 },
    ],
    panels: [
      { color: '#ffd2a4', power: 9, azimuth: -44, elevation: 26, size: [3, 3] },
      { color: '#ffa368', power: 7, azimuth: 130, elevation: 16, size: [1.6, 3] },
      { color: '#8d86a8', power: 1.6, azimuth: 220, elevation: 60, size: [5, 3] },
    ],
    env: { sky: '#6a5a62', ground: '#4a3a34', intensity: 1.0 },
    exposure: 1.0,
    bloom: 0.42,
    vignette: 0.48,
    flicker: 0.14,
  },
];

export const lightById = (id: string) => lights.find((l) => l.id === id) ?? lights[0];
