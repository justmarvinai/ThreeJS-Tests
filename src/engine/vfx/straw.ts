/** Things that only fall: stalks of straw and blades of grass. Lit by the stage, they never glow. */
import { Color, CylinderGeometry, InstancedMesh, Matrix4, MeshStandardNodeMaterial, Quaternion, Vector3 } from 'three/webgpu';
import { u } from '../uniforms';

/** A handful of straw: thrown out, braked by the air, tumbling down, lying there for a moment. */
export class Straw {
  readonly mesh: InstancedMesh;
  startedAt = -1e3;
  private parts: { p: Vector3; v: Vector3; q: Quaternion; axis: Vector3; spin: number; s: number; late: number; phase: number }[] = [];
  constructor(color = '#c9a75a', private count = 14, private speed = 1.4, private size = 0.13, readonly life = 1.8, private up = 0.5) {
    const g = new CylinderGeometry(0.02, 0.05, 1, 3, 1);
    const m = new MeshStandardNodeMaterial({ color: '#ffffff', roughness: 0.9, flatShading: true });
    this.mesh = new InstancedMesh(g, m, count);
    const base = new Color(color), c = new Color();
    for (let i = 0; i < count; i++) this.mesh.setColorAt(i, c.copy(base).multiplyScalar(0.7 + ((i * 7) % 5) * 0.13));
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
    this.parts = Array.from({ length: this.count }, () => {
      const v = new Vector3().randomDirection();
      v.y = v.y * (1 - this.up) + this.up;
      return {
        p: at.clone().addScaledVector(v, 0.1),
        v: v.multiplyScalar(this.speed * (0.45 + Math.random() * 0.9)),
        q: new Quaternion().random(),
        axis: new Vector3().randomDirection(),
        spin: 3 + Math.random() * 8,
        s: this.size * (0.6 + Math.random() * 0.8),
        late: 0.7 + Math.random() * 0.3,
        phase: Math.random() * 6.3,
      };
    });
  }
  update(dt: number) {
    const t = u.now.value - this.startedAt;
    const m = new Matrix4(), dq = new Quaternion(), s = new Vector3(), flat = new Quaternion(), dir = new Vector3(), up = new Vector3(0, 1, 0);
    this.parts.forEach((o, i) => {
      if (o.p.y > 0.012) {
        // light as it is, the air holds it: it soon falls at an even pace, swaying a little
        o.v.multiplyScalar(Math.exp(-dt * 2.6));
        o.v.y -= 4.4 * dt;
        o.p.addScaledVector(o.v, dt);
        o.p.x += Math.sin(t * 5 + o.phase) * 0.18 * dt;
        o.q.premultiply(dq.setFromAxisAngle(o.axis, o.spin * Math.exp(-t * 0.8) * dt));
        if (o.p.y <= 0.012) {
          o.p.y = 0.012;
          dir.copy(up).applyQuaternion(o.q).setY(0);
          o.q.premultiply(flat.setFromUnitVectors(up.clone().applyQuaternion(o.q), dir.lengthSq() > 1e-4 ? dir.normalize() : dir.set(1, 0, 0)));
        }
      }
      const k = o.s * Math.min(1, t * 16) * Math.max(0, Math.min(1, (o.late - t / this.life) * 6));
      this.mesh.setMatrixAt(i, m.compose(o.p, o.q, s.setScalar(Math.max(k, 1e-4))));
    });
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}
