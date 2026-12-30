/** Mesh-based effects: weapon trails, shockwaves, debris, light shafts. */
import {
  AdditiveBlending, BufferAttribute, BufferGeometry, Color, ConeGeometry, DoubleSide, DynamicDrawUsage, IcosahedronGeometry, InstancedMesh, Matrix4,
  Mesh, MeshBasicNodeMaterial, MeshStandardNodeMaterial, PlaneGeometry, Quaternion, Vector3,
} from 'three/webgpu';
import { Fn, attribute, atan, cos, float, hash, length, mix, mx_noise_float, normalView, positionLocal, positionViewDirection, pow, saturate, smoothstep, step, uniform, uv, vec3 } from '../tsl';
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
  // a polygon instead of a circle; every side breaks out a little differently
  const sides = 20;
  const mask: N = Fn(() => {
    const p = uv().sub(0.5).mul(2);
    const turn = atan(p.y, p.x).div(Math.PI * 2).add(0.5).mul(sides);
    const side = turn.floor();
    const local = turn.sub(side).sub(0.5).mul((Math.PI * 2) / sides);
    const d = length(p).mul(cos(local)).div(Math.cos(Math.PI / sides));
    const jag = hash(side.add(3)).sub(0.5).mul(0.1).mul(age.mul(1.4).add(0.2));
    const front = float(1).sub(pow(float(1).sub(age), 2.6)).mul(0.86).add(jag);
    const width = mix(0.17, 0.02, age);
    const ring = step(d, front).mul(step(front.sub(width), d));
    const wake = step(d, front.sub(width)).mul(step(front.sub(width.mul(2.1)), d)).mul(0.35);
    const inner = smoothstep(front.sub(0.6), front, d).mul(step(d, front)).mul(0.16);
    return ring.add(wake).add(inner).mul(pow(float(1).sub(age), 1.1)).mul(hash(side.add(40)).mul(0.35).add(0.75));
  });
  const mesh = new Mesh(g, glowMaterial(c.mul(2.6), mask()));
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

/** Low-poly dust: pale lumps that swell, roll outwards over the ground and shrink away. */
export class Dust {
  readonly mesh: InstancedMesh;
  readonly life = 1.05;
  startedAt = -1e3;
  private parts: { p: Vector3; dir: Vector3; far: number; rise: number; s: number; late: number; q: Quaternion; axis: Vector3 }[] = [];
  constructor(color = '#b9ab98', private count = 14, private size = 0.35, private radius = 0.9) {
    const g = new IcosahedronGeometry(1, 0);
    const m = new MeshStandardNodeMaterial({ color: new Color(color), roughness: 1, flatShading: true });
    m.emissive = new Color(color).multiplyScalar(0.12);
    this.mesh = new InstancedMesh(g, m, count);
    this.mesh.frustumCulled = false;
    this.mesh.receiveShadow = true;
    this.mesh.visible = false;
  }
  get object() {
    return this.mesh;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.mesh.visible = true;
    this.parts = Array.from({ length: this.count }, (_, i) => {
      const a = ((i + Math.random() * 0.8) / this.count) * Math.PI * 2;
      return {
        p: new Vector3(at.x, 0, at.z),
        dir: new Vector3(Math.cos(a), 0, Math.sin(a)),
        far: this.radius * (0.55 + Math.random() * 0.5),
        rise: this.size * (0.3 + Math.random() * 0.9),
        s: this.size * (0.14 + Math.random() * 0.2),
        late: 0.6 + Math.random() * 0.4,
        q: new Quaternion().random(),
        axis: new Vector3(Math.sin(a), 0, -Math.cos(a)),
      };
    });
    this.update();
  }
  update() {
    const age = (u.now.value - this.startedAt) / this.life;
    const m = new Matrix4(), p = new Vector3(), q = new Quaternion(), s = new Vector3();
    this.parts.forEach((o, i) => {
      const k = Math.min(age / o.late, 1);
      const out = 1 - (1 - k) ** 3;
      const size = o.s * Math.min(k * 7, 1) * (0.7 + 0.5 * out) * (1 - k ** 2.2);
      p.copy(o.p).addScaledVector(o.dir, o.far * (0.25 + 0.75 * out));
      p.y = size * 0.6 + o.rise * out * 0.8;
      q.setFromAxisAngle(o.axis, -out * 2.4).multiply(o.q);
      this.mesh.setMatrixAt(i, m.compose(p, q, s.setScalar(Math.max(size, 1e-4))));
    });
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}

/** Folded low-poly feathers: thrown out, braked by the air, then sailing down in a zigzag. */
export class Feathers {
  readonly mesh: InstancedMesh;
  startedAt = -1e3;
  private parts: { p: Vector3; v: Vector3; q: Quaternion; axis: Vector3; phase: number; spin: number; s: number; late: number }[] = [];
  constructor(color: string, private count = 26, private speed = 3, private size = 0.16, readonly life = 2.6, private up = 0.4) {
    // two halves folded along the quill, tip and base pointed
    const g = new BufferGeometry();
    const P = [[0, 0, 0.5], [0, 0.05, 0.05], [0, 0, -0.5], [-0.16, 0, 0.12], [-0.13, 0, -0.22], [0.16, 0, 0.12], [0.13, 0, -0.22]];
    const F = [[0, 3, 1], [3, 4, 1], [4, 2, 1], [0, 1, 5], [5, 1, 6], [6, 1, 2]];
    const shade = [1.0, 0.8, 0.62, 0.72, 0.55, 0.45];
    const pos: number[] = [], tone: number[] = [];
    F.forEach((f, i) => f.forEach((k) => (pos.push(...P[k]), tone.push(shade[i]))));
    g.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3));
    g.setAttribute('tone', new BufferAttribute(new Float32Array(tone), 1));
    const m = new MeshBasicNodeMaterial();
    const c = uniform(new Color(color));
    const k: N = attribute('tone', 'float');
    m.colorNode = mix(c.mul(vec3(1, 0.62, 0.36)), mix(c, vec3(1), 0.25), k).mul(k.mul(1.5).add(0.7));
    m.side = DoubleSide;
    this.mesh = new InstancedMesh(g, m, count);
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
      const v = new Vector3().randomDirection();
      v.y = v.y * (1 - this.up) + this.up;
      return {
        p: at.clone().addScaledVector(v, 0.12),
        v: v.multiplyScalar(this.speed * (0.5 + Math.random() * 0.8)),
        q: new Quaternion().random(),
        axis: new Vector3(Math.random() - 0.5, 0.35, Math.random() - 0.5).normalize(),
        phase: Math.random() * 6.3,
        spin: (Math.random() < 0.5 ? -1 : 1) * (1.5 + Math.random() * 3),
        s: this.size * (0.55 + Math.random() * 0.8),
        late: 0.65 + Math.random() * 0.35,
      };
    });
  }
  update(dt: number) {
    const t = u.now.value - this.startedAt;
    const m = new Matrix4(), dq = new Quaternion(), s = new Vector3();
    this.parts.forEach((o, i) => {
      o.v.multiplyScalar(Math.exp(-dt * 3.4));
      const calm = Math.min(t / 0.6, 1); // the air takes over once the burst has faded
      o.p.addScaledVector(o.v, dt);
      o.p.y = Math.max(o.p.y - 0.42 * calm * dt, 0.02);
      const lying = o.p.y <= 0.021;
      if (!lying) {
        o.p.x += Math.sin(t * 2.6 + o.phase) * 0.35 * calm * dt;
        o.p.z += Math.cos(t * 2.1 + o.phase) * 0.35 * calm * dt;
        o.q.premultiply(dq.setFromAxisAngle(o.axis, o.spin * (1 + 3 * Math.exp(-t * 3)) * dt));
      }
      s.setScalar(o.s * Math.min(1, t * 14) * Math.max(0, Math.min(1, (o.late - t / this.life) * 5)));
      this.mesh.setMatrixAt(i, m.compose(o.p, o.q, s));
    });
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}

/** Blade of light: a faceted sickle that grows out of a cut and flies on. */
export class Crescent {
  readonly mesh: Mesh;
  startedAt = -1e3;
  private from = new Vector3();
  private dir: Vector3;
  private age = uniform(0);
  constructor(color: string, private size = 1.6, private speed = 7, readonly life = 0.7, yaw = 0, tilt = 0) {
    // three bands from the hot cutting edge to the fading back, each facet one tone
    const n = 14, open = 1.18, bands = [1, 0.955, 0.84, 0.62];
    const at = (i: number, b: number) => {
      const a = open * (i / n) * 2 - open;
      const taper = Math.cos((a / open) * (Math.PI / 2)) ** 0.8;
      const r = 1 - (1 - bands[b]) * taper;
      return [Math.sin(a) * r, (b === 1 ? 0.035 : 0) * taper, Math.cos(a) * r - 0.75];
    };
    const pos: number[] = [], band: number[] = [];
    for (let i = 0; i < n; i++) for (let b = 0; b < 3; b++) {
      const q = [at(i, b), at(i + 1, b), at(i + 1, b + 1), at(i, b + 1)];
      const tone = 1 - b / 3 - (i % 2) * 0.09;
      for (const k of [0, 1, 2, 0, 2, 3]) (pos.push(...q[k]), band.push(tone));
    }
    const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3));
    g.setAttribute('band', new BufferAttribute(new Float32Array(band), 1));
    const c = uniform(new Color(color));
    const k: N = attribute('band', 'float');
    const fade: N = smoothstep(1, 0.45, this.age);
    this.mesh = new Mesh(g, glowMaterial(mix(c.mul(vec3(1, 0.66, 0.3)), mix(c, vec3(1, 0.95, 0.8), 0.7), k.mul(k)).mul(k.mul(3.6).add(0.9)), k.mul(0.8).add(0.12).mul(fade)));
    this.mesh.frustumCulled = false;
    this.mesh.visible = false;
    this.mesh.rotation.set(0, yaw * (Math.PI / 180), tilt * (Math.PI / 180), 'YXZ');
    this.dir = new Vector3(Math.sin(yaw * (Math.PI / 180)), 0, Math.cos(yaw * (Math.PI / 180)));
  }
  get object() {
    return this.mesh;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.from.copy(at);
    this.mesh.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt;
    this.age.value = Math.min(t / this.life, 1);
    this.mesh.position.copy(this.from).addScaledVector(this.dir, this.speed * t);
    this.mesh.scale.setScalar(this.size * (0.45 + 0.55 * Math.min(t / 0.16, 1) + 0.25 * this.age.value));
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
