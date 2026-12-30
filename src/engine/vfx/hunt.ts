/** What the cursed hunter calls: thorn roots that close around the enemy, and the ghost of the white stag. */
import { BufferAttribute, Color, DoubleSide, FrontSide, Group, InstancedMesh, Matrix4, Mesh, MeshBasicNodeMaterial, MeshStandardNodeMaterial, OctahedronGeometry, Quaternion, Vector3 } from 'three/webgpu';
import { attribute, float, mix, normalView, positionLocal, positionViewDirection, pow, saturate, sin, smoothstep, step, uniform, vec3 } from '../tsl';
import { u } from '../uniforms';
import { ease, facets, glow, pop, type Shot } from './arcane';

type N = any;
type P3 = [number, number, number];
const TAU = Math.PI * 2;
const random = (seed: number) => { let n = Math.floor(seed * 7919 + 17) % 2147483647; return () => { n = (n * 16807) % 2147483647; return n / 2147483647; }; };
const clamp01 = (x: number) => Math.min(Math.max(x, 0), 1);

/** Collects triangles with one brightness each, lit from above and ahead as if carved out of light. */
class Carving {
  tris: number[][][] = [];
  tone: number[] = [];
  phase: number[] = [];
  constructor(private rnd: () => number, private at: (c: Vector3) => number) {}
  tri(a: Vector3, b: Vector3, c: Vector3, inner: Vector3, lift = 0) {
    const n = b.clone().sub(a).cross(c.clone().sub(a)).normalize(), m = a.clone().add(b).add(c).divideScalar(3);
    if (n.dot(m.clone().sub(inner)) < 0) { [b, c] = [c, b]; n.negate(); }
    this.tris.push([a.toArray(), b.toArray(), c.toArray()]);
    this.tone.push(clamp01(0.40 + 0.34 * n.y + 0.22 * n.z + 0.16 * (this.rnd() - 0.5) + lift));
    this.phase.push(this.at(m) + 0.22 * (this.rnd() - 0.5));
  }
  /** Skin over rings of equal length, both ends closed. */
  loft(rings: Vector3[][], lift: number[] = []) {
    const mid = rings.map((r) => r.reduce((s, p) => s.add(p), new Vector3()).divideScalar(r.length)), n = rings[0].length;
    rings.slice(1).forEach((r, k) => {
      const inner = mid[k].clone().lerp(mid[k + 1], 0.5), up = lift[k] ?? 0;
      for (let i = 0; i < n; i++) {
        const j = (i + 1) % n;
        this.tri(rings[k][i], rings[k][j], r[i], inner, up);
        this.tri(r[i], rings[k][j], r[j], inner, up);
      }
    });
    for (const [r, m, o] of [[rings[0], mid[0], mid[1]], [rings[rings.length - 1], mid[mid.length - 1], mid[mid.length - 2]]] as [Vector3[], Vector3, Vector3][])
      for (let i = 1; i < n - 1; i++) this.tri(r[0], r[i], r[i + 1], o.clone().lerp(m, 0.2));
  }
  /** Tapered branch along a path. */
  tube(path: P3[], radii: number[], n = 4, lift = 0, flat = 1) {
    const pts = path.map((p) => new Vector3(...p));
    this.loft(pts.map((p, i) => {
      const d = pts[Math.min(i + 1, pts.length - 1)].clone().sub(pts[Math.max(i - 1, 0)]).normalize();
      const a = Math.abs(d.x) > 0.9 ? new Vector3(0, 0, 1) : new Vector3(1, 0, 0), s = a.sub(d.clone().multiplyScalar(a.dot(d))).normalize(), t = d.clone().cross(s);
      return Array.from({ length: n }, (_, k) => { const w = ((k + 0.5) / n) * TAU; return p.clone().addScaledVector(s, Math.cos(w) * radii[i] * flat).addScaledVector(t, Math.sin(w) * radii[i]); });
    }), pts.map(() => lift));
  }
  mirror() {
    const n = this.tris.length;
    for (let i = 0; i < n; i++) {
      const [a, b, c] = this.tris[i].map(([x, y, z]) => [-x, y, z]);
      this.tris.push([a, c, b]);
      this.tone.push(this.tone[i]);
      this.phase.push(this.phase[i]);
    }
  }
  geometry() {
    const g = facets(this.tris, this.tone, this.phase);
    g.computeVertexNormals(); // one normal per triangle
    return g;
  }
}

/** One leg over a gallop: swings back straight on the ground, comes forward folded. */
function stride(ph: number, fore: boolean): [number, number, number] {
  const p = ((ph % 1) + 1) % 1, stance = 0.34;
  const on = p < stance, w = on ? p / stance : (p - stance) / (1 - stance);
  const reach = fore ? 0.82 : 0.78, back = fore ? 0.78 : 0.92;
  const swing = on ? reach - (reach + back) * w : -back + (reach + back) * ease(w);
  const fold = on ? 0 : Math.sin(Math.PI * Math.min(w * 1.12, 1)) ** 1.2;
  // three joints: shoulder or hip, knee, fetlock. Forelegs fold back at the knee, hind legs in a zigzag
  return fore ? [swing, 1.75 * fold + 0.04, 0.9 * fold - 0.25 * (on ? 1 - w : 0)] : [swing, 0.35 + 1.15 * fold, -0.45 - 1.0 * fold];
}

/** The white stag: a galloping body of light, about 1.4 m at the shoulder. Leaps out of `at`, runs through `to` and falls to flakes. */
export class Stag implements Shot {
  readonly object = new Group();
  readonly life: number;
  startedAt = -1e3;
  private body = new Group();
  private front = new Group();
  private hind = new Group();
  private neck = new Group();
  private legs: { joints: Group[]; fore: boolean; phase: number }[] = [];
  private flakes: InstancedMesh;
  private prints: InstancedMesh;
  private born = uniform(0);
  private gone = uniform(-1);
  private a = new Vector3();
  private b = new Vector3();
  private seeds: { k: number; off: Vector3; go: Vector3; size: number; spin: number }[] = [];
  constructor(color: string, private size = 1, private flight = 0.9, private from = 0.3, private beat = 0.40) {
    this.life = flight + 0.55;
    const c = uniform(new Color(color)), k: N = attribute('tone', 'float'), ph: N = attribute('phase', 'float');
    const skin = new MeshBasicNodeMaterial();
    // the white stag: light on every plane that looks up, his colour in the shade, thin where one looks straight through him.
    // What is not there yet and what is falling apart glows
    const heat: N = smoothstep(0.16, 0, this.born.sub(ph)).add(smoothstep(0.14, 0, ph.sub(this.gone)));
    const rim: N = pow(float(1).sub(saturate(normalView.dot(positionViewDirection).abs())), 2);
    const light: N = k.add(rim.mul(0.45));
    skin.colorNode = mix(mix(c.mul(vec3(0.10, 0.17, 0.12)), c.mul(vec3(0.62, 0.80, 0.55)), smoothstep(0.16, 0.50, light)), mix(c, vec3(1), 0.68).mul(1.45), smoothstep(0.36, 0.80, light)).add(c.mul(heat).mul(1.6));
    skin.opacityNode = step(ph, this.born).mul(step(this.gone, ph)).mul(light.mul(0.45).add(0.52).clamp(0, 1));
    skin.alphaTest = 0.3;
    skin.transparent = true;
    skin.depthWrite = true;
    skin.side = DoubleSide;
    const rnd = random(3);
    const V = (x: number, y: number, z: number) => new Vector3(x, y, z);
    const part = (parent: Group, z0: number, pivot: P3, build: (g: Carving) => void) => {
      const g = new Carving(rnd, (m) => 0.5 - (m.z + z0) * 0.30);
      build(g);
      const o = new Group(), mesh = new Mesh(g.geometry(), skin);
      mesh.frustumCulled = false;
      o.position.set(...pivot);
      o.add(mesh);
      parent.add(o);
      return o;
    };
    const oval = (y: number, z: number, rx: number, up: number, down: number, n = 8) => Array.from({ length: n }, (_, i) => { const w = ((i + 0.5) / n) * TAU, s = Math.sin(w); return V(Math.cos(w) * rx, y + s * (s > 0 ? up : down), z); });
    // trunk in two halves that bend against each other; origin between them, 1.1 m up
    this.body.position.y = 1.12;
    this.body.add(this.front, this.hind);
    this.object.add(this.body);
    part(this.front, 0.3, [0, 0, 0], (g) => {
      g.loft([oval(-0.02, -0.12, 0.19, 0.21, 0.21), oval(0, 0.18, 0.225, 0.24, 0.29), oval(0.04, 0.44, 0.215, 0.27, 0.33), oval(0.10, 0.62, 0.15, 0.22, 0.27), oval(0.16, 0.72, 0.07, 0.12, 0.14)]);
    });
    part(this.hind, -0.4, [0, 0, 0], (g) => {
      g.loft([oval(-0.02, 0.10, 0.18, 0.20, 0.20), oval(0.0, -0.22, 0.205, 0.20, 0.19), oval(0.05, -0.50, 0.215, 0.19, 0.24), oval(0.05, -0.70, 0.15, 0.14, 0.20), oval(0.05, -0.80, 0.05, 0.06, 0.08)]);
      g.tube([[0, 0.16, -0.74], [0, 0.20, -0.90], [0, 0.10, -1.0]], [0.05, 0.05, 0.005], 4, 0.3); // white flag of a tail
    });
    // neck, mane, head and the crown
    this.neck = part(this.front, 0.9, [0, 0.14, 0.50], (g) => {
      const ring = (y: number, z: number, rx: number, r: number, a: number, n = 7) => Array.from({ length: n }, (_, i) => { const w = ((i + 0.5) / n) * TAU; return V(Math.cos(w) * rx, y + Math.sin(w) * r * Math.cos(a), z - Math.sin(w) * r * Math.sin(a)); });
      g.loft([ring(-0.02, 0.0, 0.15, 0.25, 0.5), ring(0.20, 0.17, 0.118, 0.195, 0.75), ring(0.42, 0.30, 0.092, 0.145, 0.85), ring(0.56, 0.38, 0.082, 0.115, 0.7)]);
      for (let i = 0; i < 6; i++) { const w = i / 5; g.tube([[0.04 * (i % 2 ? 1 : -1), -0.10 + 0.42 * w, 0.16 + 0.22 * w], [0, -0.28 + 0.44 * w, 0.20 + 0.20 * w]], [0.065, 0.004], 4, -0.05); }
      // head: long, narrow, the forehead flat
      const H = (y: number, z: number, rx: number, up: number, dn: number) => { const n = 6; return Array.from({ length: n }, (_, i) => { const w = ((i + 0.5) / n) * TAU, s = Math.sin(w); return V(Math.cos(w) * rx, y + s * (s > 0 ? up : dn), z); }); };
      g.loft([H(0.62, 0.30, 0.06, 0.05, 0.08), H(0.61, 0.40, 0.092, 0.08, 0.12), H(0.565, 0.54, 0.074, 0.065, 0.10), H(0.50, 0.70, 0.048, 0.05, 0.06), H(0.475, 0.77, 0.032, 0.03, 0.035)], [0.05, 0.05, 0.05, 0.05]);
    });
    const crown = part(this.neck, 1.3, [0, 0, 0], (g) => {
      const t = (path: P3[], r: number[], n = 4) => g.tube(path, r, n, 0.30);
      t([[0.045, 0.68, 0.36], [0.13, 0.80, 0.27], [0.30, 0.94, 0.12], [0.44, 1.14, 0.05], [0.46, 1.36, 0.12], [0.36, 1.56, 0.20]], [0.036, 0.034, 0.031, 0.028, 0.022, 0.004], 5);
      t([[0.08, 0.73, 0.33], [0.15, 0.78, 0.48], [0.17, 0.92, 0.58]], [0.026, 0.020, 0.003]);
      t([[0.17, 0.84, 0.24], [0.25, 0.92, 0.38], [0.26, 1.08, 0.45]], [0.024, 0.019, 0.003]);
      t([[0.37, 1.03, 0.09], [0.45, 1.10, 0.24], [0.45, 1.28, 0.32]], [0.024, 0.019, 0.003]);
      t([[0.45, 1.20, 0.06], [0.60, 1.30, 0.02], [0.66, 1.46, 0.06]], [0.023, 0.018, 0.003]);
      t([[0.46, 1.36, 0.12], [0.55, 1.50, 0.20], [0.55, 1.64, 0.26]], [0.021, 0.017, 0.003]);
      g.tube([[0.08, 0.66, 0.33], [0.19, 0.71, 0.27], [0.27, 0.70, 0.22]], [0.028, 0.045, 0.004], 4, 0, 0.6); // ear
      g.mirror();
    });
    crown.renderOrder = 1;
    // legs: three pieces each
    const leg = (fore: boolean, s: number, phase: number) => {
      const root = fore ? this.front : this.hind, x = 0.115 * s, z = fore ? 0.42 : -0.56, y = fore ? -0.10 : 0.0;
      const L = fore ? [0.46, 0.36, 0.20] : [0.44, 0.42, 0.24];
      const R = fore ? [[0.095, 0.060], [0.045, 0.030], [0.030, 0.036]] : [[0.135, 0.070], [0.055, 0.032], [0.032, 0.036]];
      const joints: Group[] = [];
      let parent: Group = root, at: P3 = [x, y, z];
      L.forEach((l, i) => {
        const j = part(parent, z, at, (g) => {
          const r = R[i], n = i ? 4 : 6;
          g.tube([[0, i ? 0.02 : 0.10, 0], [0, -l * 0.3, 0], [0, -l, 0]], [r[0] * (i ? 1 : 0.8), r[0], r[1]], n, i === 2 ? 0.25 : 0, i ? 1 : 0.7);
          if (i === 2) g.tube([[0, -l + 0.02, 0.0], [0, -l - 0.07, 0.045]], [0.036, 0.050], 4, 0.45); // hoof
        });
        joints.push(j);
        parent = j;
        at = [0, -l, 0];
      });
      this.legs.push({ joints, fore, phase });
    };
    leg(false, 1, 0.00);
    leg(false, -1, 0.12);
    leg(true, 1, 0.46);
    leg(true, -1, 0.60);
    // flakes that stay behind in the air
    const fl = new OctahedronGeometry(1, 0);
    this.flakes = new InstancedMesh(fl, glow(c.mul(2.2), float(0.8)), 90);
    this.flakes.frustumCulled = false;
    const q = random(11);
    this.seeds = Array.from({ length: 90 }, (_, i) => ({ k: (i + q()) / 90, off: V((q() - 0.5) * 0.5, 0.35 + q() * 1.5, (q() - 0.5) * 1.3), go: V((q() - 0.5) * 0.7, 0.25 + q() * 0.9, (q() - 0.2) * 1.4), size: 0.014 + 0.030 * q() ** 2, spin: q() * 6 }));
    // cloven prints that glow on the ground
    const pr = [[[0.012, 0, 0.09], [0.07, 0, -0.01], [0.012, 0, -0.07]], [[-0.012, 0, 0.09], [-0.012, 0, -0.07], [-0.07, 0, -0.01]]];
    this.prints = new InstancedMesh(facets(pr, [1, 0.8]), glow(mix(c, vec3(1), 0.25).mul(2.0), float(0.75)), 16);
    this.prints.frustumCulled = false;
    this.object.visible = false;
    this.world.add(this.flakes, this.prints);
  }
  private world = new Group();
  fire(at: Vector3, to?: Vector3) {
    this.startedAt = u.now.value;
    this.a.copy(at);
    this.b.copy(to ?? at);
    this.object.visible = true;
    this.object.add(this.world);
    this.update();
  }
  /** Where its feet are at the share k of the way: a leap down from the bow, then flat bounds. */
  private path(k: number, out: Vector3) {
    out.lerpVectors(this.a, this.b, k);
    const down = clamp01(k / this.from);
    const y0 = this.a.y - 1.05 * this.size * 0.45;
    out.y = this.b.y * k + Math.max(y0, 0) * (1 - down * down) + 0.22 * Math.sin(Math.PI * down) * (y0 > 0.05 ? 1 : 0);
    return out;
  }
  update() {
    const t = u.now.value - this.startedAt, k = clamp01(t / this.flight), beat = (t + 0.05) / this.beat;
    const dx = this.b.x - this.a.x, dz = this.b.z - this.a.z, yaw = Math.atan2(dx, dz), far = Math.hypot(dx, dz) || 1;
    const p = this.path(k, new Vector3());
    // while it leaves the string it is small and stretched, two bounds later it is itself
    const s = this.size * (0.30 + 0.70 * ease(t / (this.flight * this.from * 1.1)));
    const bound = Math.sin(beat * TAU);
    this.body.parent!.position.set(0, 0, 0);
    this.body.position.set(p.x, p.y + (1.12 + 0.075 * Math.sin(beat * TAU * 2 + 0.6)) * s, p.z);
    this.body.scale.setScalar(s);
    this.body.rotation.set(0, yaw, 0);
    this.body.rotateX(-Math.atan2(this.b.y, far) * ease(k / 0.5) + 0.13 * bound);
    this.front.rotation.x = -0.13 * bound;
    this.hind.rotation.x = 0.26 * Math.sin(beat * TAU + 0.5);
    this.neck.rotation.x = 0.16 - 0.20 * bound;
    for (const l of this.legs) {
      const [a, b, c] = stride(beat + l.phase, l.fore);
      // positive swing brings the hoof ahead (+Z), so the joint turns the other way round x
      l.joints[0].rotation.x = -a;
      l.joints[1].rotation.x = b;
      l.joints[2].rotation.x = c;
    }
    this.born.value = -0.2 + 1.5 * ease(t / 0.24);
    this.gone.value = -0.25 + 1.5 * clamp01((t - this.flight * 0.64) / (this.flight * 0.40));
    this.body.visible = this.gone.value < 1.15;
    const m = new Matrix4(), q = new Quaternion(), up = new Vector3(0, 1, 0), at = new Vector3(), sc = new Vector3(), dir = new Vector3(dx, 0, dz).divideScalar(far), side = new Vector3(dir.z, 0, -dir.x);
    this.seeds.forEach((f, i) => {
      const own = t - f.k * this.flight, w = clamp01(own / 0.5);
      this.path(f.k, at);
      const g = this.size * (0.35 + 0.65 * ease(f.k / this.from));
      at.addScaledVector(side, f.off.x * g + f.go.x * own).addScaledVector(dir, f.off.z * g + f.go.z * own * (1 - 0.5 * w)).addScaledVector(up, f.off.y * g + f.go.y * own);
      const r = own > 0 && w < 1 ? f.size * (1 - w) * (0.6 + 0.4 * Math.min(own / 0.06, 1)) * this.size : 1e-4;
      this.flakes.setMatrixAt(i, m.compose(at, q.setFromAxisAngle(up, f.spin + own * 5), sc.set(r, r * 1.9, r)));
    });
    this.flakes.instanceMatrix.needsUpdate = true;
    q.setFromAxisAngle(up, yaw);
    for (let i = 0; i < 16; i++) {
      const kk = this.from + (1 - this.from) * ((i + 0.5) / 16), own = t - kk * this.flight;
      this.path(kk, at).addScaledVector(side, (i % 2 ? 0.11 : -0.11) * this.size);
      const r = own > 0 && this.b.y < 0.1 ? this.size * 1.15 * pop(own / 0.08) * (1 - ease((own - 0.12) / 0.36)) : 1e-4;
      at.y = 0.03;
      this.prints.setMatrixAt(i, m.compose(at, q, sc.setScalar(Math.max(r, 1e-4))));
    }
    this.prints.instanceMatrix.needsUpdate = true;
  }
}

/** Roots with thorns that shoot out of the ground in a ring, lean out, and at `close` seconds clench like a fist. */
export class Thorns implements Shot {
  readonly object = new Group();
  startedAt = -1e3;
  private grow = uniform(0);
  private shut = uniform(0);
  private heat = uniform(0);
  private time = uniform(0);
  constructor(color: string, radius = 1.0, height = 1.9, readonly life = 2.0, count = 10, private close = 0.45, seed = 1) {
    const rnd = random(seed + 1);
    const c = uniform(new Color(color));
    const pos: number[] = [], shut: number[] = [], base: number[] = [], tone: number[] = [], along: number[] = [], late: number[] = [], vein: number[] = [];
    const N = 7, S = 5;
    const add = (tri: { o: Vector3; s: Vector3; w: number; lit?: number }[], b: Vector3, inner: Vector3, tn: number, delay: number) => {
      const n = tri[1].o.clone().sub(tri[0].o).cross(tri[2].o.clone().sub(tri[0].o));
      if (n.dot(tri[0].o.clone().sub(inner)) < 0) tri = [tri[0], tri[2], tri[1]];
      for (const v of tri) { pos.push(...v.o.toArray()); shut.push(...v.s.toArray()); base.push(...b.toArray()); tone.push(tn); along.push(v.w); late.push(delay); vein.push(v.lit ?? 0); }
    };
    const root = (a: number, r: number, h: number, thick: number, delay: number, lean: number) => {
      const out = new Vector3(Math.cos(a), 0, Math.sin(a)), side = new Vector3(-out.z, 0, out.x), b = out.clone().multiplyScalar(r).setY(-0.12);
      const seam = Math.floor(rnd() * S); // one glowing vein winds up along an edge of the root
      const twist = (rnd() - 0.5) * 0.5, wob = Array.from({ length: N + 1 }, () => [(rnd() - 0.5) * 0.10, (rnd() - 0.5) * 0.10]);
      // the same root twice: standing open like a claw, and bent over the middle
      const open = (w: number) => b.clone().addScaledVector(out, lean * h * w * w * 0.55 + wob[Math.round(w * N)][0] * w).addScaledVector(side, twist * h * w * w * 0.4 + wob[Math.round(w * N)][1]).setY(-0.12 + h * w * (1 - 0.12 * w));
      const bent = (w: number) => {
        const th = w * 2.15, R = h * 0.52;
        return b.clone().addScaledVector(out, 0.10 * Math.sin(w * 3) - R * (1 - Math.cos(th)) * 0.95 + wob[Math.round(w * N)][0] * w).addScaledVector(side, twist * h * w * 0.75 + wob[Math.round(w * N)][1]).setY(-0.12 + R * Math.sin(th) * 1.28);
      };
      const rings = [open, bent].map((f) => Array.from({ length: N + 1 }, (_, i) => {
        const w = i / N, p = f(w), d = f(Math.min(w + 1 / N, 1)).sub(f(Math.max(w - 1 / N, 0))).normalize();
        const s = side.clone().sub(d.clone().multiplyScalar(side.dot(d))).normalize(), t = d.clone().cross(s), R = thick * (1 - w) ** 0.8 * (i % 2 ? 1.0 : 1.18) + 0.004;
        return { p, d, s, t, ring: Array.from({ length: S }, (_, k) => { const g = ((k + i * 0.35) / S) * TAU; return p.clone().addScaledVector(s, Math.cos(g) * R).addScaledVector(t, Math.sin(g) * R); }) };
      }));
      for (let i = 0; i < N; i++) for (let k = 0; k < S; k++) {
        const l = (k + 1) % S, w = i / N, f = 0.34 + 0.5 * rnd() + (k === 1 ? 0.2 : 0);
        const v = (n: number, j: number) => ({ o: rings[0][n].ring[j], s: rings[1][n].ring[j], w: n / N, lit: j === seam ? 1 : 0 });
        add([v(i, k), v(i, l), v(i + 1, k)], b, rings[0][i].p, f, delay);
        add([v(i + 1, k), v(i, l), v(i + 1, l)], b, rings[0][i].p, f * (0.85 + 0.3 * w), delay);
      }
      // thorns: three-sided, pale at the point
      for (let i = 1; i < N; i++) for (let q = 0; q < 2; q++) {
        const g = rnd() * TAU, len = thick * (2.6 - 1.3 * (i / N)), wd = thick * 0.42 * (1 - 0.5 * (i / N));
        const spike = rings.map((r) => {
          const o = r[i], n = o.s.clone().multiplyScalar(Math.cos(g)).addScaledVector(o.t, Math.sin(g)), m = o.d.clone().cross(n), root_ = o.p.clone().addScaledVector(n, thick * (1 - i / N) ** 0.8 * 0.7);
          return [root_.clone().addScaledVector(o.d, -wd), root_.clone().addScaledVector(o.d, wd * 0.6).addScaledVector(m, wd), root_.clone().addScaledVector(o.d, wd * 0.6).addScaledVector(m, -wd), root_.clone().addScaledVector(n, len).addScaledVector(o.d, len * 0.45)];
        });
        const mid = spike[0][0].clone().add(spike[0][1]).add(spike[0][2]).divideScalar(3), v = (j: number) => ({ o: spike[0][j], s: spike[1][j], w: i / N });
        for (const [x, y] of [[0, 1], [1, 2], [2, 0]]) add([v(x), v(y), v(3)], b, mid, 0.95 + 0.25 * rnd(), delay);
      }
    };
    for (let i = 0; i < count; i++) root(((i + rnd() * 0.5) / count) * TAU, radius * (0.92 + 0.16 * rnd()), height * (0.86 + 0.28 * rnd()), 0.082 + 0.022 * rnd(), (i % 3) * 0.035 + 0.03 * rnd(), 0.55 + 0.3 * rnd());
    for (let i = 0; i < count; i++) root(((i + 0.5 + rnd() * 0.4) / count) * TAU, radius * (1.15 + 0.25 * rnd()), height * (0.30 + 0.24 * rnd()), 0.050 + 0.016 * rnd(), 0.05 + 0.06 * rnd(), 0.9 + 0.5 * rnd());
    const g = facets([], []);
    const set = (n: string, a: number[], s: number) => g.setAttribute(n, new BufferAttribute(new Float32Array(a), s));
    set('position', pos, 3); set('shut', shut, 3); set('base', base, 3); set('tone', tone, 1); set('along', along, 1); set('late', late, 1); set('vein', vein, 1);
    const m = new MeshStandardNodeMaterial({ roughness: 0.85, flatShading: true });
    m.side = FrontSide;
    const k: N = attribute('tone', 'float'), w: N = attribute('along', 'float'), v: N = attribute('vein', 'float');
    const g0: N = this.grow.sub(attribute('late', 'float').mul(3.2)).clamp(0, 1);
    const up: N = float(1).sub(float(1).sub(g0).pow(2.4));
    const bend: N = this.shut.mul(w.mul(0.5).add(0.6)).clamp(0, 1.08);
    const at: N = mix(positionLocal, attribute('shut', 'vec3'), bend), b0: N = attribute('base', 'vec3');
    m.positionNode = mix(b0, at, vec3(up.mul(0.5).add(0.5).mul(step(0.001, up)), up, up.mul(0.5).add(0.5).mul(step(0.001, up)))).toVar();
    const bark = vec3(0.135, 0.092, 0.058), pale = vec3(0.62, 0.52, 0.36);
    m.colorNode = mix(mix(bark.mul(0.45), bark.mul(1.7), k.mul(0.9)), pale, smoothstep(0.92, 1.12, k));
    m.emissiveNode = c.mul(pow(v, 3.5).mul(1.5).mul(float(1.1).sub(w)).add(smoothstep(0.35, 0, w).mul(0.10))).mul(this.heat).mul(sin(this.time.mul(9).sub(w.mul(7))).mul(0.25).add(0.9)).mul(u.glow);
    const mesh = new Mesh(g, m);
    mesh.castShadow = true;
    mesh.frustumCulled = false;
    this.object.add(mesh);
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.position.set(at.x, 0, at.z);
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt;
    this.time.value = t;
    const end = ease((t - this.life + 0.45) / 0.45);
    this.grow.value = Math.min(t / 0.24, 1.5) * (1 - end) + (end >= 1 ? -1 : 0);
    const c = (t - this.close) / 0.17;
    this.shut.value = c <= 0 ? -0.05 * ease(t / this.close) : pop(c) * (1 + 0.02 * Math.sin(t * 34) * Math.exp(-3 * c * 0.17));
    this.heat.value = (0.7 * ease(t / 0.2) + 1.5 * (c > 0 ? Math.exp(-2.6 * (t - this.close)) : 0)) * (1 - end);
    this.object.rotation.y = 0.10 * ease(c);
  }
}
