/** Magic for heroes, all of it built from facets: orbs, light pillars, crystals, fissures, sigils, darts. */
import {
  AdditiveBlending, BufferAttribute, BufferGeometry, Color, DoubleSide, Euler, Group, IcosahedronGeometry, InstancedMesh, Matrix4,
  Mesh, MeshBasicNodeMaterial, MeshStandardNodeMaterial, OctahedronGeometry, Quaternion, Vector3, type Object3D,
} from 'three/webgpu';
import { attribute, float, mix, normalView, positionLocal, positionViewDirection, pow, saturate, smoothstep, step, uniform, vec3 } from '../tsl';
import { u } from '../uniforms';

type N = any;

export interface Shot {
  object: Object3D;
  life: number;
  startedAt: number;
  fire(at: Vector3, to?: Vector3): void;
  update?(dt: number): void;
}

export const glow = (color: N, opacity: N, side = DoubleSide) => {
  const m = new MeshBasicNodeMaterial();
  m.colorNode = color;
  m.opacityNode = opacity;
  m.transparent = true;
  m.depthWrite = false;
  m.side = side;
  m.blending = AdditiveBlending;
  return m;
};
export const ease = (x: number) => { const t = Math.min(Math.max(x, 0), 1); return t * t * (3 - 2 * t); };
export const pop = (x: number) => { const t = Math.min(Math.max(x, 0), 1) - 1; return t * t * (2.7 * t + 1.7) + 1; };

/** Flat triangles with one brightness each. */
export function facets(tris: number[][][], tone: number[], phase?: number[]) {
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(new Float32Array(tris.flat(2)), 3));
  g.setAttribute('tone', new BufferAttribute(new Float32Array(tone.flatMap((t) => [t, t, t])), 1));
  if (phase) g.setAttribute('phase', new BufferAttribute(new Float32Array(phase.flatMap((t) => [t, t, t])), 1));
  return g;
}

/** Gravity well: a dark faceted heart inside a bright shell, with stones that circle it. */
export class Orb implements Shot {
  readonly object = new Group();
  startedAt = -1e3;
  private core: Mesh;
  private shell: Mesh;
  private stones: InstancedMesh;
  private strength = uniform(1);
  constructor(color: string, private radius = 0.5, readonly life = 1) {
    const c = uniform(new Color(color));
    const rim: N = pow(float(1).sub(saturate(normalView.dot(positionViewDirection).abs())), 1.6);
    const g = new IcosahedronGeometry(1, 1);
    g.computeVertexNormals(); // one normal per triangle
    const inner = new IcosahedronGeometry(1, 1);
    inner.computeVertexNormals();
    this.shell = new Mesh(g, glow(mix(c, vec3(1), rim.mul(0.45)).mul(2.4), rim.mul(0.85).add(0.10).mul(this.strength)));
    const dark = new MeshBasicNodeMaterial();
    dark.colorNode = mix(c.mul(0.06), c.mul(1.3), pow(rim, 1.6));
    this.core = new Mesh(inner, dark);
    const s = new MeshStandardNodeMaterial({ color: new Color('#8d88a6'), roughness: 0.9, flatShading: true });
    s.emissive = new Color(color).multiplyScalar(0.35);
    this.stones = new InstancedMesh(new IcosahedronGeometry(1, 0), s, 16);
    this.stones.frustumCulled = false;
    this.object.add(this.core, this.shell, this.stones);
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.position.copy(at);
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, k = t / this.life;
    const size = this.radius * pop(k / 0.22) * (1 - ease((k - 0.86) / 0.14)) * (1 + 0.05 * Math.sin(t * 31) + 0.04 * Math.sin(t * 47));
    this.core.scale.setScalar(Math.max(size * 0.62, 1e-3));
    this.shell.scale.setScalar(Math.max(size, 1e-3));
    this.core.rotation.set(t * 1.1, t * 1.9, 0);
    this.shell.rotation.set(-t * 0.8, -t * 1.3, t * 0.4);
    this.strength.value = 1 + 0.8 * ease((k - 0.6) / 0.3);
    const m = new Matrix4(), p = new Vector3(), q = new Quaternion(), s = new Vector3(), e = new Euler();
    for (let i = 0; i < this.stones.count; i++) {
      // stones rise from the ground, spiral in and vanish in the heart
      const own = (i * 0.618) % 1, late = own * 0.45, w = Math.min(Math.max((k - late) / (0.94 - late), 0), 1);
      const r = this.radius * (0.55 + 3.4 * (1 - w) ** 1.5) * (0.8 + own * 0.5), a = i * 2.4 + t * (2 + 5 * w);
      p.set(Math.cos(a) * r, (-this.object.position.y + 0.05) * (1 - ease(w * 2.2)) + Math.sin(i * 1.7 + t * 2) * this.radius * 0.5 * (1 - w), Math.sin(a) * r);
      q.setFromEuler(e.set(t * 3 + i, t * 2 + i * 2, 0));
      s.setScalar(Math.max(0.055 * (0.5 + own) * ease(w * 8) * (1 - ease((w - 0.85) / 0.15)), 1e-4));
      this.stones.setMatrixAt(i, m.compose(p, q, s));
    }
    this.stones.instanceMatrix.needsUpdate = true;
  }
}

/** Shaft of moonlight: two nested prisms whose sides end at different heights. */
export class Pillar implements Shot {
  readonly object = new Group();
  startedAt = -1e3;
  private strength = uniform(0);
  private grow = uniform(0);
  private rings: Mesh[] = [];
  constructor(color: string, private radius = 1, height = 7, readonly life = 1.5) {
    const c = uniform(new Color(color));
    const k: N = attribute('tone', 'float'), h: N = attribute('phase', 'float');
    const layer = (r: number, sides: number, tall: number, power: number) => {
      const tris: number[][][] = [], tone: number[] = [], top: number[] = [];
      for (let i = 0; i < sides; i++) {
        const P = (t: number, y: number, q = r) => [Math.cos((t / sides) * Math.PI * 2) * q, y, Math.sin((t / sides) * Math.PI * 2) * q];
        const f = Math.abs(Math.sin(i * 12.9 + sides)), y = height * tall * (0.6 + 0.4 * f), b = power * (0.45 + 0.55 * Math.abs(Math.sin(i * 7.3 + 2)));
        // each side is a long splinter: broad at the foot, pointed at the top
        tris.push([P(i, 0), P(i + 0.15, y * 0.55), P(i + 1, 0)], [P(i + 1, 0), P(i + 0.15, y * 0.55), P(i + 0.85, y * 0.62)], [P(i + 0.15, y * 0.55), P(i + 0.5, y, r * 0.96), P(i + 0.85, y * 0.62)]);
        tone.push(b, b * 0.8, b);
        top.push(0, 0.55, 0, 0, 0.55, 0.62, 0.55, 1, 0.62);
      }
      const g = facets(tris, tone);
      g.setAttribute('phase', new BufferAttribute(new Float32Array(top), 1));
      const lit = pow(float(1).sub(h), 1.3).mul(0.9).add(0.04).mul(smoothstep(h.sub(0.12), h.add(0.02), this.grow));
      const m = new Mesh(g, glow(mix(c, vec3(1), k.mul(0.25)).mul(2), lit.mul(k).mul(this.strength)));
      m.frustumCulled = false;
      this.rings.push(m);
      this.object.add(m);
    };
    layer(1, 11, 1, 0.34);
    layer(0.58, 7, 0.8, 0.42);
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.position.set(at.x, 0.02, at.z);
    this.object.visible = true;
    this.update();
  }
  update() {
    const k = (u.now.value - this.startedAt) / this.life;
    this.strength.value = ease(k / 0.18) * (1 - ease((k - 0.62) / 0.38));
    this.grow.value = 1.05 * ease(k / 0.3);
    const r = this.radius * (0.45 + 0.55 * pop(k / 0.25)) * (1 - 0.6 * ease((k - 0.7) / 0.3));
    this.object.scale.set(r, 1, r);
    this.rings[0].rotation.y = k * 0.7;
    this.rings[1].rotation.y = -k * 1.1;
  }
}

/** Crystals that break out of the ground around an impact and crumble away again. */
export class Spikes implements Shot {
  readonly object: InstancedMesh;
  startedAt = -1e3;
  private parts: { p: Vector3; q: Quaternion; s: Vector3; t: number }[] = [];
  constructor(color: string, private count = 18, private radius = 1.6, private size = 0.8, readonly life = 1.8, private seed = 1) {
    // a six-sided crystal: root, waist, tip
    const ring = (r: number, y: number, turn = 0) => Array.from({ length: 6 }, (_, i) => { const a = ((i + turn) / 6) * Math.PI * 2; return [Math.cos(a) * r, y, Math.sin(a) * r]; });
    const A = ring(0.13, -0.15), B = ring(0.17, 0.52, 0.2), T = [0.03, 1, 0.02];
    const tris: number[][][] = [], tone: number[] = [];
    for (let i = 0; i < 6; i++) {
      const j = (i + 1) % 6, k = 0.55 + 0.45 * ((i * 3) % 5) / 4;
      tris.push([A[i], B[i], A[j]], [B[i], B[j], A[j]], [B[i], T, B[j]]);
      tone.push(k * 0.6, k * 0.8, k * 1.15);
    }
    const c = uniform(new Color(color));
    const m = new MeshStandardNodeMaterial({ roughness: 0.25, flatShading: true });
    const k: N = attribute('tone', 'float');
    const y: N = positionLocal.y;
    m.colorNode = mix(c.mul(0.32), mix(c, vec3(0.9, 0.92, 1), 0.45), k.sub(0.3).mul(1.1).clamp(0, 1));
    m.emissiveNode = c.mul(k).mul(smoothstep(0.7, 0, y).mul(0.8).add(0.10)).mul(u.glow);
    this.object = new InstancedMesh(facets(tris, tone), m, count);
    this.object.castShadow = true;
    this.object.frustumCulled = false;
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.visible = true;
    const rnd = (n: number) => { const x = Math.sin(n * 127.1 + this.seed * 311.7) * 43758.5; return x - Math.floor(x); };
    const up = new Vector3(0, 1, 0), d = new Vector3();
    this.parts = Array.from({ length: this.count }, (_, i) => {
      const a = ((i + rnd(i) * 0.7) / this.count) * Math.PI * 2 * (i % 2 ? 1 : 1.03), out = this.radius * (0.42 + 0.58 * rnd(i + 40));
      d.set(Math.cos(a), 1.25 + rnd(i + 9) * 0.9, Math.sin(a)).normalize();
      const h = this.size * (0.45 + 0.75 * rnd(i + 80)) * (1.25 - 0.45 * (out / this.radius));
      return { p: new Vector3(at.x + Math.cos(a) * out, 0, at.z + Math.sin(a) * out), q: new Quaternion().setFromUnitVectors(up, d).multiply(new Quaternion().setFromAxisAngle(up, rnd(i + 3) * 6)), s: new Vector3(h * 0.95, h, h * 0.95), t: (out / this.radius) * 0.10 + rnd(i + 5) * 0.03 };
    });
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, m = new Matrix4(), s = new Vector3(), p = new Vector3();
    this.parts.forEach((o, i) => {
      const grow = pop((t - o.t) / 0.16), gone = ease((t - this.life * 0.62 - o.t * 2) / (this.life * 0.3));
      s.copy(o.s).multiplyScalar(Math.max(1 - gone * 0.4, 0));
      s.y *= Math.max(grow, 1e-3);
      if (t < o.t) s.setScalar(1e-4);
      p.copy(o.p);
      p.y -= gone * o.s.y * 1.2;
      this.object.setMatrixAt(i, m.compose(p, o.q, s));
    });
    this.object.instanceMatrix.needsUpdate = true;
  }
}

/** Glowing fissures that race outwards over the ground and cool down. */
export class Cracks implements Shot {
  readonly object: Mesh;
  startedAt = -1e3;
  private front = uniform(0);
  private heat = uniform(1);
  constructor(color: string, radius = 2.4, readonly life = 2.6, count = 9) {
    const tris: number[][][] = [], tone: number[] = [], phase: number[] = [];
    let n = 3;
    const rnd = () => { n = (n * 16807) % 2147483647; return n / 2147483647; };
    const run = (x: number, z: number, a: number, r0: number, len: number, w: number, deep: number) => {
      const steps = Math.max(3, Math.round(len * 5));
      let px = x, pz = z, pa = a, pw = w;
      for (let i = 1; i <= steps; i++) {
        const k = i / steps, na = a + (rnd() - 0.5) * 1.15, l = len / steps;
        const nx = px + Math.cos(na) * l, nz = pz + Math.sin(na) * l, nw = w * (1 - k) ** 0.8 * (0.7 + rnd() * 0.6);
        const s = [-Math.sin(pa), Math.cos(pa)], e = [-Math.sin(na), Math.cos(na)];
        const A = [px + s[0] * pw, 0, pz + s[1] * pw], B = [px - s[0] * pw, 0, pz - s[1] * pw], C = [nx + e[0] * nw, 0, nz + e[1] * nw], D = [nx - e[0] * nw, 0, nz - e[1] * nw];
        const at = r0 + len * k;
        tris.push([A, C, B], [B, C, D]);
        tone.push(1 - 0.5 * k, 0.75 - 0.4 * k);
        phase.push(at / radius, at / radius);
        if (deep < 2 && rnd() > 0.56 && k < 0.8) run(nx, nz, na + (rnd() > 0.5 ? 0.8 : -0.8), at, len * 0.42 * (1 - k * 0.5), nw * 0.7, deep + 1);
        [px, pz, pa, pw] = [nx, nz, na, nw];
      }
    };
    for (let i = 0; i < count; i++) run(0, 0, ((i + rnd() * 0.6) / count) * Math.PI * 2, 0, radius * (0.6 + rnd() * 0.4), 0.075, 0);
    const c = uniform(new Color(color));
    const k: N = attribute('tone', 'float'), at: N = attribute('phase', 'float');
    const lit = step(at, this.front).mul(smoothstep(1.05, 0.2, at.add(float(1).sub(this.heat).mul(1.15))));
    this.object = new Mesh(facets(tris, tone, phase), glow(mix(c, vec3(1), k.mul(this.heat).mul(0.6)).mul(this.heat.mul(2.6).add(0.9)), lit.mul(k.mul(0.5).add(0.5))));
    this.object.frustumCulled = false;
    this.object.visible = false;
    this.object.renderOrder = 1;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.position.set(at.x, 0.03, at.z);
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt;
    this.front.value = 1.02 * (1 - (1 - Math.min(t / 0.28, 1)) ** 3);
    this.heat.value = 1 - ease((t - 0.25) / (this.life - 0.25));
  }
}

/** Circle on the ground: two broken rings and between them the eight phases of the moon, or the twelve
 * hours of a church clock, or fourteen swords that point outwards. */
export class Sigil implements Shot {
  readonly object = new Group();
  startedAt = -1e3;
  private strength = uniform(0);
  private spin: Mesh[] = [];
  constructor(color: string, private radius = 1.8, readonly life = 2, marks: 'moon' | 'hours' | 'swords' = 'moon') {
    const c = uniform(new Color(color));
    const k: N = attribute('tone', 'float');
    const add = (tris: number[][][], tone: number[], y: number) => {
      const m = new Mesh(facets(tris, tone), glow(mix(c, vec3(1), k.mul(0.3)).mul(2.2), k.mul(0.62).mul(this.strength)));
      m.position.y = y;
      m.frustumCulled = false;
      m.renderOrder = 1;
      this.spin.push(m);
      this.object.add(m);
    };
    const band = (r0: number, r1: number, sides: number, skip: (i: number) => boolean) => {
      const tris: number[][][] = [], tone: number[] = [];
      for (let i = 0; i < sides; i++) {
        if (skip(i)) continue;
        const a = (i / sides) * Math.PI * 2, b = ((i + 0.94) / sides) * Math.PI * 2;
        const P = (r: number, t: number) => [Math.cos(t) * r, 0, Math.sin(t) * r];
        tris.push([P(r0, a), P(r1, b), P(r1, a)], [P(r0, a), P(r0, b), P(r1, b)]);
        tone.push(1 - (i % 2) * 0.3, 0.9 - (i % 2) * 0.3);
      }
      return { tris, tone };
    };
    const outer = band(0.965, 1, 48, (i) => i % 12 === 0);
    const thin = band(0.925, 0.935, 48, () => false);
    add([...outer.tris, ...thin.tris], [...outer.tone, ...thin.tone], 0.034);
    const inner = band(0.60, 0.625, 36, (i) => i % 9 === 4);
    const rays = band(0.50, 0.58, 72, (i) => i % 3 !== 0);
    add([...inner.tris, ...rays.tris], [...inner.tone, ...rays.tone.map((t) => t * 0.6)], 0.038);
    // marks between the rings. Moons: a full circle outline, the lit part filled
    const tris: number[][][] = [], tone: number[] = [];
    if (marks === 'moon') {
      for (let n = 0; n < 8; n++) {
        const a = (n / 8) * Math.PI * 2, r = 0.115, s = 10;
        const lit = 1 - Math.abs(n - 4) / 4, side = n < 4 ? 1 : -1; // 0 = new moon .. 1 = full
        const W = (x: number, y: number) => { const rr = 0.775 + y; return [Math.cos(a) * rr - Math.sin(a) * x, 0, Math.sin(a) * rr + Math.cos(a) * x]; };
        for (let i = 0; i < s; i++) {
          const b0 = (i / s) * Math.PI * 2, b1 = ((i + 1) / s) * Math.PI * 2;
          tris.push([W(Math.cos(b0) * r, Math.sin(b0) * r), W(Math.cos(b1) * r, Math.sin(b1) * r), W(Math.cos(b0) * r * 0.88, Math.sin(b0) * r * 0.88)], [W(Math.cos(b1) * r, Math.sin(b1) * r), W(Math.cos(b1) * r * 0.88, Math.sin(b1) * r * 0.88), W(Math.cos(b0) * r * 0.88, Math.sin(b0) * r * 0.88)]);
          tone.push(0.9, 0.8);
        }
        if (lit > 0) for (let i = 0; i < 8; i++) {
          const b0 = -Math.PI / 2 + (i / 8) * Math.PI, b1 = -Math.PI / 2 + ((i + 1) / 8) * Math.PI, q = (1 - 2 * lit) * side, R = r * 0.76;
          const o0 = W(Math.cos(b0) * R * side, Math.sin(b0) * R), o1 = W(Math.cos(b1) * R * side, Math.sin(b1) * R), i0 = W(Math.cos(b0) * R * q, Math.sin(b0) * R), i1 = W(Math.cos(b1) * R * q, Math.sin(b1) * R);
          tris.push([o0, o1, i0], [o1, i1, i0]);
          tone.push(1, 0.85);
        }
      }
    }
    if (marks === 'hours') for (let n = 0; n < 12; n++) {
      // long bars at the quarters, short double bars in between, a small bell over each quarter
      const a = (n / 12) * Math.PI * 2, W = (x: number, y: number) => { const rr = 0.775 + y; return [Math.cos(a) * rr - Math.sin(a) * x, 0, Math.sin(a) * rr + Math.cos(a) * x]; };
      const quad = (x0: number, x1: number, y0: number, y1: number, b0: number, b1 = b0) => {
        tris.push([W(x0 - b0, y0), W(x1 - b1, y1), W(x0 + b0, y0)], [W(x0 + b0, y0), W(x1 - b1, y1), W(x1 + b1, y1)]);
        tone.push(1, 0.82);
      };
      if (n % 3) for (const x of [-0.028, 0.028]) quad(x, x, -0.06, 0.09, 0.011, 0.017);
      else {
        quad(0, 0, -0.145, -0.115, 0.115);
        quad(0, 0, -0.105, 0.0, 0.092, 0.058);
        quad(0, 0, 0.0, 0.055, 0.058, 0.022);
        quad(0, 0, 0.075, 0.115, 0.018);
      }
    }
    if (marks === 'swords') for (let n = 0; n < 14; n++) {
      const a = ((n + 0.5) / 14) * Math.PI * 2, W = (x: number, y: number) => { const rr = 0.775 + y; return [Math.cos(a) * rr - Math.sin(a) * x, 0, Math.sin(a) * rr + Math.cos(a) * x]; };
      const long = n % 2 ? 1 : 0.8;
      const half = (s: number, f: number) => {
        tris.push([W(0, -0.045), W(s * 0.020, -0.045), W(0, 0.125 * long)], [W(0, -0.066), W(s * 0.062, -0.052), W(0, -0.048)], [W(0, -0.13), W(s * 0.010, -0.125), W(0, -0.066)]);
        tone.push(f, f, f * 0.8);
      };
      half(1, 1);
      half(-1, 0.72);
    }
    add(tris, tone, 0.036);
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.position.set(at.x, 0, at.z);
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, k = t / this.life;
    this.strength.value = ease(k / 0.12) * (1 - ease((k - 0.72) / 0.28)) * (0.85 + 0.15 * Math.sin(t * 7));
    this.object.scale.setScalar(this.radius * (0.55 + 0.45 * pop(k / 0.18)) * (1 + 0.12 * ease((k - 0.75) / 0.25)));
    this.spin[0].rotation.y = t * 0.35;
    this.spin[1].rotation.y = -t * 0.8;
    this.spin[2].rotation.y = t * 0.18;
  }
}

/** Dart of light: flies from one point to another and leaves a faceted comet tail. */
export class Dart implements Shot {
  readonly object: Mesh;
  startedAt = -1e3;
  private a = new Vector3();
  private b = new Vector3();
  private fade = uniform(1);
  constructor(color: string, private size = 0.16, readonly life = 0.32, private flight = 0.17) {
    const c = uniform(new Color(color));
    const g = new OctahedronGeometry(1, 0);
    const p = g.getAttribute('position');
    for (let i = 0; i < p.count; i++) if (p.getZ(i) < -0.5) p.setZ(i, -9); // the tail
    const z: N = positionLocal.z;
    this.object = new Mesh(g, glow(mix(c, vec3(1), smoothstep(-3, 1, z).mul(0.6)).mul(3), smoothstep(-9, 0.6, z).mul(0.8).mul(this.fade)));
    this.object.frustumCulled = false;
    this.object.visible = false;
  }
  fire(at: Vector3, to?: Vector3) {
    this.startedAt = u.now.value;
    this.a.copy(at);
    this.b.copy(to ?? at);
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, k = Math.min(t / this.flight, 1) ** 1.6;
    this.object.position.lerpVectors(this.a, this.b, k);
    this.object.lookAt(this.b.x + (this.b.x - this.a.x), this.b.y + (this.b.y - this.a.y), this.b.z + (this.b.z - this.a.z));
    const after = ease((t - this.flight) / (this.life - this.flight));
    this.fade.value = 1 - after;
    const back = Math.min(this.a.distanceTo(this.object.position) / (this.size * 9), 1);
    this.object.scale.set(this.size * (1 - after * 0.7), this.size * (1 - after * 0.7), Math.max(this.size * back * (1 - after), 1e-3));
  }
}
