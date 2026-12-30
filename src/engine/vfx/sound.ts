/** What bells and molten bronze do: rings of sound, a shield cast in the shape of a bell, a rift that runs to the enemy. */
import { BufferAttribute, Color, FrontSide, Group, IcosahedronGeometry, InstancedMesh, Matrix4, Mesh, MeshStandardNodeMaterial, Quaternion, Vector3 } from 'three/webgpu';
import { attribute, float, mix, normalView, positionViewDirection, pow, saturate, smoothstep, step, uniform, vec3 } from '../tsl';
import { u } from '../uniforms';
import { ease, facets, glow, pop, type Shot } from './arcane';

type N = any;
const TAU = Math.PI * 2;

/** Rings of sound that widen one after the other. Flat on the ground by default; `tilt` 90 stands
 * them up facing `yaw`, `push` lets them travel that far along their axis: a cone of noise. */
export class Toll implements Shot {
  readonly object = new Group();
  readonly life: number;
  startedAt = -1e3;
  private rings: { mesh: Mesh; strength: { value: number } }[] = [];
  private axis = new Vector3(0, 1, 0);
  constructor(color: string, private radius = 2, private each = 0.7, count = 3, private gap = 0.13, yaw = 0, tilt = 0, private push = 0) {
    this.life = each + gap * (count - 1);
    const c = uniform(new Color(color));
    const k: N = attribute('tone', 'float');
    const sides = 28;
    const tris: number[][][] = [], tone: number[] = [];
    for (let i = 0; i < sides; i++) {
      // every other corner stands out a little: the ring quivers instead of being a circle
      const P = (n: number, r: number, y: number) => { const w = n % 2 ? 1.028 : 0.982, a = (n / sides) * TAU; return [Math.cos(a) * r * w, y, Math.sin(a) * r * w]; };
      const A = P(i, 0.94, 0), B = P(i, 0.982, 0.020), C = P(i, 1, 0), D = P(i + 1, 0.94, 0), E = P(i + 1, 0.982, 0.020), F = P(i + 1, 1, 0);
      tris.push([A, B, D], [B, E, D], [B, C, E], [C, F, E]);
      const f = 0.72 + 0.28 * (i % 2);
      tone.push(0.22 * f, 0.30 * f, 1.0 * f, 0.86 * f);
    }
    for (let n = 0; n < count; n++) {
      const strength = uniform(0);
      const mesh = new Mesh(facets(tris, tone), glow(mix(c, vec3(1), k.mul(0.18)).mul(2.0), k.mul(0.72).mul(strength)));
      mesh.frustumCulled = false;
      mesh.renderOrder = 1;
      this.rings.push({ mesh, strength });
      this.object.add(mesh);
    }
    const y = (yaw * Math.PI) / 180, t = (tilt * Math.PI) / 180;
    this.axis.set(Math.sin(y) * Math.sin(t), Math.cos(t), Math.cos(y) * Math.sin(t));
    this.object.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), this.axis);
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.position.copy(at);
    if (at.y < 0.06) this.object.position.y = 0.06;
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt;
    this.rings.forEach(({ mesh, strength }, n) => {
      const k = Math.min(Math.max((t - n * this.gap) / this.each, 0), 1), out = 1 - (1 - k) ** 2.1;
      const r = this.radius * (0.10 + 0.90 * out) * (1 - 0.13 * n);
      mesh.visible = k > 0 && k < 1;
      mesh.scale.set(r, r * (1 + 2.5 * (1 - k)), r);
      mesh.position.y = this.push * out;
      mesh.rotation.y = n * 0.4 + k * 0.25;
      strength.value = ease(k / 0.08) * (1 - k) ** 1.35 * (1 - 0.16 * n);
    });
  }
}

/** A shield in the shape of a bell: leaded panes of coloured light like a church window, cast from the
 * crown down to the ground. */
export class Dome implements Shot {
  readonly object = new Group();
  startedAt = -1e3;
  private grow = uniform(0);
  private gone = uniform(0);
  private beat = uniform(0);
  constructor(color: string, private radius = 1.7, private height = 3.4, readonly life = 2.2, accent = color) {
    const c = uniform(new Color(color)), c2 = uniform(new Color(accent));
    // half a bell in section: radius, height
    const prof = [[1, 0], [0.97, 0.065], [0.83, 0.20], [0.735, 0.38], [0.675, 0.58], [0.625, 0.76], [0.47, 0.90], [0.0, 1]];
    const sides = 14, tris: number[][][] = [], tone: number[] = [], when: number[] = [], bary: number[] = [];
    const rnd = (n: number) => { const x = Math.sin(n * 91.7) * 43758.5; return x - Math.floor(x); };
    for (let j = 0; j < prof.length - 1; j++) for (let i = 0; i < sides; i++) {
      const P = (n: number, m: number) => { const a = ((n + (m % 2) * 0.5) / sides) * TAU; return [Math.cos(a) * prof[m][0], prof[m][1], Math.sin(a) * prof[m][0]]; };
      const A = P(i, j), B = P(i + 1, j), C = P(i, j + 1), D = P(i + 1, j + 1);
      // the rows are staggered, so each pane is a triangle with leaded edges on all sides
      const pair = j % 2 ? [[A, D, C], [A, B, D]] : [[A, B, C], [B, D, C]];
      const last = j === prof.length - 2;
      pair.forEach((tri, q) => {
        if (last && (j % 2 ? q === 0 : q === 1)) return;
        tris.push(tri);
        const v = rnd(i * 7 + j * 131 + q * 17);
        tone.push(0.35 + 0.65 * v);
        when.push(1 - (prof[j][1] + prof[j + 1][1]) / 2 + (v - 0.5) * 0.10);
        bary.push(1, 0, 0, 0, 1, 0, 0, 0, 1);
      });
    }
    const g = facets(tris, tone, when);
    g.setAttribute('bary', new BufferAttribute(new Float32Array(bary), 3));
    g.computeVertexNormals();
    const k: N = attribute('tone', 'float'), at: N = attribute('phase', 'float'), b: N = attribute('bary', 'vec3');
    const rim: N = pow(float(1).sub(saturate(normalView.dot(positionViewDirection).abs())), 1.7);
    const lead: N = smoothstep(0.034, 0.012, b.x.min(b.y).min(b.z));
    const on: N = step(at, this.grow).mul(step(this.gone, at.mul(0.75).add(k.mul(0.25))));
    const fresh: N = smoothstep(0.22, 0, this.grow.sub(at)); // panes flare up when they are cast
    const wave: N = smoothstep(0.10, 0, at.sub(this.beat).abs());
    const pane: N = mix(c, c2, step(0.62, k)); // about a third of the panes carry the second colour
    const light: N = rim.mul(0.20).add(pow(k, 1.5).mul(0.15)).add(lead.mul(0.20)).add(fresh.mul(0.5)).add(wave.mul(k.mul(0.22).add(0.05)));
    const shell = new Mesh(g, glow(mix(mix(pane, c, lead), vec3(1), fresh.mul(0.3)).mul(1.8), light.mul(on)));
    shell.frustumCulled = false;
    shell.renderOrder = 2;
    this.object.add(shell);
    this.object.visible = false;
  }
  fire(at: Vector3) {
    this.startedAt = u.now.value;
    this.object.position.set(at.x, 0.02, at.z);
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, left = this.life - t;
    this.grow.value = 1.3 * ease(t / 0.55);
    this.gone.value = 1.05 * ease((0.5 - left) / 0.5);
    this.beat.value = ((t - 0.4) * 1.1) % 1.5;
    const s = 1 + 0.035 * Math.exp(-5 * Math.max(t - 0.5, 0)) * Math.sin(26 * t) + 0.05 * ease((0.5 - left) / 0.5);
    this.object.scale.set(this.radius * s, this.height * (2 - s), this.radius * s);
  }
}

/** The ground tears open from one point to another: a bed of molten bronze with slabs thrown up along it. */
export class Rift implements Shot {
  readonly object = new Group();
  startedAt = -1e3;
  private front = uniform(0);
  private heat = uniform(1);
  private slabs: InstancedMesh;
  private from = new Vector3();
  private way = new Vector3();
  constructor(color: string, private width = 0.32, readonly life = 2.6, private flight = 0.4, stone = '#4c4a4e') {
    const tris: number[][][] = [], tone: number[] = [], phase: number[] = [];
    let n = 11;
    const rnd = () => { n = (n * 16807) % 2147483647; return n / 2147483647; };
    // unit length along +Z; three strands lie on top of each other, the inner one is the hottest
    const strand = (w: number, bright: number, y: number) => {
      const steps = 16;
      let L = [-0.02, y, 0], R = [0.02, y, 0];
      for (let i = 1; i <= steps; i++) {
        const k = i / steps, mid = (rnd() - 0.5) * 0.34 * (1 - k * 0.5), half = w * (0.35 + 0.95 * Math.sin(Math.PI * Math.min(k * 0.9 + 0.08, 1)) ** 0.7) * (0.65 + rnd() * 0.7);
        const L2 = [mid - half, y, k + (rnd() - 0.5) * 0.03], R2 = [mid + half, y, k + (rnd() - 0.5) * 0.03];
        tris.push([L, L2, R], [R, L2, R2]);
        tone.push(bright * (0.8 + 0.2 * rnd()), bright * (0.7 + 0.3 * rnd()));
        phase.push(k, k);
        [L, R] = [L2, R2];
      }
    };
    strand(0.52, 0.30, 0);
    strand(0.30, 0.62, 0.004);
    strand(0.13, 1.0, 0.008);
    // short cracks to both sides
    for (let i = 0; i < 18; i++) {
      const z = 0.05 + 0.92 * (i / 18), side = i % 2 ? 1 : -1, len = 0.7 + rnd() * 1.1, x0 = side * 0.22;
      const x1 = x0 + side * len * 0.55, z1 = z + (rnd() - 0.2) * 0.07, x2 = x0 + side * len, z2 = z1 + (rnd() - 0.4) * 0.10;
      tris.push([[x0, 0.002, z - 0.014], [x1, 0.002, z1], [x0, 0.002, z + 0.014]], [[x1, 0.002, z1 - 0.008], [x2, 0.002, z2], [x1, 0.002, z1 + 0.008]]);
      tone.push(0.62, 0.42);
      phase.push(z, Math.min(z + 0.04, 1));
    }
    const c = uniform(new Color(color));
    const k: N = attribute('tone', 'float'), at: N = attribute('phase', 'float');
    const lit = step(at, this.front).mul(this.heat);
    const bed = new Mesh(facets(tris, tone, phase), glow(mix(c, vec3(1, 0.80, 0.34), pow(k, 3).mul(this.heat).mul(0.7)).mul(k.mul(1.25).add(0.45)), lit.mul(k.mul(0.7).add(0.2))));
    bed.frustumCulled = false;
    bed.renderOrder = 1;
    bed.position.y = 0.03;
    const m = new MeshStandardNodeMaterial({ color: new Color(stone), roughness: 0.9, flatShading: true, side: FrontSide });
    this.slabs = new InstancedMesh(new IcosahedronGeometry(1, 0), m, 20);
    this.slabs.castShadow = true;
    this.slabs.frustumCulled = false;
    this.object.add(bed, this.slabs);
    this.object.visible = false;
  }
  fire(at: Vector3, to?: Vector3) {
    this.startedAt = u.now.value;
    this.from.set(at.x, 0, at.z);
    this.way.copy(to ?? at).setY(0).sub(this.from);
    this.object.position.copy(this.from);
    this.object.rotation.y = Math.atan2(this.way.x, this.way.z);
    this.object.children[0].scale.set(this.width * 1.5, 1, Math.max(this.way.length(), 0.01));
    this.object.visible = true;
    this.update();
  }
  update() {
    const t = u.now.value - this.startedAt, run = Math.min(t / this.flight, 1) ** 0.85;
    this.front.value = run * 1.02;
    this.heat.value = (1 - ease((t - this.flight - 0.5) / (this.life - this.flight - 0.5))) * (0.93 + 0.07 * Math.sin(t * 23));
    const m = new Matrix4(), p = new Vector3(), q = new Quaternion(), s = new Vector3(), len = this.way.length();
    const X = new Vector3(1, 0, 0), Y = new Vector3(0, 1, 0), spin = new Quaternion();
    for (let i = 0; i < this.slabs.count; i++) {
      const f = (i * 0.618) % 1, g = (i * 0.414 + 0.2) % 1, k = 0.04 + 0.92 * (i / this.slabs.count), side = i % 2 ? 1 : -1;
      const born = this.flight * k ** 1.18, up = pop((t - born) / 0.16), down = ease((t - this.life * 0.55 - f * 0.4) / 0.5);
      const w = this.width * (0.55 + 0.5 * Math.sin(Math.PI * Math.min(k + 0.1, 1)));
      const size = (0.06 + 0.075 * f) * (0.7 + 0.5 * k);
      // slabs lean away from the glow
      p.set(side * (w + size * 0.5 + 0.06 * g), t < born ? -1 : size * (1.0 * up - 2.0 * down), k * len);
      q.setFromAxisAngle(Y, f * 6).premultiply(spin.setFromAxisAngle(new Vector3(0, 0, 1), -side * (0.5 + 0.4 * g))).multiply(spin.setFromAxisAngle(X, g));
      s.set(size * 0.75, size * (1.5 + 0.7 * g), size * 1.1);
      this.slabs.setMatrixAt(i, m.compose(p, q, s));
    }
    this.slabs.instanceMatrix.needsUpdate = true;
  }
}
