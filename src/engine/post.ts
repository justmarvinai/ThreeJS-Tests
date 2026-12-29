/** Post-processing: ambient occlusion, bloom, vignette and the art-style filters. */
import { RenderPipeline, type PerspectiveCamera, type Scene, type WebGPURenderer } from 'three/webgpu';
import {
  Fn, If, Loop, abs, builtinAOContext, dot, float, floor, fract, int, length, luminance, max, min, mix, mrt, normalView, pass, select, perspectiveDepthToViewZ,
  screenSize, screenUV, sin, smoothstep, vec2, vec3, vec4,
} from './tsl';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import type { LookId } from './looks';
import { u } from './uniforms';

type N = any;

export interface PostOptions {
  look: LookId;
  ao: boolean;
  bloom: boolean;
  samples: number;
  /** size of the model, scales the occlusion radius */
  scale: number;
}

export class Post {
  readonly pipeline: RenderPipeline;
  private disposables: { dispose?(): void }[] = [];

  constructor(renderer: WebGPURenderer, private scene: Scene, private camera: PerspectiveCamera) {
    this.pipeline = new RenderPipeline(renderer);
  }

  configure(o: PostOptions) {
    for (const d of this.disposables) d.dispose?.();
    this.disposables = [];
    const { scene, camera } = this;
    const ink = o.look === 'comic' || o.look === 'pixel';

    let depth: N = null;
    let normals: N = null;
    if (o.ao || ink) {
      const pre = pass(scene, camera, { samples: 0 }) as N;
      pre.transparent = false;
      pre.setMRT(mrt({ output: normalView }));
      normals = pre.getTextureNode();
      depth = pre.getTextureNode('depth');
      this.disposables.push(pre);
    }

    const main = pass(scene, camera, { samples: o.samples }) as N;
    this.disposables.push(main);
    if (o.ao) {
      const occ = ao(depth, normals, camera) as N;
      occ.resolutionScale = 0.5;
      occ.radius.value = o.scale * 0.16;
      occ.thickness.value = o.scale * 0.5;
      occ.scale.value = 1.15;
      occ.samples.value = 12;
      main.contextNode = builtinAOContext(occ.getTextureNode().sample(screenUV).r as N);
      this.disposables.push(occ);
    }
    const tex: N = main.getTextureNode();

    const viewZ = (at: N): N => {
      // not TSL's cameraNear/cameraFar: in this pass those belong to the full-screen quad
      const z = perspectiveDepthToViewZ(depth.sample(at).r, float(camera.near), float(camera.far)).negate();
      return select(z.lessThan(camera.near * 1.05), 900, z); // the sky leaves no depth
    };

    /** Lines where the surface breaks (silhouettes) or folds sharply (creases). */
    const inkAt = (at: N, width: N): N => {
      const px = vec2(width).div(screenSize);
      const n0 = normals.sample(at).xyz;
      const z0 = viewZ(at);
      const taps = [vec2(1, 0), vec2(-1, 0), vec2(0, 1), vec2(0, -1)].map((d) => at.add(d.mul(px)));
      let crease: N = float(0);
      let jump: N = float(0);
      for (const t of taps) {
        crease = max(crease, float(1).sub(dot(n0, normals.sample(t).xyz)));
        jump = max(jump, abs(viewZ(t).sub(z0)).div(z0));
      }
      const near = float(1).sub(smoothstep(o.scale * 6, o.scale * 9, z0));
      return max(smoothstep(0.42, 0.62, crease).mul(0.8), smoothstep(0.010, 0.018, jump)).mul(near);
    };

    let color: N;
    if (o.look === 'comic') {
      color = Fn(() => {
        const c = tex.sample(screenUV).toVar();
        const line = inkAt(screenUV, max(screenSize.y.div(700), 1));
        return vec4(mix(c.rgb, vec3(0.018, 0.012, 0.035), line), max(c.a, line));
      })();
    } else if (o.look === 'pixel') {
      color = Fn(() => {
        const cells = vec2(floor(float(190).mul(screenSize.x).div(screenSize.y)), 190);
        const at = floor(screenUV.mul(cells)).add(0.5).div(cells);
        const c = tex.sample(at).toVar();
        // ordered dither, then a coarse colour ramp in perceptual space
        const cell = floor(screenUV.mul(cells));
        const bayer = fract(cell.x.mul(0.5).add(cell.y.mul(0.75))).add(fract(cell.x.mul(0.25)).mul(0.25)).sub(0.45);
        // steps in brightness only, so that flat areas do not break up into coloured noise
        const lum = max(luminance(c.rgb.max(0)).pow(1 / 2.2), 0.02);
        const stepped = floor(lum.mul(11).add(bayer.mul(0.55)).add(0.5)).div(11);
        const q = c.rgb.max(0).mul(stepped.div(lum).pow(2.2));
        const line = inkAt(at, screenSize.y.div(190)).mul(0.75);
        return vec4(mix(q, q.mul(0.12), line), c.a);
      })();
    } else if (o.look === 'gemaelde') {
      // Kuwahara: every pixel takes the calmest of its four neighbourhoods
      color = Fn(() => {
        const px = vec2(max(screenSize.y.div(620), 1)).div(screenSize);
        const best = vec3(0).toVar();
        const bestVar = float(1e5).toVar();
        const a0 = tex.sample(screenUV).a;
        for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
          const sum = vec3(0).toVar();
          const sq = vec3(0).toVar();
          Loop({ start: int(0), end: int(5), type: 'int', condition: '<', name: 'i' }, ({ i }: N) => {
            Loop({ start: int(0), end: int(5), type: 'int', condition: '<', name: 'j' }, ({ j }: N) => {
              const c = min(tex.sample(screenUV.add(vec2(float(i).mul(sx), float(j).mul(sy)).mul(px))).rgb, 6).toVar();
              sum.addAssign(c);
              sq.addAssign(c.mul(c));
            });
          });
          const mean = sum.div(25);
          const v = luminance(sq.div(25).sub(mean.mul(mean)).max(0)).div(luminance(mean).add(0.02));
          If(v.lessThan(bestVar), () => {
            bestVar.assign(v);
            best.assign(mean);
          });
        }
        // canvas weave and a touch more colour
        const weave = sin(screenUV.x.mul(screenSize.x).mul(1.1)).mul(sin(screenUV.y.mul(screenSize.y).mul(1.1))).mul(0.018).add(1);
        const l = luminance(best);
        return vec4(mix(vec3(l), best, 1.18).max(0).mul(weave), a0);
      })();
    } else {
      color = tex.sample(screenUV);
    }

    let glow: N = vec3(0);
    if (o.bloom) {
      const b = bloom(tex, 1, 0.55, 1.05) as N;
      b.smoothWidth.value = 0.5;
      b.strength = u.bloom;
      glow = b.rgb;
      this.disposables.push(b);
    }

    this.pipeline.outputNode = Fn(() => {
      const c = color.toVar();
      const g = glow.toVar();
      const d = length(screenUV.sub(0.5).mul(vec2(1.05, 1)));
      const vig = float(1).sub(smoothstep(0.32, 0.86, d).mul(u.vignette));
      return vec4(c.rgb.add(g).mul(vig), max(c.a, luminance(g).clamp(0, 1)));
    })();
    this.pipeline.needsUpdate = true;
  }

  render() {
    this.pipeline.render();
  }

  dispose() {
    for (const d of this.disposables) d.dispose?.();
    this.pipeline.dispose();
  }
}
