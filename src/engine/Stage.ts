/**
 * The stage: renderer, camera, light rig, floor and the model on it.
 * Framework-free on purpose; the game can reuse it without React.
 */
import {
  BackSide, Color, CylinderGeometry, DirectionalLight, Group, HalfFloatType, MathUtils, Mesh, MeshBasicNodeMaterial, MeshStandardNodeMaterial, NeutralToneMapping,
  PCFShadowMap, PMREMGenerator, PerspectiveCamera, PlaneGeometry, Scene, SphereGeometry, Vector3, WebGPURenderer, type RenderTarget,
} from 'three/webgpu';
import { Fn, cameraPosition, color, length, mix, normalWorldGeometry, output, positionLocal, positionWorld, smoothstep, vec4 } from './tsl';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import type { AssetEntry } from '../catalog/types';
import { lightById, type LightPreset } from './lights';
import type { InspectId, LookId } from './looks';
import { Model } from './Model';
import { Post } from './post';
import { u } from './uniforms';

type N = any;
export type Quality = 'hoch' | 'mittel' | 'spar';

export interface StageOptions {
  /** force the WebGL2 backend */
  webgl?: boolean;
  quality?: Quality;
  /** fixed pixel ratio, for captures */
  dpr?: number;
}

export interface StageState {
  clip: string;
  time: number;
  duration: number;
  paused: boolean;
  fps: number;
  backend: 'WebGPU' | 'WebGL2';
}

export interface Shot {
  azimuth: number;
  elevation: number;
  /** 1 = the whole model fills the frame */
  zoom?: number;
  target?: [number, number, number];
  distance?: number;
}

const skyAt = (y: N): N => {
  const up = smoothstep(0, 0.62, y);
  const down = smoothstep(0, -0.3, y);
  return mix(mix(u.skyHorizon, u.skyTop, up), u.skyFloor, down);
};

const polar = (azimuth: number, elevation: number, r: number) => {
  const a = MathUtils.degToRad(azimuth), e = MathUtils.degToRad(elevation);
  return new Vector3(Math.sin(a) * Math.cos(e) * r, Math.sin(e) * r, Math.cos(a) * Math.cos(e) * r);
};

export class Stage {
  readonly scene = new Scene();
  readonly camera = new PerspectiveCamera(28, 1, 0.05, 200);
  readonly controls: OrbitControls;
  model: Model | null = null;
  light!: LightPreset;
  look: LookId = 'original';
  inspect: InspectId = 'none';
  quality: Quality;
  turntable = false;
  effects = true;
  private post: Post;
  private keyLight = new DirectionalLight();
  private rims = [new DirectionalLight(), new DirectionalLight()];
  private floor: Mesh;
  private plinth = new Group();
  private pmrem: PMREMGenerator;
  private envTarget: RenderTarget | null = null;
  private last = 0;
  /** seconds since the model began to appear, -1 when done; runs on while paused or in slow motion */
  private revealAge = -1;
  private frames = 0;
  private frameTime = 0;
  private fps = 60;
  private slow = 0;
  private flight: { from: Vector3; to: Vector3; t0: Vector3; t1: Vector3; k: number } | null = null;
  private inset = { right: 0, bottom: 0, top: 0 };
  private resizer: ResizeObserver;
  private loadToken = 0;
  private disposed = false;
  private shakeOffset = new Vector3();
  onState?: (s: StageState) => void;

  static async create(canvas: HTMLCanvasElement, options: StageOptions = {}) {
    const renderer = new WebGPURenderer({ canvas, antialias: false, alpha: true, forceWebGL: options.webgl, powerPreference: 'high-performance', outputBufferType: HalfFloatType } as N);
    await renderer.init();
    return new Stage(renderer, canvas, options);
  }

  private constructor(readonly renderer: WebGPURenderer, readonly canvas: HTMLCanvasElement, private options: StageOptions) {
    const phone = matchMedia('(pointer: coarse)').matches;
    this.quality = options.quality ?? (phone ? 'mittel' : 'hoch');
    renderer.toneMapping = NeutralToneMapping; // keeps the painted colours true to the concept art
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = PCFShadowMap;
    renderer.setClearColor(0x000000, 0);
    this.pmrem = new PMREMGenerator(renderer);

    this.scene.backgroundNode = skyAt(normalWorldGeometry.y);

    const k = this.keyLight;
    k.castShadow = true;
    k.shadow.mapSize.setScalar(2048);
    k.shadow.bias = -0.0002;
    k.shadow.normalBias = 0.012;
    k.shadow.radius = 3;
    this.scene.add(k, k.target, ...this.rims);

    this.floor = new Mesh(new PlaneGeometry(160, 160).rotateX(-Math.PI / 2), this.floorMaterial());
    this.floor.receiveShadow = true;
    this.floor.position.y = -0.111;
    this.scene.add(this.floor, this.plinth);
    this.buildPlinth();

    this.controls = new OrbitControls(this.camera, canvas);
    Object.assign(this.controls, { enableDamping: true, dampingFactor: 0.07, minPolarAngle: 0.15, maxPolarAngle: Math.PI / 2 - 0.015, rotateSpeed: 0.75, zoomSpeed: 0.8, autoRotateSpeed: 1.4 });
    this.controls.addEventListener('start', () => (this.flight = null));

    this.post = new Post(renderer, this.scene, this.camera);
    this.setLight('atelier');
    this.resizer = new ResizeObserver(() => this.resize());
    this.resizer.observe(canvas.parentElement ?? canvas);
    this.resize();
  }

  get backend(): StageState['backend'] {
    return (this.renderer.backend as N).isWebGPUBackend ? 'WebGPU' : 'WebGL2';
  }

  // ------------------------------------------------------------ set dressing
  private floorMaterial() {
    const m = new MeshStandardNodeMaterial({ roughness: 0.94, metalness: 0 });
    m.colorNode = u.skyFloor.mul(0.92);
    // melts into the sky, so there is no visible horizon line
    m.outputNode = Fn(() => {
      const away = positionWorld.sub(cameraPosition).normalize();
      const r = length(positionWorld.xz);
      return vec4(mix(output.rgb, skyAt(away.y), smoothstep(2.2, 8.5, r)), 1);
    })();
    return m;
  }

  /** A turned display base, like under a painted miniature. */
  private buildPlinth() {
    const side = new MeshStandardNodeMaterial({ roughness: 0.78, metalness: 0 });
    const r = length(positionLocal.xz);
    const groove = smoothstep(0.012, 0.004, r.sub(0.88).abs());
    side.colorNode = mix(color('#262e33'), color('#12171a'), groove);
    const brass = new MeshStandardNodeMaterial({ roughness: 0.3, metalness: 1 });
    brass.colorNode = color('#d9a648');
    const add = (g: CylinderGeometry, y: number, m: MeshStandardNodeMaterial) => {
      const mesh = new Mesh(g, m);
      mesh.position.y = y;
      mesh.receiveShadow = mesh.castShadow = true;
      this.plinth.add(mesh);
    };
    add(new CylinderGeometry(0.985, 1, 0.012, 96), -0.006, side);
    add(new CylinderGeometry(1, 1, 0.045, 96), -0.0345, side);
    add(new CylinderGeometry(1.012, 1.012, 0.014, 96), -0.064, brass);
    add(new CylinderGeometry(1.0, 1.05, 0.04, 96), -0.091, side);
  }

  setLight(id: string) {
    const p = (this.light = lightById(id));
    u.skyTop.value.set(p.sky.top);
    u.skyHorizon.value.set(p.sky.horizon);
    u.skyFloor.value.set(p.sky.floor);
    this.keyLight.color.set(p.key.color);
    this.keyLight.intensity = p.key.intensity;
    this.rims.forEach((l, i) => {
      const r = p.rims[i];
      l.visible = !!r;
      if (!r) return;
      l.color.set(r.color);
      l.intensity = r.intensity;
      l.position.copy(polar(r.azimuth, r.elevation, 10));
    });
    this.renderer.toneMappingExposure = p.exposure;
    u.bloom.value = p.bloom;
    u.vignette.value = p.vignette;
    this.scene.environmentIntensity = p.env.intensity;
    this.buildEnvironment(p);
    this.fitShadow();
  }

  /** Softboxes around the model, baked into a reflection map. */
  private buildEnvironment(p: LightPreset) {
    const room = new Scene();
    const dome = new MeshBasicNodeMaterial({ side: BackSide });
    const y: N = normalWorldGeometry.y.negate();
    dome.colorNode = mix(color(p.env.ground), color(p.env.sky), smoothstep(-0.25, 0.35, y.negate())).mul(1.1);
    room.add(new Mesh(new SphereGeometry(20, 32, 16), dome));
    for (const b of p.panels) {
      const m = new MeshBasicNodeMaterial();
      m.colorNode = color(b.color).mul(b.power);
      const panel = new Mesh(new PlaneGeometry(...b.size), m);
      panel.position.copy(polar(b.azimuth, b.elevation, 7));
      panel.lookAt(0, 0, 0);
      room.add(panel);
    }
    const old = this.envTarget;
    this.envTarget = this.pmrem.fromScene(room as N, 0.03) as N;
    this.scene.environment = this.envTarget!.texture;
    old?.dispose();
    room.traverse((o) => {
      const m = o as Mesh;
      if (m.isMesh) {
        m.geometry.dispose();
        (m.material as MeshBasicNodeMaterial).dispose();
      }
    });
  }

  private fitShadow() {
    const size = this.model ? Math.max(this.model.height, this.model.width) : 2;
    const r = size * 1.05 + 0.3;
    const mid = this.model ? this.model.height * 0.45 : 1;
    this.keyLight.target.position.set(0, mid, 0);
    this.keyLight.position.copy(polar(this.light.key.azimuth, this.light.key.elevation, 12)).add(this.keyLight.target.position);
    const c = this.keyLight.shadow.camera;
    Object.assign(c, { left: -r, right: r, top: r, bottom: -r, near: 12 - r * 1.6, far: 12 + r * 1.8 });
    c.updateProjectionMatrix();
  }

  // ------------------------------------------------------------ model
  async show(asset: AssetEntry, reveal = true) {
    const token = ++this.loadToken;
    const model = await Model.load(asset);
    if (token !== this.loadToken || this.disposed) return model.dispose();
    this.model?.dispose();
    this.model = model;
    model.setGlow();
    this.scene.add(model.root, model.vfx.group);
    model.vfx.group.visible = this.effects;
    model.onClip = () => this.emit();
    const foot = asset.rig === 'humanoid' ? Math.max(model.width * 0.42, model.depth * 0.5, model.height * 0.36) : Math.hypot(model.width, model.depth) * 0.56;
    this.plinth.scale.set(asset.plinth ?? foot, 1, asset.plinth ?? foot);
    this.setLight(asset.light);
    this.applyLook();
    this.frame();
    if (reveal) {
      u.revealColor.value.set(asset.niche).lerp(new Color('#ffe2a0'), 0.55);
      u.reveal.value = -0.3;
    } else {
      u.reveal.value = 10;
    }
    // warm up every shader before the first visible frame
    for (const o of [model.vfx.group]) o.traverse((c) => ((c as N).__v = c.visible, (c.visible = true)));
    await this.renderer.compileAsync(this.scene, this.camera).catch(() => {});
    model.vfx.group.traverse((c) => (c.visible = (c as N).__v));
    model.vfx.group.visible = this.effects;
    if (token !== this.loadToken) return;
    this.revealAge = reveal ? 0 : -1;
    this.emit();
  }

  setLook(look: LookId) {
    this.look = look;
    this.applyLook();
  }
  setInspect(id: InspectId) {
    this.inspect = id;
    this.applyLook();
  }
  setSkeleton(on: boolean) {
    this.model?.showSkeleton(on);
  }
  setEffects(on: boolean) {
    this.effects = on;
    if (this.model) this.model.vfx.group.visible = on;
  }
  setQuality(q: Quality) {
    this.quality = q;
    this.applyLook();
    this.resize();
  }

  /** Pin a quality level, or null to let the frame rate decide. */
  fixQuality(q: Quality | null) {
    this.options = { ...this.options, quality: q ?? undefined };
    this.slow = 0;
    if (q && q !== this.quality) this.setQuality(q);
  }

  private applyLook() {
    const raw = this.inspect === 'farbe' || this.inspect === 'normalen';
    u.toon.value = this.look === 'comic' && !raw ? 1 : 0;
    u.clay.value = this.look === 'ton' || this.inspect === 'gitter' ? 1 : 0;
    u.unlit.value = this.inspect === 'farbe' ? 1 : 0;
    u.normals.value = this.inspect === 'normalen' ? 1 : 0;
    this.model?.showWires(this.inspect === 'gitter');
    this.post.configure({
      look: this.inspect === 'none' ? this.look : 'original',
      ao: this.quality !== 'spar' && !raw,
      bloom: !raw,
      samples: this.quality === 'spar' ? 0 : 4,
      scale: this.model ? Math.max(this.model.height, this.model.width * 0.7) : 1.8,
    });
  }

  // ------------------------------------------------------------ camera
  /** Space covered by UI, in CSS pixels; the model is centred in what remains. */
  setInsets(i: Partial<Stage['inset']>) {
    Object.assign(this.inset, i);
    this.resize();
  }

  private fitDistance(zoom = 1) {
    const m = this.model;
    const h = (m?.frameHeight ?? 2) * 1.12;
    const w = (m?.asset.rig === 'humanoid' ? Math.max(m.width, m.depth) : Math.hypot(m?.width ?? 1, m?.depth ?? 1)) * 1.12;
    const { clientWidth: W, clientHeight: H } = this.canvas;
    const freeW = Math.max(W - this.inset.right, 100) / W, freeH = Math.max(H - this.inset.bottom - this.inset.top, 100) / H;
    const t = Math.tan(MathUtils.degToRad(this.camera.fov / 2));
    return Math.max(h / freeH / (2 * t), w / freeW / (2 * t * this.camera.aspect)) / zoom + (m?.depth ?? 1) * 0.35;
  }

  /** Clips that leave the frame (leaps) widen the lens while they play, unless the user looks at a detail. */
  private widen(dt: number) {
    const m = this.model;
    const top = m?.asset.reach?.[m.clip];
    let zoom = 1;
    const d = this.camera.position.distanceTo(this.controls.target);
    if (top && d > this.fitDistance() * 0.8) {
      const { clientHeight: H } = this.canvas;
      const half = Math.tan(MathUtils.degToRad(this.camera.fov / 2)) * d * (Math.max(H - this.inset.top - this.inset.bottom, 100) / H);
      zoom = Math.min(1, half / ((top - this.controls.target.y) * 1.06));
    }
    const k = 1 - Math.exp(-dt * 7);
    const next = MathUtils.lerp(this.camera.zoom, zoom, k);
    if (Math.abs(next - this.camera.zoom) < 1e-5) return;
    this.camera.zoom = next;
    this.camera.updateProjectionMatrix();
  }
  /** End all camera easing at once, for still pictures. */
  settle() {
    this.widen(10);
  }

  /** Move the camera. Without arguments: the default three-quarter view. */
  frame(shot: Shot = { azimuth: 28, elevation: 9 }, animate = false) {
    const m = this.model;
    const target = shot.target ? new Vector3().fromArray(shot.target) : new Vector3(0, (m?.frameHeight ?? 2) * 0.49, 0);
    const d = shot.distance ?? this.fitDistance(shot.zoom);
    const pos = polar(shot.azimuth, shot.elevation, d).add(target);
    pos.y = Math.max(pos.y, 0.06);
    this.controls.minDistance = (m?.height ?? 1) * 0.35;
    this.controls.maxDistance = this.fitDistance() * 2.2;
    if (animate) {
      this.flight = { from: this.camera.position.clone(), to: pos, t0: this.controls.target.clone(), t1: target, k: 0 };
    } else {
      this.flight = null;
      this.camera.position.copy(pos);
      this.controls.target.copy(target);
      this.controls.update();
    }
  }

  get shot() {
    const o = this.camera.position.clone().sub(this.controls.target);
    return {
      azimuth: Math.round(MathUtils.radToDeg(Math.atan2(o.x, o.z))),
      elevation: Math.round(MathUtils.radToDeg(Math.asin(o.y / o.length()))),
      distance: +o.length().toFixed(2),
      target: this.controls.target.toArray().map((x) => +x.toFixed(2)) as [number, number, number],
    };
  }

  private flyCamera(dt: number) {
    const f = this.flight;
    if (!f) return;
    f.k = Math.min(f.k + dt / 0.85, 1);
    const e = 1 - Math.pow(1 - f.k, 3.2);
    // turn around the model instead of cutting through it
    const target = f.t0.clone().lerp(f.t1, e);
    const a = f.from.clone().sub(f.t0), b = f.to.clone().sub(f.t1);
    const ra = a.length(), rb = b.length();
    let aa = Math.atan2(a.x, a.z), ab = Math.atan2(b.x, b.z);
    if (ab - aa > Math.PI) aa += Math.PI * 2;
    if (aa - ab > Math.PI) ab += Math.PI * 2;
    const el = MathUtils.lerp(Math.asin(a.y / ra), Math.asin(b.y / rb), e);
    this.camera.position.copy(polar(MathUtils.radToDeg(MathUtils.lerp(aa, ab, e)), MathUtils.radToDeg(el), MathUtils.lerp(ra, rb, e))).add(target);
    this.controls.target.copy(target);
    if (f.k >= 1) this.flight = null;
  }

  // ------------------------------------------------------------ playback
  play(name: string) {
    const m = this.model;
    if (!m) return;
    m.paused = false;
    m.vfx.clear();
    m.play(name);
    this.emit();
  }
  setPaused(p: boolean) {
    if (this.model) this.model.paused = p;
    this.emit();
  }
  seek(t: number) {
    if (!this.model) return;
    this.model.paused = true;
    this.model.seek(t);
    this.emit();
  }
  /** Replay the materialise effect. */
  materialise() {
    u.reveal.value = -0.3;
    this.revealAge = 0;
    if (this.model) this.model.paused = false;
  }

  // ------------------------------------------------------------ loop
  start() {
    this.last = performance.now();
    this.renderer.setAnimationLoop(() => {
      const now = performance.now();
      const dt = Math.min((now - this.last) / 1000, 0.05);
      this.measure(now - this.last);
      this.last = now;
      this.tick(dt);
    });
  }
  stop() {
    this.renderer.setAnimationLoop(null);
  }

  tick(dt: number) {
    const m = this.model;
    if (!m?.paused) u.now.value += dt * (m?.speed ?? 1);
    if (this.revealAge >= 0) {
      this.revealAge += dt;
      const k = this.revealAge / 1.15;
      u.reveal.value = k >= 1 ? 10 : -0.3 + 1.6 * (1 - Math.pow(1 - k, 1.6));
      if (k >= 1) this.revealAge = -1;
    }
    m?.update(dt);
    if (this.light.flicker) {
      const t = u.now.value;
      this.keyLight.intensity = this.light.key.intensity * (1 + this.light.flicker * (Math.sin(t * 9.1) * 0.5 + Math.sin(t * 21.3) * 0.3 + Math.sin(t * 3.7) * 0.5));
    }
    this.camera.position.sub(this.shakeOffset);
    this.flyCamera(dt);
    this.widen(dt);
    this.controls.autoRotate = this.turntable && !this.flight;
    this.controls.update(dt);
    const shake = this.effects && m && !m.paused ? m.vfx.shake : 0;
    const s = u.now.value * 60;
    this.shakeOffset.set(Math.sin(s * 1.1), Math.sin(s * 1.7 + 1), Math.sin(s * 1.3 + 2)).multiplyScalar(shake);
    this.camera.position.add(this.shakeOffset);
    this.post.render();
    this.onState?.(this.state);
  }

  get state(): StageState {
    const m = this.model;
    return { clip: m?.clip ?? '', time: m?.time ?? 0, duration: m?.duration ?? 0, paused: m?.paused ?? false, fps: Math.round(this.fps), backend: this.backend };
  }
  private emit() {
    this.onState?.(this.state);
  }

  /** Step quality down when the device cannot keep up. */
  private measure(ms: number) {
    if (document.hidden || ms > 500) return;
    this.frames++;
    this.frameTime += ms;
    if (this.frameTime < 900) return;
    this.fps = (this.frames * 1000) / this.frameTime;
    this.frames = this.frameTime = 0;
    if (this.options.quality || this.options.dpr) return;
    this.slow = this.fps < 34 ? this.slow + 1 : 0;
    if (this.slow >= 3 && this.quality !== 'spar') {
      this.slow = 0;
      this.setQuality(this.quality === 'hoch' ? 'mittel' : 'spar');
    }
  }

  resize() {
    const el = this.canvas.parentElement ?? this.canvas;
    const w = Math.max(el.clientWidth, 1), h = Math.max(el.clientHeight, 1);
    const cap = this.options.dpr ?? { hoch: 2, mittel: 1.5, spar: 1 }[this.quality];
    this.renderer.setPixelRatio(this.options.dpr ?? Math.min(devicePixelRatio, cap));
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    const { right, bottom, top } = this.inset;
    if (right || bottom || top) this.camera.setViewOffset(w, h, right / 2, (bottom - top) / 2, w, h);
    else this.camera.clearViewOffset();
    this.camera.updateProjectionMatrix();
  }

  /** Current picture as a PNG; reads the canvas in the same task it was drawn in. */
  snapshot() {
    this.tick(0);
    return new Promise<Blob | null>((ok) => this.canvas.toBlob(ok, 'image/png'));
  }

  /** Transparent backdrop for thumbnails and comparisons. */
  setCutout(on: boolean) {
    this.scene.backgroundNode = on ? null : skyAt(normalWorldGeometry.y);
    this.floor.visible = this.plinth.visible = !on;
    if (on) u.vignette.value = 0;
  }

  dispose() {
    this.disposed = true;
    this.stop();
    this.resizer.disconnect();
    this.controls.dispose();
    this.model?.dispose();
    this.post.dispose();
    this.envTarget?.dispose();
    this.pmrem.dispose();
    this.renderer.dispose();
  }
}

