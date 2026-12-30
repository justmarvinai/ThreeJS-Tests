/** Drives all effects of the model on stage from the data in its asset.json. */
import { Color, Group, Object3D, PointLight, Vector3 } from 'three/webgpu';
import type { Anchor, AmbientFx, AssetEntry, EventFx } from '../../catalog/types';
import { u } from '../uniforms';
import { Cracks, Dart, Orb, Pillar, Sigil, Spikes, type Shot } from './arcane';
import { Host, Rays, Streak, Ward } from './dawn';
import { Stag, Thorns } from './hunt';
import { Crescent, Debris, Dust, Feathers, Trail, beam, shockwave } from './meshes';
import { Bubble, Splash, Wave } from './sea';
import { Dome, Rift, Toll } from './sound';
import { burst, embers, implode, motes, sparkle } from './particles';
import { Straw } from './straw';
import { Hum, Puff, Smoke, Swarm } from './swarm';

const v = new Vector3();
const w = new Vector3();

export class Vfx {
  readonly group = new Group();
  shake = 0;
  private ambient: ((dt: number) => void)[] = [];
  private shots = new Map<EventFx, Shot[]>();
  private trails = new Map<string, { trail: Trail; from: string; to: string }>();
  private live: Shot[] = [];
  /** one light for all flashes: adding lights later would recompile every material */
  private flash?: { light: PointLight; startedAt: number; life: number; power: number };

  constructor(private asset: AssetEntry, private root: Object3D) {
    for (const fx of asset.vfx ?? []) this.addAmbient(fx);
    // build one-shots up front: their shaders compile during loading, not mid-swing
    for (const list of Object.values(asset.events ?? {})) for (const e of list) this.prepare(e);
  }

  private locate(at: Anchor, out: Vector3) {
    if (typeof at !== 'string') return out.fromArray(at);
    const node = this.root.getObjectByName(at);
    return node ? node.getWorldPosition(out) : out.set(0, 0, 0);
  }

  private scaleOf(name?: string) {
    if (!name) return 1;
    return this.root.getObjectByName(name)?.scale.y ?? 1;
  }

  private addAmbient(fx: AmbientFx) {
    switch (fx.type) {
      case 'motes': {
        const e = motes(fx);
        this.group.add(e.object);
        break;
      }
      case 'embers':
      case 'sparkle': {
        const e = fx.type === 'embers' ? embers(fx) : sparkle(fx);
        this.group.add(e.object);
        this.ambient.push(() => {
          this.locate(fx.at, e.origin);
          e.strength.value = fade(this.scaleOf(fx.scaleBy));
        });
        break;
      }
      case 'beam': {
        const b = beam(fx);
        this.group.add(b.object);
        this.ambient.push(() => {
          this.locate(fx.at, b.object.position);
          b.strength.value = fade(this.scaleOf(fx.scaleBy)) * this.scaleOf(fx.scaleBy);
          b.object.visible = b.strength.value > 0.01;
        });
        break;
      }
      case 'swarm':
      case 'smoke': {
        const e = fx.type === 'swarm' ? new Hum(fx) : new Smoke(fx);
        this.group.add(e.object);
        this.ambient.push((dt) => {
          this.locate(fx.at, e.origin);
          e.strength = fade(this.scaleOf(fx.scaleBy));
          e.update(dt);
        });
        break;
      }
      case 'light': {
        const l = new PointLight(new Color(fx.color), fx.intensity, fx.distance ?? 4, 1.8);
        this.group.add(l);
        const off = new Vector3().fromArray(fx.offset ?? [0, 0, 0]);
        this.ambient.push(() => {
          this.locate(fx.at, l.position).add(off);
          const t = u.now.value;
          const f = 1 + (fx.flicker ?? 0) * (Math.sin(t * 11.3) * 0.5 + Math.sin(t * 23.7 + 1) * 0.3 + Math.sin(t * 4.1) * 0.4);
          const s = this.scaleOf(fx.scaleBy);
          l.intensity = fx.intensity * f * (fx.scaleBy ? fade(s) * s * s : 1) * u.glow.value * (1 - u.clay.value);
        });
        break;
      }
    }
  }

  private make(e: EventFx): Shot | null {
    switch (e.fx) {
      case 'burst':
        return burst(e);
      case 'dust':
        return new Dust(e.color, e.count, e.size, e.radius);
      case 'shockwave':
        return shockwave(e.color, e.radius, e.life);
      case 'debris':
        return new Debris(e.color, e.count, e.speed, e.size);
      case 'feathers':
        return new Feathers(e.color, e.count, e.speed, e.size, e.life, e.up);
      case 'straw':
        return new Straw(e.color, e.count, e.speed, e.size, e.life, e.up);
      case 'crescent':
        return new Crescent(e.color, e.size, e.speed, e.life, e.yaw, e.tilt);
      case 'implode':
        return implode(e);
      case 'orb':
        return new Orb(e.color, e.radius, e.life);
      case 'pillar':
        return new Pillar(e.color, e.radius, e.height, e.life);
      case 'spikes':
        return new Spikes(e.color, e.count, e.radius, e.size, e.life);
      case 'cracks':
        return new Cracks(e.color, e.radius, e.life, e.count);
      case 'sigil':
        return new Sigil(e.color, e.radius, e.life, e.marks);
      case 'dart':
        return new Dart(e.color, e.size, e.life, e.flight);
      case 'thorns':
        return new Thorns(e.color, e.radius, e.height, e.life, e.count, e.close);
      case 'stag':
        return new Stag(e.color, e.size, e.flight, e.from, e.beat);
      case 'wave':
        return new Wave(e.color, e.accent ?? '#ff7a55', e.width, e.height);
      case 'bubble':
        return new Bubble(e.color, e.accent, e.radius, e.life, e.count);
      case 'splash':
        return new Splash(e.color, e.radius, e.height, e.life, e.count);
      case 'toll':
        return new Toll(e.color, e.radius, e.life, e.count, e.gap, e.yaw, e.tilt, e.push);
      case 'dome':
        return new Dome(e.color, e.radius, e.height, e.life, e.accent);
      case 'rift':
        return new Rift(e.color, e.width, e.life, e.flight, e.stone);
      case 'swarm':
        return new Swarm(e, e.home ? (out) => this.locate(e.home!, out) : undefined);
      case 'puff':
        return new Puff(e.color, e.count, e.size, e.spread, e.life);
      case 'rays':
        return new Rays(e.color, e.radius, e.life, e.count, e.yaw, e.tilt);
      case 'host':
        return new Host(e.color, e.count, e.radius, e.size, e.life, e.hole);
      case 'ward':
        return new Ward(e.color, e.radius, e.height, e.life, e.count, e.accent);
      case 'streak':
        return new Streak(e.color, e.width, e.life, e.flight);
      default:
        return null;
    }
  }

  private prepare(e: EventFx) {
    if (e.fx === 'trail') {
      const key = `${e.from}|${e.to}|${e.color}`;
      if (!this.trails.has(key)) {
        const trail = new Trail(e.color);
        this.group.add(trail.mesh);
        this.trails.set(key, { trail, from: e.from, to: e.to });
      }
      return;
    }
    if (e.fx === 'flash') {
      if (this.flash) return;
      const light = new PointLight(new Color(e.color), 0, 6, 1.6);
      this.group.add(light);
      this.flash = { light, startedAt: -1e3, life: 1, power: 0 };
      return;
    }
    const s = this.make(e);
    if (!s) return;
    this.group.add(s.object);
    this.shots.set(e, [s]);
  }

  private fire(e: EventFx) {
    if (e.fx === 'shake') {
      this.shake = Math.max(this.shake, e.amount ?? 0.03);
      return;
    }
    if (e.fx === 'trail') return;
    if (e.fx === 'flash') {
      const f = this.flash!;
      this.locate(e.at, f.light.position);
      f.light.color.set(e.color);
      f.light.distance = e.distance ?? 6;
      Object.assign(f, { startedAt: u.now.value, life: e.life ?? 0.5, power: e.intensity });
      return;
    }
    const pool = this.shots.get(e)!;
    let s = pool.find((p) => u.now.value - p.startedAt > p.life);
    if (!s) {
      if (pool.length > 3) return;
      s = this.make(e)!;
      this.group.add(s.object);
      pool.push(s);
    }
    s.fire(this.locate(e.at, v), 'to' in e ? this.locate(e.to, w) : undefined);
    this.live.push(s);
  }

  /** Called with the clip time before and after the frame; fires what lies between. */
  play(clip: string, from: number, to: number) {
    const list = this.asset.events?.[clip];
    for (const { trail } of this.trails.values()) trail.active = false;
    if (!list) return;
    for (const e of list) {
      const crossed = to >= from ? e.t > from && e.t <= to : e.t > from || e.t <= to;
      if (crossed) this.fire(e);
      if (e.fx === 'trail' && to >= e.t && to <= e.until) this.trails.get(`${e.from}|${e.to}|${e.color}`)!.trail.active = true;
    }
  }

  update(dt: number) {
    for (const f of this.ambient) f(dt);
    const a = new Vector3(), b = new Vector3();
    for (const { trail, from, to } of this.trails.values()) trail.sample(this.locate(from, a), this.locate(to, b), u.now.value);
    this.live = this.live.filter((s) => {
      s.update?.(dt);
      const alive = u.now.value - s.startedAt < s.life;
      if (!alive) s.object.visible = false;
      return alive;
    });
    if (this.flash) {
      const { light, startedAt, life, power } = this.flash;
      const k = Math.min((u.now.value - startedAt) / life, 1);
      light.intensity = power * (1 - k) ** 2.2 * Math.min(k * 14 + 0.35, 1) * u.glow.value * (1 - u.clay.value);
    }
    this.shake *= Math.exp(-dt * 6.5);
  }

  /** Remove anything still flying, e.g. after a clip change or scrub. */
  clear() {
    for (const s of this.live) {
      s.object.visible = false;
      s.startedAt = -1e3;
    }
    this.live = [];
    if (this.flash) this.flash.startedAt = -1e3;
    this.shake = 0;
  }

  dispose() {
    this.group.traverse((o) => {
      const m = o as Object3D & { geometry?: { dispose(): void }; material?: { dispose(): void } };
      if (!(o as { isSprite?: boolean }).isSprite) m.geometry?.dispose();
      m.material?.dispose();
    });
    this.group.removeFromParent();
  }
}

/** 0.2 is the "off" scale rigs use for hidden emitters (a true zero scale breaks matrices). */
const fade = (s: number) => Math.min(Math.max((s - 0.22) / 0.4, 0), 1);
