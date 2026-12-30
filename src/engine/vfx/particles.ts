/**
 * Stateless GPU particles: every position is a pure function of (index, time), so nothing
 * is simulated on the CPU and the same code runs on WebGPU and WebGL2.
 */
import { AdditiveBlending, Color, NormalBlending, Sprite, SpriteNodeMaterial, Vector3 } from 'three/webgpu';
import { Fn, cos, float, fract, hash, instanceIndex, length, max, mix, pow, saturate, sin, smoothstep, step, uniform, uv, vec2, vec3 } from '../tsl';
import { u } from '../uniforms';

type N = any;
const TAU = Math.PI * 2;

const rnd = (k: number): N => hash(instanceIndex.add(k * 1009 + 7));

export interface Emitter {
  object: Sprite;
  origin: Vector3;
  strength: { value: number };
}

function sprites(count: number, build: (origin: N, strength: N) => { position: N; scale: N; color: N; opacity: N; rotation?: N }, additive = true): Emitter {
  const origin = uniform(new Vector3());
  const strength = uniform(1);
  const m = new SpriteNodeMaterial();
  const b = build(origin, strength);
  m.positionNode = b.position;
  m.scaleNode = b.scale;
  if (b.rotation) m.rotationNode = b.rotation;
  m.colorNode = b.color;
  m.opacityNode = b.opacity;
  m.transparent = true;
  m.depthWrite = false;
  m.blending = additive ? AdditiveBlending : NormalBlending;
  const s = new Sprite(m);
  s.count = count;
  s.frustumCulled = false;
  return { object: s, origin: origin.value, strength };
}

/** Soft round dot with a hot centre. */
const dot: N = Fn(() => {
  const d = length(uv().sub(0.5)).mul(2);
  return pow(saturate(float(1).sub(d)), 2.2);
});

/** Sharp splinter of light: a slim rhombus, one half brighter than the other. */
const shard: N = Fn(() => {
  const p = uv().sub(0.5).mul(2);
  const inside = step(p.x.abs().mul(2.4).add(p.y.abs()), 1);
  return inside.mul(step(0, p.x).mul(0.4).add(0.6));
});

/** Four-pointed glint. */
const glint: N = Fn(() => {
  const p = uv().sub(0.5).mul(2).abs();
  const cross = float(0.012).div(p.x.mul(p.y).add(0.012));
  return cross.mul(saturate(float(1).sub(length(uv().sub(0.5)).mul(2)))).pow(1.4);
});

/** Slow dust drifting through the light. */
export function motes(o: { color: string; count?: number; radius?: number; height?: number; size?: number }) {
  const { count = 60, radius = 2, height = 2.4, size = 0.02 } = o;
  const c = uniform(new Color(o.color));
  return sprites(count, (origin, strength) => {
    const life = fract(u.now.mul(rnd(1).mul(0.03).add(0.02)).add(rnd(2)));
    const a = rnd(3).mul(TAU).add(u.now.mul(rnd(4).sub(0.5).mul(0.14)));
    const r = rnd(5).sqrt().mul(radius);
    const wob = sin(u.now.mul(rnd(6).add(0.4)).add(rnd(7).mul(TAU))).mul(0.12);
    return {
      position: origin.add(vec3(cos(a).mul(r).add(wob), life.mul(height), sin(a).mul(r).sub(wob))),
      scale: vec2(rnd(8).mul(0.8).add(0.5).mul(size)),
      color: c.mul(1.6),
      opacity: dot().mul(sin(life.mul(Math.PI))).mul(sin(u.now.mul(rnd(9).mul(2).add(0.6)).add(rnd(10).mul(TAU))).mul(0.35).add(0.6)).mul(strength),
    };
  });
}

/** Glowing flakes rising from a point. */
export function embers(o: { color: string; count?: number; radius?: number; rise?: number; size?: number }) {
  const { count = 40, radius = 0.25, rise = 1.4, size = 0.03 } = o;
  const c = uniform(new Color(o.color));
  return sprites(count, (origin, strength) => {
    const life = fract(u.now.mul(rnd(1).mul(0.3).add(0.28)).add(rnd(2)));
    const a = rnd(3).mul(TAU).add(life.mul(rnd(4).sub(0.5).mul(5)));
    const r = rnd(5).sqrt().mul(radius).mul(life.mul(1.4).add(0.5));
    const sway = sin(life.mul(9).add(rnd(6).mul(TAU))).mul(0.05);
    return {
      position: origin.add(vec3(cos(a).mul(r).add(sway), pow(life, 1.25).mul(rise).mul(rnd(7).mul(0.6).add(0.6)), sin(a).mul(r).add(sway))),
      scale: vec2(mix(size, size * 0.2, life).mul(rnd(8).mul(0.9).add(0.45))),
      color: mix(c.mul(5), c.mul(vec3(1.6, 0.6, 0.35)), smoothstep(0.1, 0.8, life)),
      opacity: dot().mul(smoothstep(0, 0.08, life)).mul(smoothstep(1, 0.55, life)).mul(saturate(strength)),
    };
  });
}

/** Glints flashing at random spots inside a box: treasure, ice, magic. */
export function sparkle(o: { color: string; count?: number; box?: [number, number, number]; size?: number }) {
  const { count = 18, box = [0.6, 0.2, 0.4], size = 0.12 } = o;
  const c = uniform(new Color(o.color));
  return sprites(count, (origin, strength) => {
    const cycle = u.now.mul(rnd(1).mul(0.35).add(0.4)).add(rnd(2));
    const turn = cycle.floor();
    const life = fract(cycle);
    const at = (k: number): N => hash(instanceIndex.add(k * 331).add((turn as N).mul(17).toUint())).sub(0.5);
    const flash = smoothstep(0, 0.12, life).mul(smoothstep(0.42, 0.14, life));
    return {
      position: origin.add(vec3(at(1).mul(box[0]), at(2).mul(box[1]), at(3).mul(box[2]))),
      scale: vec2(flash.mul(size).mul(rnd(5).mul(0.7).add(0.5)).add(0.0001)),
      color: c.mul(4),
      opacity: glint().mul(flash).mul(saturate(strength)),
      rotation: life.mul(0.9),
    };
  });
}

export interface OneShot {
  object: Sprite;
  fire(at: Vector3): void;
  /** seconds until the slot can be reused */
  life: number;
  startedAt: number;
}

function oneShot(e: Emitter, start: { value: number }, life: number): OneShot {
  e.object.visible = false;
  return {
    object: e.object,
    life,
    startedAt: -1e3,
    fire(at) {
      e.origin.copy(at);
      start.value = u.now.value;
      this.startedAt = u.now.value;
      e.object.visible = true;
    },
  };
}

/** Sparks thrown out from a point. */
export function burst(o: { color: string; count?: number; speed?: number; size?: number; gravity?: number; life?: number; up?: number }): OneShot {
  const { count = 60, speed = 3, size = 0.035, gravity = 5, life = 0.9, up = 0.5 } = o;
  const c = uniform(new Color(o.color));
  const start = uniform(-1e3);
  const e = sprites(count, (origin) => {
    const t = u.now.sub(start);
    const age = saturate(t.div(life * 0.55).div(rnd(1).mul(0.9).add(0.6)));
    const a = rnd(2).mul(TAU);
    const y = rnd(3).mul(2).sub(1).mul(1 - up).add(up);
    const flat = float(1).sub(y.mul(y)).max(0).sqrt();
    const v = rnd(4).mul(0.8).add(0.35).mul(speed);
    // drag: fast start, quick slow-down
    const travel = float(1).sub(pow(float(1).sub(age), 2.4)).mul(life * 0.42);
    const p = vec3(cos(a).mul(flat), y, sin(a).mul(flat)).mul(v).mul(travel).sub(vec3(0, t.mul(t).mul(gravity * 0.5), 0));
    const w = origin.add(p);
    return {
      position: vec3(w.x, max(w.y, 0.015), w.z),
      scale: vec2(float(1).sub(age).pow(0.7).mul(size).mul(rnd(5).add(0.5))),
      color: mix(c.mul(7), c.mul(1.6), age),
      opacity: shard().mul(smoothstep(1, 0.75, age)),
      rotation: rnd(9).mul(TAU).add(t.mul(rnd(10).sub(0.5)).mul(9)),
    };
  });
  return oneShot(e, start, life * 1.2);
}

/** The reverse of a burst: splinters are drawn in from all sides and meet in the middle. */
export function implode(o: { color: string; count?: number; radius?: number; size?: number; life?: number }): OneShot {
  const { count = 70, radius = 1.6, size = 0.04, life = 0.6 } = o;
  const c = uniform(new Color(o.color));
  const start = uniform(-1e3);
  const e = sprites(count, (origin) => {
    const late = rnd(1).mul(0.45);
    const age = saturate(u.now.sub(start).div(life).sub(late).div(0.55));
    const a = rnd(2).mul(TAU).add(age.mul(1.8));
    const y = rnd(3).mul(2).sub(1);
    const flat = float(1).sub(y.mul(y)).max(0).sqrt();
    const r = float(1).sub(pow(age, 2.2)).mul(rnd(4).mul(0.5).add(0.6)).mul(radius);
    const w = origin.add(vec3(cos(a).mul(flat), y, sin(a).mul(flat)).mul(r));
    return {
      position: vec3(w.x, max(w.y, 0.015), w.z),
      scale: vec2(smoothstep(0, 0.25, age).mul(size).mul(rnd(5).add(0.6))),
      color: mix(c.mul(1.4), c.mul(6), age),
      opacity: shard().mul(smoothstep(0, 0.2, age)).mul(smoothstep(1, 0.96, age)),
      rotation: rnd(9).mul(TAU).add(age.mul(5)),
    };
  });
  return oneShot(e, start, life);
}
