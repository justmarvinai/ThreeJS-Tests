export type AssetKind = 'character' | 'monster' | 'prop' | 'environment';
/** wip = still being built, review = waiting for feedback, approved = keep and reuse */
export type AssetStatus = 'wip' | 'review' | 'approved';

export type Vec3 = [number, number, number];
/** A bone/node name, or a fixed position in metres (Y up, model faces +Z). */
export type Anchor = string | Vec3;

export type AmbientFx =
  /** a few low-poly bees that circle something; `scaleBy` thins them out */
  | { type: 'swarm'; at: Anchor; count?: number; radius?: number; height?: number; size?: number; scaleBy?: string }
  /** faceted smoke; rate = chunks per second, trail = chunks per metre the source moves */
  | { type: 'smoke'; at: Anchor; color?: string; rate?: number; trail?: number; size?: number; life?: number; count?: number; scaleBy?: string }
  | { type: 'motes'; color: string; count?: number; radius?: number; height?: number; size?: number }
  | { type: 'embers'; at: Anchor; color: string; count?: number; radius?: number; rise?: number; size?: number; scaleBy?: string }
  | { type: 'sparkle'; at: Anchor; color: string; count?: number; box?: Vec3; size?: number; scaleBy?: string }
  | { type: 'light'; at: Anchor; color: string; intensity: number; distance?: number; flicker?: number; scaleBy?: string; offset?: Vec3 }
  | { type: 'beam'; at: Anchor; color: string; width: number; depth: number; height: number; scaleBy?: string };

export type EventFx =
  | { fx: 'burst'; t: number; at: Anchor; color: string; count?: number; speed?: number; size?: number; gravity?: number; life?: number; up?: number }
  | { fx: 'shockwave'; t: number; at: Anchor; color: string; radius?: number; life?: number }
  | { fx: 'dust'; t: number; at: Anchor; color?: string; count?: number; size?: number; radius?: number }
  | { fx: 'debris'; t: number; at: Anchor; color: string; count?: number; speed?: number; size?: number }
  /** glowing low-poly feathers that burst out and sail down */
  | { fx: 'feathers'; t: number; at: Anchor; color: string; count?: number; speed?: number; size?: number; life?: number; up?: number }
  /** stalks of straw or grass: thrown out, tumbling down, matt */
  | { fx: 'straw'; t: number; at: Anchor; color?: string; count?: number; speed?: number; size?: number; life?: number; up?: number }
  /** blade of light flying off; yaw 0 = forwards, tilt 0 = lying flat, 90 = upright */
  | { fx: 'crescent'; t: number; at: Anchor; color: string; size?: number; speed?: number; life?: number; yaw?: number; tilt?: number }
  /** splinters drawn in from all sides */
  | { fx: 'implode'; t: number; at: Anchor; color: string; count?: number; radius?: number; size?: number; life?: number }
  /** gravity well: dark heart, bright shell, stones that circle in */
  | { fx: 'orb'; t: number; at: Anchor; color: string; radius?: number; life?: number }
  /** shaft of light from the sky */
  | { fx: 'pillar'; t: number; at: Anchor; color: string; radius?: number; height?: number; life?: number }
  /** crystals breaking out of the ground in a ring */
  | { fx: 'spikes'; t: number; at: Anchor; color: string; count?: number; radius?: number; size?: number; life?: number }
  /** glowing fissures in the ground */
  | { fx: 'cracks'; t: number; at: Anchor; color: string; radius?: number; life?: number; count?: number }
  /** circle on the ground with the phases of the moon or the hours of a church clock */
  | { fx: 'sigil'; t: number; at: Anchor; color: string; radius?: number; life?: number; marks?: 'moon' | 'hours' | 'swords' }
  /** dart of light from `at` to `to` */
  | { fx: 'dart'; t: number; at: Anchor; to: Anchor; color: string; size?: number; life?: number; flight?: number }
  /** rings of sound, one after the other; tilt 0 = flat, 90 = upright facing yaw, push = metres they travel along their axis */
  | { fx: 'toll'; t: number; at: Anchor; color: string; radius?: number; life?: number; count?: number; gap?: number; yaw?: number; tilt?: number; push?: number }
  /** shield in the shape of a bell, leaded panes in two colours */
  | { fx: 'dome'; t: number; at: Anchor; color: string; accent?: string; radius?: number; height?: number; life?: number }
  /** the ground tears open from `at` to `to`, molten inside; `flight` = seconds until it arrives */
  | { fx: 'rift'; t: number; at: Anchor; to: Anchor; color: string; width?: number; life?: number; flight?: number; stone?: string }
  /** a swarm of bees from `at` to `to`: gathers, dives, stings, part of it comes `home` with honey (see swarm.ts) */
  | { fx: 'swarm'; t: number; at: Anchor; to: Anchor; home?: Anchor; way?: 'strike' | 'dance' | 'leave'; color?: string; count?: number; size?: number; life?: number; hover?: number; sting?: number; over?: Vec3 }
  /** a sun of light shafts, upright and facing +Z (`yaw`); `tilt` 90 lays it on the ground */
  | { fx: 'rays'; t: number; at: Anchor; color: string; radius?: number; life?: number; count?: number; yaw?: number; tilt?: number }
  /** ghosts of swords shoot out of the ground around the point; `hole` = share of the radius that stays free */
  | { fx: 'host'; t: number; at: Anchor; color: string; count?: number; radius?: number; size?: number; life?: number; hole?: number }
  /** curtains of light between `count` posts in a circle */
  | { fx: 'ward'; t: number; at: Anchor; color: string; accent?: string; radius?: number; height?: number; life?: number; count?: number }
  /** splinter of light behind something thrown from `at` to `to` */
  | { fx: 'streak'; t: number; at: Anchor; to: Anchor; color: string; width?: number; life?: number; flight?: number }
  /** cloud of faceted smoke thrown from `at` to `to` */
  | { fx: 'puff'; t: number; at: Anchor; to: Anchor; color?: string; count?: number; size?: number; spread?: number; life?: number }
  /** ring of thorn roots that shoots out of the ground and clenches after `close` seconds */
  | { fx: 'thorns'; t: number; at: Anchor; color: string; radius?: number; height?: number; count?: number; life?: number; close?: number }
  /** a stag of light leaps out of `at` and gallops through `to`; `from` = share of the way for the first leap */
  | { fx: 'stag'; t: number; at: Anchor; to: Anchor; color: string; size?: number; flight?: number; from?: number; beat?: number }
  /** the sea draws back, rises behind `at` and breaks 2 s later in front of it, a ship's bow in its crest */
  | { fx: 'wave'; t: number; at: Anchor; color: string; accent?: string; width?: number; height?: number }
  /** air bubble that swells out of `at`, fills with water and bursts */
  | { fx: 'bubble'; t: number; at: Anchor; color: string; accent?: string; radius?: number; life?: number; count?: number }
  /** crown of water with flying drops */
  | { fx: 'splash'; t: number; at: Anchor; color: string; radius?: number; height?: number; life?: number; count?: number }
  /** short light on everything around */
  | { fx: 'flash'; t: number; at: Anchor; color: string; intensity: number; distance?: number; life?: number }
  | { fx: 'shake'; t: number; amount?: number }
  | { fx: 'trail'; t: number; until: number; from: string; to: string; color: string };

export type Rarity = 'common' | 'uncommon' | 'rare' | 'epic' | 'legendary';

/** What the hero is in the game; cooldown in turns, without one it is the basic attack. */
export interface Hero {
  title: string;
  rarity: Rarity;
  faction: string;
  role: string;
  abilities: { clip: string; name: string; text: string; cooldown?: number }[];
}

/** Hand-written: library/assets/<id>/asset.json */
export interface AssetMeta {
  name: string;
  kind: AssetKind;
  style: string;
  status: AssetStatus;
  /** date, with a time when several arrive on one day: the newest stands in the large niche */
  added: string;
  summary: string;
  tags: string[];
  /** wall colour of the niche in the library */
  niche: string;
  light: string;
  defaultClip: string;
  rig: 'humanoid' | 'custom' | 'none';
  /** what a one-shot clip leads to; "hold" stays on the last frame */
  after?: Record<string, string>;
  /** German labels for clips whose name does not speak for itself */
  clipNotes?: Record<string, string>;
  /** only for heroes of the game */
  hero?: Hero;
  /** height the camera leaves room for, if clips reach above the rest pose (metres) */
  frameHeight?: number;
  /** width the camera leaves room for, if the bind pose is much wider than the figure ever stands (metres) */
  frameWidth?: number;
  /** highest point of clips that leave the frame (metres): the camera pulls back while they play */
  reach?: Record<string, number>;
  /** radius of the plinth in metres, if the pose decides too small */
  plinth?: number;
  views?: { name: string; target: Vec3; distance: number; azimuth: number; elevation: number }[];
  /** pose for the library picture, see tools/thumbs.mjs */
  portrait?: { clip?: string; t?: number; azimuth?: number; elevation?: number };
  glow?: { strength: number; pulse?: number };
  vfx?: AmbientFx[];
  events?: Record<string, EventFx[]>;
  /** pictures the model has to match; crop [x, y, width, height] cuts one view out of a sheet, the rest is for tools/compare.mjs */
  references?: { file: string; view: 'front' | 'side' | 'back' | 'sheet'; note?: string; crop?: [number, number, number, number]; clip?: string; t?: number; azimuth?: number; elevation?: number }[];
}

/** Generated by tools/forge.mjs: library/assets/<id>/model.json */
export interface ModelStats {
  triangles: number;
  bones: number;
  materials: string[];
  /** width, height, depth in metres, rest pose */
  size: Vec3;
  bytes: number;
  clips: { name: string; duration: number; loop: boolean }[];
}

export interface AssetEntry extends AssetMeta {
  id: string;
  model: string;
  stats: ModelStats;
  thumb?: string;
  turntable?: string;
  referenceUrls: { url: string; view: string; note?: string }[];
}

export interface StyleEntry {
  id: string;
  name: string;
  status: 'probe' | 'favorit' | 'verworfen';
  summary: string;
  palette: { name: string; hex: string }[];
  rules: string[];
  verdict?: string;
}
