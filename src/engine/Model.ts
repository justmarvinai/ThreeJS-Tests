/** One loaded asset: geometry with upgraded materials, clips, effects. */
import {
  AnimationAction, AnimationMixer, Group, LineBasicNodeMaterial, LoopOnce, LoopRepeat, Mesh, MeshBasicNodeMaterial, SkeletonHelper, SkinnedMesh, Vector3,
  type AnimationClip, type Material,
} from 'three/webgpu';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import type { AssetEntry } from '../catalog/types';
import { upgradeMaterial } from './materials';
import { u } from './uniforms';
import { Vfx } from './vfx';

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const FADE = 0.22;

export interface ClipInfo {
  name: string;
  duration: number;
  loop: boolean;
}

export class Model {
  readonly root = new Group();
  readonly mixer: AnimationMixer;
  readonly clips: ClipInfo[];
  readonly vfx: Vfx;
  readonly height: number;
  readonly width: number;
  readonly depth: number;
  /** what the default camera has to fit, including what clips do */
  readonly frameHeight: number;
  /** width of a humanoid the camera leaves room for: spread wings of the bind pose do not count */
  readonly frameWidth: number;
  private actions = new Map<string, AnimationAction>();
  private current: AnimationAction | null = null;
  private skeleton?: SkeletonHelper;
  private wires: Mesh[] = [];
  /** replay one-shot clips instead of moving on to the next one */
  repeat = false;
  paused = false;
  speed = 1;
  onClip?: (name: string) => void;

  static async load(asset: AssetEntry): Promise<Model> {
    const gltf = await loader.loadAsync(asset.model);
    return new Model(asset, gltf.scene as unknown as Group, gltf.animations);
  }

  private constructor(readonly asset: AssetEntry, scene: Group, animations: AnimationClip[]) {
    [this.width, this.height, this.depth] = asset.stats.size;
    this.frameHeight = asset.frameHeight ?? this.height;
    this.frameWidth = asset.frameWidth ?? Math.max(this.width, this.depth);
    this.root.add(scene);
    const cache = new Map<Material, Material>();
    scene.traverse((o) => {
      const mesh = o as Mesh;
      if (!mesh.isMesh) return;
      const src = mesh.material as Material;
      if (!cache.has(src)) cache.set(src, upgradeMaterial(src));
      mesh.material = cache.get(src)!;
      mesh.castShadow = src.name !== 'glow';
      mesh.receiveShadow = true;
      mesh.frustumCulled = false; // clips leave the rest-pose bounds
    });
    this.root.updateMatrixWorld(true);

    this.mixer = new AnimationMixer(scene);
    const loops = new Map(asset.stats.clips.map((c) => [c.name, c.loop]));
    this.clips = asset.stats.clips.filter((c) => animations.some((a) => a.name === c.name));
    for (const a of animations) {
      const action = this.mixer.clipAction(a);
      const loop = loops.get(a.name) ?? true;
      action.setLoop(loop ? LoopRepeat : LoopOnce, Infinity);
      action.clampWhenFinished = true;
      this.actions.set(a.name, action);
    }
    this.mixer.addEventListener('finished', (e) => {
      if (e.action !== this.current) return;
      const name = e.action.getClip().name;
      if (this.repeat) return this.play(name, 0.12);
      const next = asset.after?.[name] ?? asset.defaultClip;
      if (next !== 'hold') this.play(next);
    });
    this.vfx = new Vfx(asset, this.root);
    this.play(asset.defaultClip, 0);
    this.mixer.update(0);
  }

  get clip() {
    return this.current?.getClip().name ?? '';
  }
  get time() {
    return this.current?.time ?? 0;
  }
  get duration() {
    return this.current?.getClip().duration ?? 0;
  }

  play(name: string, fade = FADE) {
    const next = this.actions.get(name);
    if (!next) return;
    const prev = this.current;
    next.reset();
    next.enabled = true;
    next.setEffectiveWeight(1);
    next.play();
    if (prev && prev !== next) {
      if (fade > 0) prev.crossFadeTo(next, fade, false);
      else prev.stop();
    }
    this.current = next;
    this.onClip?.(name);
  }

  /** Jump to a moment and hold there. */
  seek(t: number) {
    if (!this.current) return;
    for (const a of this.actions.values()) if (a !== this.current) a.stop();
    this.current.enabled = true;
    this.current.paused = false;
    this.current.setEffectiveWeight(1);
    this.current.time = Math.min(Math.max(t, 0), this.duration - 1e-4);
    this.mixer.update(0);
    this.root.updateMatrixWorld(true);
    this.vfx.clear();
  }

  update(dt: number) {
    if (this.paused) return;
    const step = dt * this.speed;
    const name = this.clip;
    const before = this.current?.time ?? 0;
    this.mixer.update(step);
    this.root.updateMatrixWorld(true);
    if (this.clip === name) this.vfx.play(name, before === 0 ? -1e-6 : before, this.current!.time);
    this.vfx.update(step);
  }

  setGlow() {
    u.glow.value = this.asset.glow?.strength ?? 1;
    u.pulse.value = this.asset.glow?.pulse ?? 0.25;
    u.extent.value.setScalar(Math.max(this.width, this.height, this.depth) / 2);
    u.revealHeight.value = this.height * 1.05;
  }

  showSkeleton(on: boolean) {
    if (on && !this.skeleton) {
      this.skeleton = new SkeletonHelper(this.root);
      const m = new LineBasicNodeMaterial({ vertexColors: true, depthTest: false, depthWrite: false, transparent: true });
      this.skeleton.material = m;
      this.skeleton.renderOrder = 10;
    }
    if (!this.skeleton) return;
    if (on) this.root.parent?.add(this.skeleton);
    else this.skeleton.removeFromParent();
  }

  showWires(on: boolean) {
    if (on && !this.wires.length) {
      const m = new MeshBasicNodeMaterial({ color: 0x0b1a1f, wireframe: true, transparent: true, opacity: 0.75, depthWrite: false });
      m.polygonOffset = true;
      m.polygonOffsetFactor = -1;
      m.polygonOffsetUnits = -1;
      this.root.traverse((o) => {
        const src = o as SkinnedMesh;
        if (!src.isSkinnedMesh) return;
        const w = new SkinnedMesh(src.geometry, m);
        w.bind(src.skeleton, src.bindMatrix);
        w.frustumCulled = false;
        src.updateWorldMatrix(true, false);
        w.userData.owner = src;
        this.wires.push(w);
      });
      for (const w of this.wires) (w.userData.owner as SkinnedMesh).parent!.add(w);
    }
    for (const w of this.wires) w.visible = on;
  }

  node(name: string, out: Vector3) {
    return this.root.getObjectByName(name)?.getWorldPosition(out) ?? out.set(0, this.height / 2, 0);
  }

  dispose() {
    this.mixer.stopAllAction();
    this.skeleton?.dispose();
    this.skeleton?.removeFromParent();
    this.vfx.dispose();
    this.root.traverse((o) => {
      const m = o as SkinnedMesh;
      if (!m.isMesh) return;
      m.geometry.dispose();
      (m.material as Material).dispose();
      m.skeleton?.dispose();
    });
    this.root.removeFromParent();
  }
}
