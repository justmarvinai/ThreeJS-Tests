/** Living things and their smoke: low-poly bees that follow a path, bees that circle a hive, and
 *  smoke made of facets that stays in the air where its source has been. */
import {
  BufferAttribute, BufferGeometry, Color, DoubleSide, Group, IcosahedronGeometry, InstancedMesh, Matrix4, MeshBasicNodeMaterial,
  MeshStandardNodeMaterial, OctahedronGeometry, Quaternion, Vector3,
} from 'three/webgpu';
import { attribute, float, instanceIndex, positionLocal, sin, vec3 } from '../tsl';
import { u } from '../uniforms';
import { ease, pop, type Shot } from './arcane';

type N = any;
type Path = (t: number, out: Vector3) => number; // position at time t, returns the size (0 = gone)

const DARK = '#1d120c', AMBER = '#e08f12', LIGHT = '#f6b93a', FUR = '#8a5a1c', WING = '#efe6cf';

/** A bee one unit long, looks to +Z: striped abdomen, furry thorax, dark head, two wings that beat. */
function beeGeometry() {
  const pos: number[] = [], col: number[] = [], wing: number[] = [];
  const c = new Color();
  const tri = (a: number[], b: number[], d: number[], hex: string, w = [0, 0, 0]) => {
    pos.push(...a, ...b, ...d);
    c.set(hex);
    for (let i = 0; i < 3; i++) col.push(c.r, c.g, c.b);
    wing.push(...w);
  };
  const rings: [number, number, number][] = [[-0.56, 0.02, -0.04], [-0.42, 0.15, -0.02], [-0.25, 0.215, 0], [-0.09, 0.185, 0.02], [0.0, 0.09, 0.03], [0.13, 0.195, 0.04], [0.28, 0.11, 0.03], [0.42, 0.125, 0.0], [0.54, 0.03, -0.02]];
  const tone = [DARK, AMBER, DARK, LIGHT, FUR, FUR, DARK, DARK];
  const at = ([z, r, y]: number[], i: number) => [r * Math.cos((i / 5) * Math.PI * 2 + 0.3), y + r * Math.sin((i / 5) * Math.PI * 2 + 0.3), z];
  for (let k = 0; k < tone.length; k++) for (let i = 0; i < 5; i++) {
    const a = at(rings[k], i), b = at(rings[k], i + 1), d = at(rings[k + 1], i + 1), e = at(rings[k + 1], i);
    tri(a, b, d, tone[k]);
    tri(a, d, e, tone[k]);
  }
  for (const s of [1, -1]) {
    const a = [0.05 * s, 0.19, 0.2], b = [0.44 * s, 0.24, 0.1], d = [0.62 * s, 0.24, -0.26], e = [0.16 * s, 0.2, -0.2];
    tri(a, b, d, WING, [0, 0.7, 1]);
    tri(a, d, e, WING, [0, 1, 0.2]);
  }
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3));
  g.setAttribute('color', new BufferAttribute(new Float32Array(col), 3));
  g.setAttribute('wing', new BufferAttribute(new Float32Array(wing), 1));
  g.computeVertexNormals();
  return g;
}

function bees(count: number, size: number) {
  const m = new MeshStandardNodeMaterial({ roughness: 0.55, flatShading: true, side: DoubleSide });
  const c: N = attribute('color', 'vec3');
  m.colorNode = c;
  m.emissiveNode = c.mul(0.38); // they have to be seen against the dark
  // every bee beats its wings in its own time; the offset is applied after the instance matrix
  const beat: N = sin(u.now.mul(58).add(float(instanceIndex).mul(2.399)));
  m.positionNode = positionLocal.add(vec3(0, attribute('wing', 'float').mul(beat).mul(size * 0.42), 0));
  const mesh = new InstancedMesh(beeGeometry(), m, count);
  mesh.frustumCulled = false;
  return mesh;
}

const X = new Vector3(), Y = new Vector3(), Z = new Vector3(), UP = new Vector3(0, 1, 0);
const p0 = new Vector3(), p1 = new Vector3(), sv = new Vector3(), mat = new Matrix4(), rot = new Quaternion();

/** Sets the bee on its path: it looks where it flies, but never climbs or dives head over heels. */
function put(mesh: InstancedMesh, i: number, path: Path, t: number, size: number) {
  const k = path(t, p0);
  path(t + 0.02, p1);
  Z.subVectors(p1, p0);
  Z.y *= 0.6;
  if (Z.lengthSq() < 1e-8) Z.set(0, 0, 1);
  Z.normalize();
  X.crossVectors(UP, Z);
  if (X.lengthSq() < 1e-4) X.set(1, 0, 0);
  X.normalize();
  Y.crossVectors(Z, X);
  rot.setFromRotationMatrix(mat.makeBasis(X, Y, Z));
  mesh.setMatrixAt(i, mat.compose(p0, rot, sv.setScalar(Math.max(size * k, 1e-4))));
  return k;
}

const rnd = (a: number, b: number) => a + Math.random() * (b - a);

export interface SwarmOptions {
  /** strike: gather above, dive at the target, sting, part of them comes home. dance: circle the
   *  target and go back. leave: rise in a spiral and fly on */
  way?: 'strike' | 'dance' | 'leave';
  color?: string;
  count?: number;
  size?: number;
  life?: number;
  /** seconds they gather before they dive, seconds they sting */
  hover?: number;
  sting?: number;
  /** where they gather, from `at` */
  over?: [number, number, number];
}

export class Swarm implements Shot {
  readonly object = new Group();
  readonly life: number;
  startedAt = -1e3;
  private mesh: InstancedMesh;
  private drops: InstancedMesh;
  private paths: Path[] = [];
  private carry: boolean[] = [];
  private count: number;
  private size: number;

  constructor(private o: SwarmOptions, private home?: (out: Vector3) => void) {
    this.count = o.count ?? 90;
    this.size = o.size ?? 0.075;
    this.life = o.life ?? 2.6;
    this.mesh = bees(this.count, this.size);
    const gold = new MeshBasicNodeMaterial();
    gold.color = new Color(o.color ?? '#ffb21e').multiplyScalar(1.5);
    this.drops = new InstancedMesh(new OctahedronGeometry(1, 0), gold, this.count);
    this.drops.frustumCulled = false;
    this.object.add(this.mesh, this.drops);
    this.object.visible = false;
  }

  fire(at: Vector3, to?: Vector3) {
    this.startedAt = u.now.value;
    this.object.visible = true;
    const way = this.o.way ?? 'strike';
    const a = at.clone(), b = (to ?? at).clone();
    this.carry = [];
    this.paths = Array.from({ length: this.count }, (_, i) => {
      this.carry.push(way === 'strike' && i % 3 === 0);
      return way === 'strike' ? this.strike(a, b, i) : way === 'dance' ? this.dance(a, b) : this.leave(a, b);
    });
    this.update();
  }

  private strike(a: Vector3, b: Vector3, i: number): Path {
    const hover = this.o.hover ?? 0.7, sting = this.o.sting ?? 0.6;
    const c = a.clone().add(sv.fromArray(this.o.over ?? [0, 0.4, 0.45]));
    const born = rnd(0, hover * 0.6), send = hover + rnd(0, 0.26), flight = rnd(0.34, 0.46);
    const gone = send + flight + sting * rnd(0.7, 1.15);
    const dir = Math.random() < 0.85 ? 1 : -1, w = rnd(5.5, 9) * dir, th = rnd(0, 6.3), r = rnd(0.28, 0.72), h = rnd(-0.2, 0.28);
    const w2 = rnd(8, 14) * (Math.random() < 0.5 ? 1 : -1), r2 = rnd(0.16, 0.52), h2 = rnd(-0.55, 0.5), ph = rnd(0, 6.3);
    const side = new Vector3().subVectors(b, a).cross(UP).normalize().multiplyScalar(rnd(-0.55, 0.55)), lift = rnd(0.05, 0.6);
    const off = new Vector3(rnd(-1, 1), rnd(0.5, 1.6), rnd(-0.6, 1)).normalize().multiplyScalar(rnd(1.4, 2.4));
    const back = i % 3 === 0, way = rnd(0.5, 0.75);
    const h0 = new Vector3(), q = new Vector3(), e = new Vector3();
    return (t, out) => {
      const g = ease((t - born) / 0.4);
      const an = th + w * t;
      out.set(c.x + Math.cos(an) * r, c.y + h + 0.08 * Math.sin(an * 1.7 + ph), c.z + Math.sin(an) * r * 0.8);
      out.lerpVectors(a, out, g);
      const d = Math.min(Math.max((t - send) / flight, 0), 1), k = d * d * (1.8 - 0.8 * d);
      if (k > 0) {
        const s = ph + w2 * t, rr = r2 * (0.45 + 0.55 * Math.abs(Math.sin(s * 0.53)));
        q.set(b.x + Math.cos(s) * rr, b.y + h2 + 0.1 * Math.sin(s * 1.3), b.z + Math.sin(s) * rr);
        out.lerp(q, k);
        const arc = Math.sin(Math.PI * k);
        out.addScaledVector(side, arc);
        out.y += lift * arc;
      }
      const left = t - gone;
      if (left > 0 && back) {
        this.home ? this.home(h0) : h0.copy(a);
        const m = ease(left / way);
        e.set(Math.cos(ph + t * 9) * 0.07, 0.04 + 0.03 * Math.sin(t * 11 + ph), Math.sin(ph + t * 9) * 0.07).add(h0);
        out.lerp(e, m);
        out.addScaledVector(side, Math.sin(Math.PI * m) * -0.8);
        out.y += Math.sin(Math.PI * m) * (0.25 + lift * 0.7);
        return 1 - ease((left - way) / 0.16);
      }
      if (left > 0) out.addScaledVector(off, left * (0.4 + left));
      return pop((t - born) / 0.16) * (t < born ? 0 : 1) * (1 - ease((left - 0.25) / 0.4));
    };
  }

  private dance(a: Vector3, b: Vector3): Path {
    const L = this.life, born = rnd(0, L * 0.28), end = L - rnd(0.25, 0.75);
    const w = rnd(2.6, 4.4), th = rnd(0, 6.3), r = rnd(0.62, 1.12), y0 = rnd(-0.75, 0.5), rise = rnd(0.1, 0.5), ph = rnd(0, 6.3);
    return (t, out) => {
      const an = th + w * t;
      out.set(b.x + Math.cos(an) * r, b.y + y0 + rise * (t / L) + 0.12 * Math.sin(an * 2 + ph), b.z + Math.sin(an) * r);
      out.lerp(a, 1 - ease((t - born) / 0.6) * (1 - ease((t - end + 0.5) / 0.5)));
      return t < born ? 0 : pop((t - born) / 0.2) * (1 - ease((t - end) / 0.12));
    };
  }

  private leave(a: Vector3, b: Vector3): Path {
    const L = this.life, born = rnd(0, L * 0.42), span = L - born - rnd(0, 0.2);
    const w = rnd(3.4, 6), th = rnd(0, 6.3), r = rnd(0.2, 0.55), ph = rnd(0, 6.3);
    return (t, out) => {
      const k = Math.min(Math.max((t - born) / span, 0), 1), an = th + w * (t - born), rr = r * Math.min(k * 4, 1) * (1 + 1.6 * k * k);
      out.lerpVectors(a, b, k * k * (1.5 - 0.5 * k));
      out.x += Math.cos(an) * rr;
      out.y += 0.35 * Math.sin(Math.PI * k) + 0.06 * Math.sin(an * 1.6 + ph);
      out.z += Math.sin(an) * rr;
      return t < born ? 0 : Math.min((t - born) / 0.12, 1) * (1 - ease((k - 0.78) / 0.22));
    };
  }

  update() {
    const t = u.now.value - this.startedAt;
    for (let i = 0; i < this.count; i++) {
      const k = put(this.mesh, i, this.paths[i], t, this.size);
      // honey under those that come home
      const full = this.carry[i] ? ease((t - (this.o.hover ?? 0.7) - 0.75) / 0.25) * k : 0;
      p0.y -= this.size * 0.42;
      this.drops.setMatrixAt(i, mat.compose(p0, rot.identity(), sv.set(0.2, 0.32, 0.2).multiplyScalar(Math.max(this.size * full, 1e-4))));
    }
    this.mesh.instanceMatrix.needsUpdate = true;
    this.drops.instanceMatrix.needsUpdate = true;
  }
}

/** A handful of bees that circle something all the time; some of them always near, some on longer ways. */
export class Hum {
  readonly object: InstancedMesh;
  readonly origin = new Vector3();
  strength = 1;
  private paths: Path[];
  constructor(o: { count?: number; radius?: number; height?: number; size?: number }) {
    const n = o.count ?? 12, R = o.radius ?? 0.5, H = o.height ?? 0.7, L = Math.PI * 2;
    this.size = o.size ?? 0.055;
    this.object = bees(n, this.size);
    this.paths = Array.from({ length: n }, (_, i) => {
      const w = rnd(1.1, 2.2) * (i % 4 ? 1 : -1), th = (i / n) * L, r = R * rnd(0.75, 1.35), y = H * (((i * 0.618) % 1) - 0.5), a = rnd(0, L), b = rnd(0, L);
      return (t, out) => {
        const an = th + w * t + 0.5 * Math.sin(t * 0.9 + a), rr = r * (1 + 0.22 * Math.sin(t * 1.7 + b));
        out.set(Math.cos(an) * rr, y + 0.16 * Math.sin(t * 1.3 + a) + 0.04 * Math.sin(t * 5.1 + b), Math.sin(an) * rr).add(this.origin);
        return 1;
      };
    });
  }
  private size: number;
  update() {
    this.object.visible = this.strength > 0.01;
    for (let i = 0; i < this.paths.length; i++) put(this.object, i, this.paths[i], u.now.value, this.size * Math.min(this.strength * this.paths.length - i, 1) * +(this.strength * this.paths.length > i));
    this.object.instanceMatrix.needsUpdate = true;
  }
}

// smoke lights itself a little, so its facets stay soft and never read as stones
const haze = (color: string) => {
  const m = new MeshStandardNodeMaterial({ color: new Color(color), roughness: 1, flatShading: true });
  m.emissive = new Color(color).multiplyScalar(0.20);
  return m;
};
const GLOWING = new Color('#ffd27a'), CLEAR = new Color('#ffffff'), tint = new Color();
/** warm from the embers at first, then pale */
const cooled = (k: number) => tint.copy(GLOWING).lerp(CLEAR, ease(k * 5));

/** Smoke in facets: chunks are born at the source, swell, drift up and crumble. A moving source
 *  draws its path into the air. */
export class Smoke {
  readonly object: InstancedMesh;
  readonly origin = new Vector3();
  strength = 1;
  private last?: Vector3;
  private due = 0;
  private next = 0;
  private parts: { p: Vector3; v: Vector3; q: Quaternion; axis: Vector3; born: number; s: number; life: number }[] = [];
  constructor(private o: { color?: string; rate?: number; trail?: number; size?: number; life?: number; count?: number }) {
    this.object = new InstancedMesh(new IcosahedronGeometry(1, 0), haze(o.color ?? '#a9a49a'), o.count ?? 90);
    for (let i = 0; i < this.object.count; i++) this.object.setColorAt(i, CLEAR);
    this.object.frustumCulled = false;
  }
  update(dt: number) {
    const now = u.now.value, n = this.object.count;
    const { rate = 9, trail = 16, size = 0.06, life = 1.3 } = this.o;
    this.last ??= this.origin.clone();
    const way = this.last.distanceTo(this.origin);
    const jump = way > 1.2; // the clip was changed or scrubbed
    const fast = jump ? 0 : Math.max(way - 2.2 * dt, 0); // only a real swing leaves a track
    this.due += this.strength * (rate * dt + trail * fast);
    const born = Math.min(Math.floor(this.due), 14);
    this.due = Math.min(this.due - born, 1);
    for (let i = 0; i < born; i++) {
      const p = this.last.clone().lerp(this.origin, jump ? 1 : (i + Math.random()) / born);
      p.add(sv.set(rnd(-1, 1), rnd(-0.6, 1), rnd(-1, 1)).multiplyScalar(size * (0.4 + Math.min(fast * 16, 1.9))));
      this.parts[this.next] = {
        p, born: now, s: size * rnd(0.35, 1.15) ** (fast > 0.02 ? 1.5 : 1) * (1 + Math.min(fast * 5, 0.6)), life: life * rnd(0.65, 1.2), axis: new Vector3().randomDirection(), q: new Quaternion().random(),
        v: new Vector3(rnd(-0.09, 0.09), rnd(0.26, 0.46), rnd(-0.09, 0.09)),
      };
      this.next = (this.next + 1) % n;
    }
    this.last.copy(this.origin);
    for (let i = 0; i < n; i++) {
      const o = this.parts[i];
      const k = o ? (now - o.born) / o.life : 1;
      if (!o || k >= 1 || k < 0) {
        this.object.setMatrixAt(i, mat.makeScale(1e-4, 1e-4, 1e-4));
        continue;
      }
      o.p.addScaledVector(o.v, dt);
      const s = o.s * (0.35 + 1.0 * ease(k * 3)) * (1 - k ** 2.4);
      rot.setFromAxisAngle(o.axis, k * 2.2).multiply(o.q);
      this.object.setMatrixAt(i, mat.compose(o.p, rot, sv.setScalar(Math.max(s, 1e-4))));
      this.object.setColorAt(i, cooled(k));
    }
    this.object.instanceMatrix.needsUpdate = true;
    this.object.instanceColor!.needsUpdate = true;
  }
}

/** A cloud of the same smoke, thrown from `at` towards `to`: tight at first, then it billows and rises. */
export class Puff implements Shot {
  readonly object: InstancedMesh;
  startedAt = -1e3;
  private parts: { a: Vector3; v: Vector3; q: Quaternion; axis: Vector3; s: number; late: number; born: number }[] = [];
  constructor(color = '#9a948a', private count = 28, private size = 0.13, private spread = 0.35, readonly life = 1.5) {
    this.object = new InstancedMesh(new IcosahedronGeometry(1, 0), haze(color), count);
    for (let i = 0; i < count; i++) this.object.setColorAt(i, CLEAR);
    this.object.frustumCulled = false;
    this.object.visible = false;
  }
  fire(at: Vector3, to?: Vector3) {
    this.startedAt = u.now.value;
    this.object.visible = true;
    const way = new Vector3().subVectors(to ?? at, at);
    this.parts = Array.from({ length: this.count }, (_, i) => {
      const f = Math.sqrt((i + 1) / this.count); // the first ones fly furthest
      return {
        a: at.clone(), v: way.clone().multiplyScalar(f).add(new Vector3().randomDirection().multiplyScalar(this.spread * rnd(0.3, 1))), q: new Quaternion().random(),
        axis: new Vector3().randomDirection(), s: this.size * rnd(0.45, 1) * (0.6 + 0.4 * f), late: rnd(0.6, 1), born: (1 - f) * 0.10,
      };
    });
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt;
    this.parts.forEach((o, i) => {
      const k = Math.min(Math.max((t - o.born) / ((this.life - o.born) * o.late), 0), 1), out = 1 - (1 - k) ** 4;
      p0.copy(o.a).addScaledVector(o.v, out);
      p0.y = Math.max(p0.y + 0.55 * k * k + 0.12 * k, o.s * 0.5);
      rot.setFromAxisAngle(o.axis, out * 2.6).multiply(o.q);
      this.object.setMatrixAt(i, mat.compose(p0, rot, sv.setScalar(Math.max(o.s * Math.min(k * 9, 1) * (0.55 + 0.6 * out) * (1 - k ** 2.6), 1e-4))));
      this.object.setColorAt(i, cooled(k * 0.7));
    });
    this.object.instanceMatrix.needsUpdate = true;
    this.object.instanceColor!.needsUpdate = true;
  }
}
