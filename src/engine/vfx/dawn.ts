/** What the keeper of swords calls up: a sun of light shafts, a host of ghost swords that rises from
 * the ground, a palisade of light between planted swords, the streak behind a thrown blade. */
import { Color, Group, InstancedMesh, Matrix4, Mesh, OctahedronGeometry, Quaternion, Vector3 } from 'three/webgpu';
import { attribute, mix, positionLocal, smoothstep, step, uniform, vec3 } from '../tsl';
import { u } from '../uniforms';
import { ease, facets, glow, pop, type Shot } from './arcane';

type N = any;
const TAU = Math.PI * 2;
const rnd = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5; return x - Math.floor(x); };

/** A rising sun: shafts of light that open like a fan around a point and turn slowly. They stand upright
 * and look to +Z; `tilt` 90 lays them on the ground. */
export class Rays implements Shot {
  readonly object = new Group();
  startedAt = -1e3;
  private strength = uniform(0);
  private far = uniform(0);
  constructor(color: string, private radius = 2.4, readonly life = 1.6, count = 14, yaw = 0, tilt = 0) {
    const c = uniform(new Color(color));
    const k: N = attribute('tone', 'float'), at: N = attribute('phase', 'float');
    for (const layer of [0, 1]) {
      const tris: number[][][] = [], tone: number[] = [], phase: number[] = [];
      for (let i = 0; i < count; i++) {
        const a = ((i + layer * 0.5 + 0.3 * rnd(i + layer * 50)) / count) * TAU, half = (0.10 + 0.09 * rnd(i + 7 + layer * 31)) * (layer ? 0.7 : 1), len = (0.62 + 0.38 * rnd(i + 21 + layer * 13)) * (layer ? 0.72 : 1);
        // each shaft is a long splinter: widest in its outer third, then it runs out into a point
        const P = (r: number, w: number): number[] => [Math.sin(a) * r + Math.cos(a) * w, Math.cos(a) * r - Math.sin(a) * w, 0];
        const steps = [0.10, 0.36, 0.66, 1], wide = [0.12, 0.42, 0.62, 0];
        for (let j = 0; j < 3; j++) {
          const r0 = steps[j] * len, r1 = steps[j + 1] * len;
          const w0 = half * wide[j], w1 = half * wide[j + 1];
          const f = [1, 0.58, 0.24][j] * (0.75 + 0.25 * rnd(i * 3 + j));
          tris.push([P(r0, -w0), P(r1, -w1), P(r0, 0)], [P(r0, 0), P(r1, -w1), P(r1, 0)], [P(r0, 0), P(r1, 0), P(r0, w0)], [P(r0, w0), P(r1, 0), P(r1, w1)]);
          tone.push(f, f * 0.9, f * 0.7, f * 0.62);
          phase.push(r0, r0, r0, r0);
        }
      }
      const m = new Mesh(facets(tris, tone, phase), glow(mix(c, vec3(1), k.mul(0.35)).mul(1.7), k.mul(0.42).mul(step(at, this.far)).mul(this.strength)));
      m.frustumCulled = false;
      m.renderOrder = 1;
      this.object.add(m);
    }
    this.object.rotation.set((-tilt * Math.PI) / 180, (yaw * Math.PI) / 180, 0, 'YXZ');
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
    this.strength.value = ease(k / 0.10) * (1 - ease((k - 0.35) / 0.65)) * (0.9 + 0.1 * Math.sin(t * 19));
    this.far.value = 1.05 * ease(k / 0.16);
    this.object.scale.setScalar(this.radius * (0.55 + 0.45 * pop(k / 0.25)) * (1 + 0.12 * k));
    this.object.children[0].rotation.z = -t * 0.16;
    this.object.children[1].rotation.z = t * 0.28;
  }
}

/** Geometry of one ghost sword, point down in the ground at y = 0, one unit tall. */
function ghost() {
  const tris: number[][][] = [], tone: number[] = [];
  const rod = (rings: [number, number, number][], bright: number) => {
    // rings: [y, half width, half depth], diamond section
    for (let j = 0; j < rings.length - 1; j++) for (let i = 0; i < 4; i++) {
      const P = ([y, w, d]: [number, number, number], n: number) => [[w, y, 0], [0, y, d], [-w, y, 0], [0, y, -d]][n % 4];
      const A = P(rings[j], i), B = P(rings[j], i + 1), C = P(rings[j + 1], i), D = P(rings[j + 1], i + 1);
      const f = bright * (i % 2 ? 0.62 : 1);
      tris.push([A, C, B], [B, C, D]);
      tone.push(f, f * 0.86);
    }
  };
  rod([[-0.12, 0.01, 0.004], [0.10, 0.034, 0.012], [0.62, 0.046, 0.016]], 0.85);
  rod([[0.63, 0.02, 0.018], [0.84, 0.016, 0.016]], 0.55);
  rod([[0.84, 0.026, 0.022], [0.875, 0.034, 0.028], [0.91, 0.004, 0.004]], 1);
  // guard: two wings
  for (const s of [1, -1]) {
    tris.push([[0, 0.60, 0.03], [s * 0.15, 0.655, 0], [0, 0.655, 0.03]], [[0, 0.60, -0.03], [0, 0.655, -0.03], [s * 0.15, 0.655, 0]]);
    tone.push(1, 0.7);
  }
  return facets(tris, tone);
}

/** The hundred: ghosts of swords shoot out of the ground in rings around the point, stand for a moment
 * and dissolve from the hilt down. */
export class Host implements Shot {
  readonly object: InstancedMesh;
  startedAt = -1e3;
  private parts: { p: Vector3; q: Quaternion; s: number; t: number }[] = [];
  private strength = uniform(1);
  private left = uniform(1);
  constructor(color: string, count = 70, private radius = 2.6, private size = 1.0, readonly life = 1.6, private hole = 0.35) {
    const c = uniform(new Color(color));
    const k: N = attribute('tone', 'float'), y: N = positionLocal.y;
    const light: N = k.mul(0.40).add(smoothstep(0.5, 0, y).mul(0.22));
    this.object = new InstancedMesh(ghost(), glow(mix(c, vec3(1), k.sub(0.75).mul(1.4).clamp(0, 0.5)).mul(1.5), light.mul(step(y, this.left)).mul(this.strength)), count);
    this.object.frustumCulled = false;
    this.object.renderOrder = 1;
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.visible = true;
    const Y = new Vector3(0, 1, 0), d = new Vector3(), n = this.object.count;
    this.parts = Array.from({ length: n }, (_, i) => {
      // sunflower: even, but without rows
      const f = this.hole + (1 - this.hole) * Math.sqrt((i + 0.5) / n), a = i * 2.39996 + rnd(i) * 0.5, r = this.radius * f;
      d.set(Math.cos(a) * 0.20 * f + (rnd(i + 5) - 0.5) * 0.24, 1, Math.sin(a) * 0.20 * f + (rnd(i + 9) - 0.5) * 0.24).normalize();
      return { p: new Vector3(at.x + Math.cos(a) * r, 0, at.z + Math.sin(a) * r), q: new Quaternion().setFromUnitVectors(Y, d).multiply(new Quaternion().setFromAxisAngle(Y, (rnd(i + 3) - 0.5) * 1.6)), s: this.size * (0.65 + 0.6 * rnd(i + 80)), t: 0.30 * (f - this.hole) + 0.05 * rnd(i + 44) };
    });
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, m = new Matrix4(), s = new Vector3(), p = new Vector3();
    const end = ease((t - this.life * 0.52) / (this.life * 0.46));
    this.left.value = 1 - end * 1.05;
    this.strength.value = (1 - end * 0.5) * (1 + 1.2 * Math.exp(-t * 7));
    this.parts.forEach((o, i) => {
      const up = pop((t - o.t) / 0.17);
      s.setScalar(t < o.t ? 1e-4 : o.s);
      p.copy(o.p);
      p.y = o.s * (up - 1) * 0.95 + end * 0.25;
      this.object.setMatrixAt(i, m.compose(p, o.q, s));
    });
    this.object.instanceMatrix.needsUpdate = true;
  }
}

/** Curtains of light between swords that stand in a circle: leaded panes that grow out of the ground,
 * highest at the hilts. */
export class Ward implements Shot {
  readonly object = new Group();
  startedAt = -1e3;
  private grow = uniform(0);
  private gone = uniform(0);
  private beat = uniform(0);
  constructor(color: string, private radius = 1.45, private height = 1.5, readonly life = 1.8, posts = 14, accent = color) {
    const c = uniform(new Color(color)), c2 = uniform(new Color(accent));
    const tris: number[][][] = [], tone: number[] = [], phase: number[] = [];
    for (let i = 0; i < posts; i++) {
      const a = ((i + 0.5) / posts) * TAU, b = ((i + 1.5) / posts) * TAU;
      // a pane hangs between two posts like cloth: its upper edge dips in the middle
      const P = (f: number, y: number): number[] => { const x = Math.sin(a) + (Math.sin(b) - Math.sin(a)) * f, z = Math.cos(a) + (Math.cos(b) - Math.cos(a)) * f, o = 1 + 0.03 * Math.sin(Math.PI * f); return [x * o, y, z * o]; };
      const rows = [0, 0.24, 0.5, 0.76, 1], cols = [0, 0.5, 1], top = (f: number) => 1 - 0.30 * Math.sin(Math.PI * f);
      for (let j = 0; j < 4; j++) for (let q = 0; q < 2; q++) {
        const [f0, f1] = [cols[q], cols[q + 1]], A = P(f0, rows[j] * top(f0)), B = P(f1, rows[j] * top(f1)), C = P(f0, rows[j + 1] * top(f0)), D = P(f1, rows[j + 1] * top(f1));
        const low = [1, 0.66, 0.42, 0.26][j], v = 0.6 + 0.4 * rnd(i * 9 + j * 5 + q);
        if ((i + j + q) % 2) tris.push([A, B, D], [A, D, C]); else tris.push([A, B, C], [B, D, C]);
        tone.push(low * v, low * v * 0.72);
        phase.push(rows[j] + 0.1 * v, rows[j] + 0.16 * v);
      }
      // bright line on the ground and along the upper edge
      for (const [y0, y1, f] of [[0, 0.028, 1.5], [0.965, 1, 0.9]] as const) for (let q = 0; q < 2; q++) {
        const [f0, f1] = [cols[q], cols[q + 1]];
        tris.push([P(f0, y0 * top(f0)), P(f1, y0 * top(f1)), P(f0, y1 * top(f0))], [P(f1, y0 * top(f1)), P(f1, y1 * top(f1)), P(f0, y1 * top(f0))]);
        tone.push(f, f);
        phase.push(y0, y0);
      }
    }
    const k: N = attribute('tone', 'float'), at: N = attribute('phase', 'float');
    const on: N = step(at, this.grow).mul(step(this.gone, at.oneMinus().add(0.02)));
    const wave: N = smoothstep(0.14, 0, at.sub(this.beat).abs());
    const wall = new Mesh(facets(tris, tone, phase), glow(mix(mix(c2, c, k.clamp(0, 1)), vec3(1), smoothstep(0.8, 1.5, k).mul(0.6)).mul(1.8), k.mul(0.30).add(wave.mul(0.16)).mul(on)));
    wall.frustumCulled = false;
    wall.renderOrder = 2;
    this.object.add(wall);
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.position.set(at.x, 0.03, at.z);
    this.object.scale.set(this.radius, this.height, this.radius);
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, left = this.life - t;
    this.grow.value = 1.2 * ease(t / 0.4);
    this.gone.value = 1.1 * ease((0.45 - left) / 0.45);
    this.beat.value = ((t - 0.3) * 0.9) % 1.4;
  }
}

/** Light that a thrown blade leaves behind: a long splinter from one point to another, its end follows. */
export class Streak implements Shot {
  readonly object: Mesh;
  startedAt = -1e3;
  private a = new Vector3();
  private way = new Vector3();
  private strength = uniform(1);
  constructor(color: string, private width = 0.06, readonly life = 0.34, private flight = 0.13) {
    const c = uniform(new Color(color)), z: N = positionLocal.z;
    this.object = new Mesh(new OctahedronGeometry(1, 0), glow(mix(c, vec3(1), smoothstep(0, 1, z).mul(0.7)).mul(2.4), smoothstep(-1, 0.7, z).mul(0.7).mul(this.strength)));
    this.object.frustumCulled = false;
    this.object.visible = false;
  }
  fire(at: Vector3, to?: Vector3) {
    this.startedAt = u.now.value;
    this.a.copy(at);
    this.way.copy(to ?? at).sub(at);
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, head = Math.min(t / this.flight, 1), tail = ease((t - this.flight * 0.5) / (this.life - this.flight * 0.5));
    const mid = (head + tail) / 2, len = this.way.length() * Math.max(head - tail, 0) * 0.5;
    this.object.position.copy(this.a).addScaledVector(this.way, mid);
    this.object.lookAt(this.object.position.x + this.way.x, this.object.position.y + this.way.y, this.object.position.z + this.way.z);
    const w = this.width * (1 - tail * 0.7);
    this.object.scale.set(w, w, Math.max(len, 1e-3));
    this.strength.value = 1 - tail;
  }
}
