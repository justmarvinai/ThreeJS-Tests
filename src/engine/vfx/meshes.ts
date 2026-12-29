/** Mesh-based effects: weapon trails, shockwaves, debris, light shafts. */
import {
  AdditiveBlending, BufferAttribute, BufferGeometry, Color, ConeGeometry, DoubleSide, DynamicDrawUsage, IcosahedronGeometry, InstancedMesh, Matrix4,
  Mesh, MeshBasicNodeMaterial, MeshStandardNodeMaterial, PlaneGeometry, Quaternion, Vector3,
} from 'three/webgpu';
import { Fn, attribute, atan, float, length, mix, mx_noise_float, normalView, positionLocal, positionViewDirection, pow, saturate, smoothstep, uniform, uv, vec2, vec3 } from '../tsl';
import { u } from '../uniforms';

type N = any;

function glowMaterial(color: N, opacity: N) {
  const m = new MeshBasicNodeMaterial();
  m.colorNode = color;
  m.opacityNode = opacity;
  m.transparent = true;
  m.depthWrite = false;
  m.side = DoubleSide;
  m.blending = AdditiveBlending;
  return m;
}

/** Ribbon swept by two points, e.g. hilt and tip of a blade. */
export class Trail {
  static readonly SAMPLES = 26;
  static readonly SUB = 4;
  readonly mesh: Mesh;
  active = false;
  private history: { a: Vector3; b: Vector3; t: number }[] = [];
  private pos: BufferAttribute;
  private info: BufferAttribute;
  private life = 0.2;

  constructor(color: string) {
    const rows = Trail.SAMPLES * Trail.SUB;
    const g = new BufferGeometry();
    this.pos = new BufferAttribute(new Float32Array(rows * 2 * 3), 3).setUsage(DynamicDrawUsage);
    this.info = new BufferAttribute(new Float32Array(rows * 2 * 2), 2).setUsage(DynamicDrawUsage);
    const index: number[] = [];
    for (let i = 0; i < rows - 1; i++) {
      const k = i * 2;
      index.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);
    }
    g.setAttribute('position', this.pos);
    g.setAttribute('info', this.info);
    g.setIndex(index);
    const c = uniform(new Color(color));
    const info: N = attribute('info', 'vec2'); // x: freshness 0..1, y: 0 hilt .. 1 tip
    // streaks along the sweep, a bright cutting edge, a tail that thins out towards the tip
    const streak = mx_noise_float(vec3(info.y.mul(15), info.x.mul(1.3), u.now.mul(3))).mul(0.7).add(0.62).clamp(0.06, 1.2);
    const body = smoothstep(float(1).sub(info.x).mul(0.92), 1, info.y).mul(streak);
    const edge = smoothstep(0.9, 0.985, info.y);
    this.mesh = new Mesh(g, glowMaterial(mix(c, vec3(1), edge.mul(info.x).mul(0.55)).mul(2.6), pow(info.x, 1.5).mul(body.mul(0.55).add(edge.mul(0.75)))));
    this.mesh.frustumCulled = false;
    this.mesh.visible = false;
  }

  sample(a: Vector3, b: Vector3, now: number) {
    if (this.active) this.history.unshift({ a: a.clone(), b: b.clone(), t: now });
    this.history = this.history.filter((h) => now - h.t < this.life).slice(0, Trail.SAMPLES);
    const h = this.history;
    this.mesh.visible = h.length > 1;
    if (h.length < 2) return;
    const rows = Trail.SAMPLES * Trail.SUB;
    const p = new Vector3();
    const spline = (key: 'a' | 'b', i: number, t: number, out: Vector3) => {
      const p0 = h[Math.max(i - 1, 0)][key], p1 = h[i][key], p2 = h[Math.min(i + 1, h.length - 1)][key], p3 = h[Math.min(i + 2, h.length - 1)][key];
      const t2 = t * t, t3 = t2 * t;
      for (const k of ['x', 'y', 'z'] as const) {
        out[k] = 0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t3);
      }
    };
    for (let r = 0; r < rows; r++) {
      const f = Math.min(r / Trail.SUB, h.length - 1.001);
      const i = Math.floor(f), t = f - i;
      const at = h[i].t + ((h[Math.min(i + 1, h.length - 1)].t - h[i].t) * t);
      const fresh = Math.max(1 - (now - at) / this.life, 0);
      spline('a', i, t, p);
      this.pos.setXYZ(r * 2, p.x, p.y, p.z);
      this.info.setXY(r * 2, fresh, 0);
      spline('b', i, t, p);
      this.pos.setXYZ(r * 2 + 1, p.x, p.y, p.z);
      this.info.setXY(r * 2 + 1, fresh, 1);
    }
    this.pos.needsUpdate = true;
    this.info.needsUpdate = true;
  }
}

/** Ring of light racing over the ground, broken up by noise. */
export function shockwave(color: string, radius = 3, life = 0.8) {
  const c = uniform(new Color(color));
  const start = uniform(-1e3);
  const g = new PlaneGeometry(2, 2);
  g.rotateX(-Math.PI / 2);
  const age: N = saturate(u.now.sub(start).div(life));
  const mask: N = Fn(() => {
    const p = uv().sub(0.5).mul(2);
    const d = length(p);
    const front = float(1).sub(pow(float(1).sub(age), 2.6)).mul(0.94);
    const wobble = mx_noise_float(vec2(atan(p.y, p.x).mul(3), front.mul(4))).mul(0.05);
    const ring = smoothstep(0.13, 0, d.sub(front).add(wobble).abs());
    const wake = smoothstep(front, front.mul(0.35), d).mul(smoothstep(0, 0.25, d)).mul(0);
    const inner = smoothstep(front.sub(0.42), front, d).mul(smoothstep(front.add(0.01), front, d)).mul(0.3);
    return ring.add(inner).add(wake).mul(pow(float(1).sub(age), 1.4)).mul(smoothstep(1, 0.92, d));
  });
  const mesh = new Mesh(g, glowMaterial(c.mul(4), mask()));
  mesh.scale.setScalar(radius);
  mesh.visible = false;
  mesh.renderOrder = 1;
  return {
    object: mesh,
    life,
    startedAt: -1e3,
    fire(at: Vector3) {
      mesh.position.set(at.x, 0.045, at.z);
      start.value = u.now.value;
      this.startedAt = u.now.value;
      mesh.visible = true;
    },
  };
}

/** Stone chips with simple CPU ballistics: they bounce, roll out and shrink away. */
export class Debris {
  readonly mesh: InstancedMesh;
  readonly life = 2.2;
  startedAt = -1e3;
  private parts: { p: Vector3; v: Vector3; q: Quaternion; spin: Vector3; s: number }[] = [];
  constructor(color: string, private count = 22, private speed = 3.2, private size = 0.07) {
    const g = new IcosahedronGeometry(1, 0);
    g.computeVertexNormals();
    const m = new MeshStandardNodeMaterial({ color: new Color(color), roughness: 0.9, flatShading: true });
    this.mesh = new InstancedMesh(g, m, count);
    this.mesh.castShadow = true;
    this.mesh.frustumCulled = false;
    this.mesh.visible = false;
  }
  get object() {
    return this.mesh;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.mesh.visible = true;
    this.parts = Array.from({ length: this.count }, () => {
      const a = Math.random() * Math.PI * 2, r = 0.35 + Math.random() * 0.65;
      return {
        p: at.clone().add(new Vector3(Math.cos(a) * 0.25, 0.05, Math.sin(a) * 0.25)),
        v: new Vector3(Math.cos(a) * r * this.speed * 0.6, (0.5 + Math.random() * 0.8) * this.speed, Math.sin(a) * r * this.speed * 0.6),
        q: new Quaternion().random(),
        spin: new Vector3().randomDirection().multiplyScalar(4 + Math.random() * 9),
        s: this.size * (0.35 + Math.random() * 0.9),
      };
    });
  }
  update(dt: number) {
    const age = (u.now.value - this.startedAt) / this.life;
    if (age > 1) {
      this.mesh.visible = false;
      return;
    }
    const m = new Matrix4(), dq = new Quaternion(), s = new Vector3();
    this.parts.forEach((o, i) => {
      o.v.y -= 9.8 * dt;
      o.p.addScaledVector(o.v, dt);
      if (o.p.y < o.s * 0.7) {
        o.p.y = o.s * 0.7;
        if (o.v.y < 0) o.v.y *= -0.34;
        o.v.x *= 0.72;
        o.v.z *= 0.72;
        o.spin.multiplyScalar(0.7);
      }
      const w = o.spin.length();
      if (w > 1e-3) o.q.premultiply(dq.setFromAxisAngle(o.spin.clone().divideScalar(w), w * dt));
      s.setScalar(o.s * Math.min(1, (1 - age) * 4));
      this.mesh.setMatrixAt(i, m.compose(o.p, o.q, s));
    });
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}

/** Soft shaft of light opening upwards, e.g. out of a chest. */
export function beam(o: { color: string; width: number; depth: number; height: number }) {
  const strength = uniform(1);
  const c = uniform(new Color(o.color));
  const g = new ConeGeometry(1, 1, 40, 12, true);
  g.rotateX(Math.PI); // open end up
  g.translate(0, 0.5, 0);
  const h: N = positionLocal.y;
  const facing: N = saturate(normalView.dot(positionViewDirection).abs());
  const drift = mx_noise_float(vec3(positionLocal.x.mul(4), h.mul(1.6).sub(u.now.mul(0.35)), positionLocal.z.mul(4))).mul(0.5).add(0.75);
  const a = pow(facing, 2.2).mul(pow(float(1).sub(h), 1.7)).mul(smoothstep(0, 0.06, h)).mul(drift).mul(0.13).mul(strength);
  const mesh = new Mesh(g, glowMaterial(c.mul(1.9), a));
  // the cone starts below the opening so that its section there matches the box
  mesh.scale.set(o.width * 1.35, o.height, o.depth * 1.35);
  mesh.frustumCulled = false;
  return { object: mesh, strength };
}
