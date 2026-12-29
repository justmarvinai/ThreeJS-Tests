import { Color, Vector3 } from 'three/webgpu';
import { uniform } from './tsl';

/** Shared by every model material, so switching a look never recompiles shaders. */
export const u = {
  /** engine time in seconds; follows playback speed and pause, unlike TSL's `time` */
  now: uniform(0),
  // looks
  toon: uniform(0),
  clay: uniform(0),
  unlit: uniform(0),
  normals: uniform(0),
  glow: uniform(1),
  pulse: uniform(0.25),
  // materialise effect
  reveal: uniform(10),
  revealHeight: uniform(2),
  revealColor: uniform(new Color('#ffd27a')),
  // half the model size, turns quantised positions into metres
  extent: uniform(new Vector3(1, 1, 1)),
  // sky
  skyTop: uniform(new Color()),
  skyHorizon: uniform(new Color()),
  skyFloor: uniform(new Color()),
  // post
  bloom: uniform(0.4),
  vignette: uniform(0.3),
};
