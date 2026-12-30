/** The sea, all of it built from facets: a breaker with a ship in its crest, a bubble that shelters, splashes. */
import {
  BoxGeometry, BufferAttribute, BufferGeometry, Color, Euler, Group, IcosahedronGeometry, InstancedMesh, Matrix4, Mesh,
  MeshStandardNodeMaterial, DoubleSide, OctahedronGeometry, Quaternion, Vector3,
} from 'three/webgpu';
import { attribute, float, mix, normalView, positionLocal, positionViewDirection, pow, saturate, smoothstep, step, uniform, vec3 } from '../tsl';
import { u } from '../uniforms';
import { ease, facets, glow, type Shot } from './arcane';

type N = any;
type P2 = [number, number];
const TAU = Math.PI * 2;
const noise = (n: number) => { const x = Math.sin(n * 91.7 + 4.1) * 43758.5; return x - Math.floor(x); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

/** Water you cannot see through: one colour per facet, thin parts lit from within. */
const water = (shine: number, wild?: N) => {
  const m = new MeshStandardNodeMaterial({ flatShading: true, roughness: 0.38, metalness: 0, side: DoubleSide });
  const c: N = wild ? mix(attribute('calm', 'vec3'), attribute('color', 'vec3'), wild) : attribute('color', 'vec3');
  m.colorNode = c;
  m.emissiveNode = c.mul(attribute('tone', 'float') as N).mul(shine);
  return m;
};
const WHITE = '#9fc2be';    // foam: the light on stage does the rest
const foam = (color = WHITE) => {
  const m = new MeshStandardNodeMaterial({ color: new Color(color), flatShading: true, roughness: 0.6 });
  m.emissive = new Color(color).multiplyScalar(0.10);
  return m;
};

// A breaker in section, seen from its side: it runs towards +z. Eleven points from the foot of its back
// over the crest and the lip, back through the barrel to the front foot. Metres for a wave 3.4 m high.
const FLAT: P2[] = [[-3.4, -0.02], [-2.8, 0.06], [-2.0, 0.09], [-1.0, 0.09], [0, 0.09], [1.0, 0.09], [1.8, 0.08], [2.4, 0.07], [3.0, 0.06], [3.4, 0.05], [3.8, -0.02]];
const SWELL: P2[] = [[-3.9, -0.02], [-3.3, 0.30], [-2.7, 0.74], [-2.1, 0.98], [-1.95, 0.98], [-1.8, 0.94], [-1.75, 0.86], [-1.65, 0.70], [-1.5, 0.42], [-1.25, 0.14], [-0.8, -0.02]];
const WALL: P2[] = [[-3.9, -0.02], [-3.2, 0.95], [-2.45, 2.25], [-1.65, 3.25], [-1.15, 3.42], [-0.85, 3.20], [-1.08, 2.98], [-1.40, 2.45], [-1.55, 1.50], [-1.40, 0.55], [-0.95, -0.02]];
const PLUNGE: P2[] = [[-3.7, -0.02], [-2.9, 1.10], [-1.9, 2.60], [-0.7, 3.62], [0.75, 3.60], [1.95, 2.75], [1.15, 3.02], [-0.10, 2.98], [-1.05, 2.15], [-1.25, 0.90], [-0.90, -0.02]];
const CRASH: P2[] = [[-3.4, -0.02], [-2.4, 0.95], [-1.1, 2.15], [0.55, 2.95], [2.00, 2.45], [3.10, 0.05], [2.35, 1.55], [1.05, 2.25], [-0.35, 1.95], [-0.95, 0.90], [-0.75, -0.02]];
const FLOOD: P2[] = [[-3.6, -0.02], [-2.4, 0.16], [-1.0, 0.26], [0.4, 0.34], [2.0, 0.42], [3.4, 0.44], [4.1, 0.36], [4.5, 0.26], [4.8, 0.16], [5.05, 0.08], [5.2, -0.02]];
const SHEET: P2[] = FLOOD.map(([z, y]) => [z * 1.12, y * 0.25 - 0.06]);
/** seconds after the start, shape, how the way there is run */
const SHAPES: [number, P2[]][] = [[0, FLAT], [0.28, FLAT], [0.92, SWELL], [1.52, WALL], [1.66, WALL], [1.88, PLUNGE], [1.99, CRASH], [2.26, FLOOD], [3.3, SHEET]];
export const BREAKS = 1.99;

/** The sea draws back, piles up behind the figure, throws its lip over it and breaks in front of it. */
export class Wave implements Shot {
  readonly object = new Group();
  readonly life = 3.3;
  startedAt = -1e3;
  private body: Mesh;
  private cols = 25;
  private rows = FLAT.length * 2 - 1;    // every span of the section is halved, so the crest is round
  private index: number[] = [];
  private grid: Vector3[] = [];
  private spray: InstancedMesh;
  private drops: { born: number; from: Vector3; v: Vector3; size: number; spin: number }[] = [];
  private ship = new Group();
  private wild = uniform(0);

  constructor(color: string, accent: string, private width = 6.4, private height = 1) {
    const { rows, cols } = this;
    const white = new Color(WHITE), light = new Color(color).multiplyScalar(0.40);
    const deep = new Color('#072733'), mid = new Color('#0e5262'), high = new Color('#1c7f84');
    // one colour per span of the section, from the back over the lip into the barrel
    const band = [deep, deep.clone().lerp(mid, 0.6), mid, high, high, light, light, high, mid, deep.clone().lerp(mid, 0.5)];
    const shine = [0.05, 0.05, 0.1, 0.15, 0.15, 0.5, 0.9, 0.7, 0.5, 0.3];
    const color_: number[] = [], calm: number[] = [], tone: number[] = [];
    const c = new Color(), quiet = new Color();
    for (let j = 0; j < rows - 1; j++) for (let i = 0; i < cols - 1; i++) {
      const a = j * cols + i, b = a + 1, d = a + cols, e = d + 1;
      const pair = (i + j) % 2 ? [[a, b, e], [a, e, d]] : [[a, b, d], [b, e, d]];
      pair.forEach((t, q) => {
        this.index.push(...t);
        const r = noise(i * 13.7 + j * 71.3 + q * 5.1), J = j >> 1;
        // foam: a line along the lip, torn stripes that run down from it, a hem at the foot
        const torn = j === 9 || j === 10 ? 1 : j === 8 ? (r > 0.60 ? 0.85 : 0.05) : (J === 3 && r > 0.84) || (J === 2 && r > 0.88) ? 0.7 : J === 6 && r > 0.80 ? 0.5 : j === 19 ? (r > 0.25 ? 0.85 : 0.2) : J === 9 && r > 0.75 ? 0.5 : 0;
        c.copy(band[J]).multiplyScalar(0.62 + 0.85 * noise(r * 77)).lerp(white, torn);
        quiet.copy(deep).lerp(mid, 0.2 + 0.9 * noise(r * 31)).lerp(white, (j === 19 || j === 0) && r > 0.3 ? 0.7 : r > 0.95 ? 0.35 : 0);
        for (let n = 0; n < 3; n++) { color_.push(c.r, c.g, c.b); calm.push(quiet.r, quiet.g, quiet.b); tone.push(shine[J] * (1 - torn)); }
      });
    }
    const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array(this.index.length * 3), 3));
    g.setAttribute('normal', new BufferAttribute(new Float32Array(this.index.length * 3).fill(0.577), 3));
    g.setAttribute('color', new BufferAttribute(new Float32Array(color_), 3));
    g.setAttribute('calm', new BufferAttribute(new Float32Array(calm), 3));
    g.setAttribute('tone', new BufferAttribute(new Float32Array(tone), 1));
    this.body = new Mesh(g, water(0.35, this.wild));
    this.body.frustumCulled = false;
    this.grid = Array.from({ length: rows * cols }, () => new Vector3());
    this.spray = new InstancedMesh(new OctahedronGeometry(1, 0), foam(), 150);
    this.spray.frustumCulled = false;
    this.buildShip(new Color(color), new Color(accent));
    this.object.add(this.body, this.spray, this.ship);
    this.object.visible = false;
  }

  /** The bow of a ship that went down long ago: planks of water, lanterns in the second colour. */
  private buildShip(light: Color, accent: Color) {
    const at = (s: number, h: number, side: number) => {
      // s: 0 = stem, 1 = where the hull vanishes in the water; h: 0 = keel, 1 = rail
      const w = [0, 0.46, 0.76, 0.92, 0.98][Math.round(s * 4)] * (0.16 + 0.84 * h ** 0.75);
      return new Vector3(side * w, -0.62 + 1.12 * h + 0.50 * h * (1 - s) ** 2, 1.15 * h ** 0.8 + 0.25 - s * 2.5);
    };
    const pos: number[] = [], col: number[] = [], tone: number[] = [];
    const tint = [new Color('#0d4150'), new Color('#15606f'), light.clone().multiplyScalar(0.26), accent.clone().multiplyScalar(0.55), new Color('#17707c')];
    const put = (tri: Vector3[], c: Color, k: number) => { for (const p of tri) { pos.push(p.x, p.y, p.z); col.push(c.r, c.g, c.b); tone.push(k); } };
    const levels = [0, 0.28, 0.52, 0.70, 0.80, 1];
    for (const side of [1, -1]) for (let j = 0; j < 5; j++) for (let i = 0; i < 4; i++) {
      const [a, b, d, e] = [at(i / 4, levels[j], side), at((i + 1) / 4, levels[j], side), at(i / 4, levels[j + 1], side), at((i + 1) / 4, levels[j + 1], side)];
      const c = tint[j].clone().multiplyScalar(0.8 + 0.4 * noise(i * 3 + j * 11 + side));
      const k = j === 3 ? 0.8 : 0.35;
      put([a, b, e], c, k);
      put([a, e, d], c, k);
    }
    const beam = (a: Vector3, b: Vector3, r0: number, r1: number, c: Color, k: number) => {
      const ax = b.clone().sub(a).normalize(), s = new Vector3(0, 1, 0).cross(ax).normalize(), t = ax.clone().cross(s);
      const ring = (p: Vector3, r: number) => [0, 1, 2, 3].map((n) => p.clone().addScaledVector(s, Math.cos((n / 4) * TAU) * r).addScaledVector(t, Math.sin((n / 4) * TAU) * r));
      const A = ring(a, r0), B = ring(b, r1);
      for (let n = 0; n < 4; n++) { put([A[n], A[(n + 1) % 4], B[(n + 1) % 4]], c, k); put([A[n], B[(n + 1) % 4], B[n]], c, k); }
    };
    const pale = light.clone().multiplyScalar(0.42).lerp(new Color('#ffffff'), 0.08);
    for (const side of [1, -1]) for (let i = 0; i < 4; i++) beam(at(i / 4, 1, side), at((i + 1) / 4, 1, side), 0.032, 0.032, pale, 0.3);
    for (let j = 0; j < 5; j++) beam(at(0, levels[j], 1), at(0, levels[j + 1], 1), 0.04, 0.045, pale, 0.3);
    const head = at(0, 1, 1);
    beam(head.clone().add(new Vector3(0, -0.15, -0.3)), head.clone().add(new Vector3(0, 0.62, 1.35)), 0.06, 0.015, pale, 0.3);
    const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3));
    g.setAttribute('normal', new BufferAttribute(new Float32Array(pos.length).fill(0.577), 3));
    g.setAttribute('color', new BufferAttribute(new Float32Array(col), 3));
    g.setAttribute('tone', new BufferAttribute(new Float32Array(tone), 1));
    const hull = new Mesh(g, water(0.45));
    // lanterns behind the gun ports, one at the stem
    const lamp = glow(vec3(accent.r, accent.g, accent.b).mul(1.7), float(0.9));
    const lamps = new InstancedMesh(new BoxGeometry(0.05, 0.12, 0.15), lamp, 6);
    const m = new Matrix4(), q = new Quaternion();
    let n = 0;
    for (const side of [1, -1]) for (const s of [0.25, 0.5, 0.75]) {
      const p = at(s, 0.90, side);
      lamps.setMatrixAt(n++, m.compose(p.add(new Vector3(side * 0.03, 0, 0)), q.setFromEuler(new Euler(0, side * 0.25, 0)), new Vector3(1, 1, 1)));
    }
    for (const o of [hull, lamps]) { o.frustumCulled = false; this.ship.add(o); }
  }

  /** Where row j of column i stands t seconds after the start. */
  private point(i: number, j: number, t: number, out: Vector3) {
    const x = (i / (this.cols - 1)) * 2 - 1, a = Math.abs(x);
    const jag = noise(i * 7.3 + j * 3.1) - 0.5, late = t - 0.13 * a * a - 0.05 * noise(i * 3.3);
    let k = 0;
    while (k < SHAPES.length - 2 && late > SHAPES[k + 1][0]) k++;
    const [t0, A] = SHAPES[k], [t1, B] = SHAPES[k + 1];
    let w = Math.min(Math.max((late - t0) / (t1 - t0), 0), 1);
    w = k === 6 ? w * w * 0.5 + w * 0.5 : k === 5 ? w * w * (1.8 - 0.8 * w) : k === 7 ? 1 - (1 - w) ** 2.4 : w * w * (3 - 2 * w);
    const at = (S: P2[], c: 0 | 1) => {
      const n = j >> 1;
      if (!(j % 2)) return S[n][c];
      const p = S[Math.max(n - 1, 0)][c], a_ = S[n][c], b_ = S[n + 1][c], q = S[Math.min(n + 2, S.length - 1)][c];
      return n === 4 || n === 5 ? (a_ + b_) / 2 : (9 * (a_ + b_) - p - q) / 16;
    };
    let z = lerp(at(A, 0), at(B, 0), w), y = lerp(at(A, 1), at(B, 1), w);
    const tall = Math.cos((a * Math.PI) / 2) ** 0.75;
    const lift = Math.min(y / 0.5, 1); // flat water stays flat
    // claws of foam along the lip
    if (j === 10 && i % 2) { z += 0.34 * Math.min(y / 1.6, 1); y -= 0.26 * Math.min(y / 2.4, 1); }
    y *= tall * this.height * (1 + 0.10 * (noise(i * 5.9) - 0.5) * lift);
    z += -0.75 * a * a * lift + jag * 0.22;
    // where she stands the breaker parts
    const mx = Math.abs(x) * this.width * 0.5;
    if (t > 1.8 && mx < 1.25) y *= 1 - 0.88 * ease((t - 1.84) / 0.14) * ease((1.25 - mx) / 0.55);
    const swell = Math.sin(t * 5.2 + i * 1.3 + j * 0.9) * 0.035;
    out.set(x * this.width * 0.5 + jag * 0.20 * (1 - a), y + (j > 0 && j < this.rows - 1 ? swell + jag * 0.10 * lift : 0), z);
    if (t < 0.28) out.y -= 0.16 * (1 - ease(t / 0.28));
    return out;
  }

  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.position.set(at.x, 0, at.z);
    this.object.visible = true;
    const p = new Vector3();
    this.drops = Array.from({ length: this.spray.count }, (_, n) => {
      const a = noise(n * 1.7), b = noise(n * 2.9 + 1), c = noise(n * 4.3 + 2), i = Math.round(lerp(1, this.cols - 2, noise(n * 6.1)));
      if (n < 46) { // torn off the lip while it falls
        const born = lerp(1.45, 1.93, a);
        this.point(i, 10, born, p);
        return { born, from: p.clone(), v: new Vector3((b - 0.5) * 1.2, 0.8 + 1.8 * c, 1.8 + 2.4 * a), size: 0.035 + 0.07 * c * c, spin: 5 + 9 * b };
      }
      this.point(i, 10, BREAKS, p);
      const up = 2.2 + 5.4 * a * (1 - Math.abs(p.x) / this.width); // the blow throws it up again
      return { born: BREAKS + 0.07 * b, from: p.clone().setY(0.1), v: new Vector3((b - 0.5) * 3.2 + p.x * 0.35, up, (c - 0.42) * 4.4), size: 0.04 + 0.13 * c ** 2.4, spin: 4 + 10 * b };
    });
    this.update();
  }

  update() {
    const t = u.now.value - this.startedAt;
    const rows = this.rows, pos = this.body.geometry.getAttribute('position') as BufferAttribute;
    for (let j = 0; j < rows; j++) for (let i = 0; i < this.cols; i++) this.point(i, j, t, this.grid[j * this.cols + i]);
    this.index.forEach((n, k) => { const p = this.grid[n]; pos.setXYZ(k, p.x, p.y, p.z); });
    pos.needsUpdate = true;
    const m = new Matrix4(), p = new Vector3(), q = new Quaternion(), s = new Vector3(), e = new Euler();
    this.drops.forEach((d, n) => {
      const w = t - d.born;
      p.copy(d.from).addScaledVector(d.v, Math.max(w, 0));
      p.y -= 4.9 * w * w;
      const size = w < 0 || p.y < -0.05 ? 1e-4 : d.size * Math.min(w * 18, 1) * (1 - ease((w - 0.85) / 0.4));
      this.spray.setMatrixAt(n, m.compose(p, q.setFromEuler(e.set(d.spin * w, d.spin * 0.7 * w + n, 0)), s.setScalar(Math.max(size, 1e-4))));
    });
    this.spray.instanceMatrix.needsUpdate = true;
    // the ship breaks out of the crest, rides the lip and goes down with it
    const way: [number, number, number, number][] = [[1.10, 0.9, -2.6, 38], [1.52, 2.60, -1.75, 24], [1.68, 2.95, -1.35, 14], [1.88, 3.05, 0.35, -8], [1.99, 1.75, 1.9, -40], [2.10, 0.35, 2.6, -58], [2.3, -1.4, 3.0, -68]];
    let k = 0;
    while (k < way.length - 2 && t > way[k + 1][0]) k++;
    const [a, b] = [way[k], way[k + 1]], w = ease((t - a[0]) / (b[0] - a[0])) * 0.45 + 0.55 * Math.min(Math.max((t - a[0]) / (b[0] - a[0]), 0), 1);
    this.wild.value = ease((t - 0.7) / 0.7) * (1 - 0.65 * ease((t - 2.1) / 0.6));
    this.ship.visible = t > 1.10 && t < 2.3;
    this.ship.position.set(0, lerp(a[1], b[1], w) * this.height, lerp(a[2], b[2], w));
    this.ship.rotation.set((-lerp(a[3], b[3], w) * Math.PI) / 180, 0, 0.05 * Math.sin(t * 7));
    this.ship.scale.setScalar(1.0 * ease((t - 1.10) / 0.35));
  }
}

/** Air bubble the size of a house: it swells out of one point, water stands in it, at the end it bursts. */
export class Bubble implements Shot {
  readonly object = new Group();
  startedAt = -1e3;
  private level = uniform(0);
  private tear = uniform(0);
  private air: InstancedMesh;
  private from = new Vector3();
  private surface: Mesh;
  constructor(color: string, accent = color, private radius = 1.75, readonly life = 2.2, count = 30) {
    const c = uniform(new Color(color)), c2 = uniform(new Color(accent));
    const ico = new IcosahedronGeometry(1, 3), src = ico.getAttribute('position');
    const tris: number[][][] = [], tone: number[] = [], mid: number[] = [];
    for (let i = 0; i < src.count; i += 3) {
      const t = [0, 1, 2].map((n) => [src.getX(i + n), src.getY(i + n), src.getZ(i + n)]);
      const m = [0, 1, 2].map((n) => (t[0][n] + t[1][n] + t[2][n]) / 3);
      tris.push(t);
      tone.push(noise(i * 0.37));
      for (let n = 0; n < 3; n++) mid.push(...m);
    }
    const g = facets(tris, tone);
    g.setAttribute('mid', new BufferAttribute(new Float32Array(mid), 3));
    g.computeVertexNormals();
    const k: N = attribute('tone', 'float'), o: N = attribute('mid', 'vec3');
    const rim: N = pow(float(1).sub(saturate(normalView.dot(positionViewDirection).abs())), 2.0);
    const under: N = step(o.y, this.level);
    const line: N = smoothstep(0.11, 0, o.y.sub(this.level).abs());
    const run: N = smoothstep(0.93, 1, (u.now as N).mul(0.55).add(k).add(o.y.mul(0.35)).fract()); // light runs over the skin
    const hue: N = mix(c, c2, step(0.84, k).mul(0.5));
    const light: N = rim.mul(0.36).add(pow(k, 4).mul(0.035)).add(under.mul(k.mul(0.022).add(0.014))).add(line.mul(0.05)).add(run.mul(0.12));
    const m = glow(mix(hue, vec3(1), rim.mul(0.25)).mul(1.5), light.mul(float(1).sub(this.tear)));
    m.positionNode = o.mul(this.tear.mul(0.55).add(1)).add((positionLocal as N).sub(o).mul(float(1).sub(this.tear.mul(0.8))));
    const shell = new Mesh(g, m);
    shell.renderOrder = 2;
    // the level of the water inside: a disc of facets
    const disc: number[][][] = [], dt: number[] = [], sides = 16;
    const at = (r: number, i: number) => [Math.cos(((i + (r > 0.6 ? 0.5 : 0)) / sides) * TAU) * r, 0.035 * (noise(i * 3 + r * 17) - 0.5), Math.sin(((i + (r > 0.6 ? 0.5 : 0)) / sides) * TAU) * r];
    for (let i = 0; i < sides; i++) {
      const j = (i + 1) % sides;
      for (const t of [[[0, 0.02, 0], at(0.5, i), at(0.5, j)], [at(0.5, i), at(1, i), at(0.5, j)], [at(0.5, j), at(1, i), at(1, j)]]) { disc.push(t); dt.push(noise(disc.length * 1.9)); }
    }
    const top = facets(disc, dt);
    top.computeVertexNormals();
    this.surface = new Mesh(top, glow((c as N).mul(1.5), pow(k, 1.5).mul(0.08).add(0.02).mul(float(1).sub(this.tear))));
    this.surface.renderOrder = 1;
    this.air = new InstancedMesh(new IcosahedronGeometry(1, 1), glow(mix(c, vec3(1), rim.mul(0.6)).mul(1.6), rim.mul(0.85).add(0.10).mul(float(1).sub(this.tear))), count);
    for (const o_ of [shell, this.surface, this.air]) { o_.frustumCulled = false; this.object.add(o_); }
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.from.copy(at);
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, left = this.life - t;
    const k = Math.min(t / 0.75, 1), g = 1 - (1 - k) ** 3;
    const wob = 0.035 * Math.exp(-2.2 * Math.max(t - 0.5, 0)) * Math.sin(17 * t) + 0.008 * Math.sin(5 * t);
    const r = this.radius * Math.max(g, 0.02);
    this.tear.value = ease((0.28 - left) / 0.28);
    this.object.position.lerpVectors(this.from, new Vector3(this.from.x * 0.2, this.radius * 0.80, 0), g);
    this.object.scale.set(r * (1 + wob), r * (1 - wob), r * (1 + wob));
    const level = lerp(-0.84, 0.76, ease((t - 0.2) / Math.max(this.life * 0.55, 0.1))) + 0.02 * Math.sin(t * 4);
    this.level.value = level;
    const w = Math.sqrt(Math.max(1 - level * level, 0)) * 0.985;
    this.surface.position.y = level;
    this.surface.scale.set(w, 1, w);
    this.surface.rotation.y = t * 0.5;
    const m = new Matrix4(), p = new Vector3(), q = new Quaternion(), s = new Vector3();
    for (let i = 0; i < this.air.count; i++) {
      const own = noise(i * 2.3), life = 0.9 + own * 0.7, w_ = ((t + own * 3) % life) / life, a = i * 2.4 + t * (0.5 + own);
      const y = lerp(-0.80, level, w_), rr = Math.sqrt(Math.max(1 - y * y, 0)) * (0.25 + 0.65 * noise(i * 5.1));
      p.set(Math.cos(a) * rr + 0.03 * Math.sin(t * 9 + i), y, Math.sin(a) * rr);
      s.setScalar(Math.max((0.014 + 0.040 * noise(i * 7.7) ** 2) * ease(w_ * 6) * ease((1 - w_) * 9), 1e-4));
      this.air.setMatrixAt(i, m.compose(p, q, s));
    }
    this.air.instanceMatrix.needsUpdate = true;
  }
}

/** A crown of water: one wall of facets that flares, frays into tongues and falls, drops torn off its rim. */
export class Splash implements Shot {
  readonly object = new Group();
  startedAt = -1e3;
  private wall: Mesh;
  private drops: InstancedMesh;
  private index: number[] = [];
  private grid: Vector3[] = [];
  private seed: number;
  constructor(color: string, private radius = 0.6, private height = 0.8, readonly life = 0.9, private count = 11) {
    this.seed = count * 7.3 + radius * 31;
    const around = count * 3, white = new Color(WHITE), light = new Color(color).multiplyScalar(0.42);
    const deep = new Color('#0b4654'), mid = new Color('#17727a');
    const col: number[] = [], tone: number[] = [], c = new Color();
    for (let j = 0; j < 3; j++) for (let i = 0; i < around; i++) {
      const a = j * around + i, b = j * around + ((i + 1) % around), d = a + around, e = b + around;
      for (const t of i % 3 ? [[a, b, e], [a, e, d]] : [[a, b, d], [b, e, d]]) {
        this.index.push(...t);
        const r = noise(this.index.length * 1.31 + this.seed);
        c.copy([deep, mid, light][j]).multiplyScalar(0.70 + 0.7 * r).lerp(white, j === 2 ? 0.25 + 0.5 * r : r > 0.85 ? 0.4 : 0);
        for (let n = 0; n < 3; n++) { col.push(c.r, c.g, c.b); tone.push(0.2 + 0.2 * j); }
      }
    }
    this.grid = Array.from({ length: around * 4 }, () => new Vector3());
    const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array(this.index.length * 3), 3));
    g.setAttribute('normal', new BufferAttribute(new Float32Array(this.index.length * 3).fill(0.577), 3));
    g.setAttribute('color', new BufferAttribute(new Float32Array(col), 3));
    g.setAttribute('tone', new BufferAttribute(new Float32Array(tone), 1));
    this.wall = new Mesh(g, water(0.3));
    this.drops = new InstancedMesh(new OctahedronGeometry(1, 0), foam(), count * 3);
    for (const o of [this.wall, this.drops]) { o.frustumCulled = false; this.object.add(o); }
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.position.set(at.x, Math.max(at.y, 0) < 0.35 ? 0 : at.y, at.z);
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, k = t / this.life, around = this.count * 3;
    // up fast, down slower; the ring runs outwards all the while
    const w = Math.min(Math.max(k / 0.8, 0), 1), rise = Math.sin(Math.PI * w ** 0.6), out = this.radius * (0.42 + 0.62 * (1 - (1 - w) ** 2));
    this.wall.visible = w < 1;
    for (let i = 0; i < around; i++) {
      // three columns a tongue: the gap, then two that make its blunt end
      const n = Math.floor(i / 3), gap = i % 3 === 0, own = noise(i * 3.7 + this.seed), big = noise(n * 5.7 + this.seed);
      const a = ((i + (gap ? 0.3 * own : i % 3 === 1 ? 0.12 : -0.12)) / around) * TAU, cs = Math.cos(a), sn = Math.sin(a);
      const tongue = 0.45 + 0.55 * big, h = this.height * 0.62 * rise * (gap ? 0.45 : tongue + 0.10 * own), lean = gap ? 0.16 : 0.34 + 0.34 * big;
      const rows: P2[] = [[out * 0.92, -0.02], [out * (0.96 + 0.05 * own), h * 0.38], [out * (1.02 + lean * 0.45), h * 0.76], [out * (1.04 + lean * (1 + 0.6 * w)), h * (1 - 0.45 * w * w)]];
      const sink = this.height * 0.24 * (1 - rise); // what lies flat goes under, else it reads as a white star
      rows.forEach(([r, y], j) => this.grid[j * around + i].set(cs * r, y - sink, sn * r));
    }
    const pos = this.wall.geometry.getAttribute('position') as BufferAttribute;
    this.index.forEach((n, q) => { const p = this.grid[n]; pos.setXYZ(q, p.x, p.y, p.z); });
    pos.needsUpdate = true;
    const m = new Matrix4(), p = new Vector3(), q = new Quaternion(), s = new Vector3(), e = new Euler();
    for (let i = 0; i < this.drops.count; i++) {
      const r = noise(i * 1.9 + this.seed), r2 = noise(i * 4.1), a = i * 2.4, v = Math.sqrt(2 * 9.8 * this.height) * (0.55 + 0.75 * r);
      const go = this.radius * (0.7 + (1.2 + 1.7 * r2) * t);
      p.set(Math.cos(a) * go, 0.05 + v * 0.86 * t - 4.9 * t * t, Math.sin(a) * go);
      const size = p.y < 0 && this.object.position.y < 0.05 ? 1e-4 : (0.018 + 0.045 * r2 * r2) * (0.6 + this.radius * 0.7) * (1 - ease((k - 0.7) / 0.3));
      this.drops.setMatrixAt(i, m.compose(p, q.setFromEuler(e.set(t * 9 + i, t * 7, 0)), s.setScalar(Math.max(size, 1e-4))));
    }
    this.drops.instanceMatrix.needsUpdate = true;
  }
}
