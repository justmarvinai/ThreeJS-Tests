/**
 * Material library. Forge names its materials (cloth, metal, glow ...); here each name
 * becomes a full node material. Colour comes from the vertex colours, baked ambient
 * occlusion from their alpha channel.
 */
import { DoubleSide, FrontSide, MeshPhysicalNodeMaterial, type Material } from 'three/webgpu';
import {
  Fn, attribute, float, luminance, max, mix, mx_fractal_noise_float, mx_noise_float, normalView, output,
  positionGeometry, positionViewDirection, positionWorld, pow, saturate, sin, smoothstep, vec3, vec4,
} from './tsl';
import { u } from './uniforms';

type N = any; // TSL node graphs are not worth fighting the type checker over

interface Recipe {
  rough: number;
  metal?: number;
  /** strength of the baked occlusion */
  ao?: number;
  sheen?: number;
  clearcoat?: number;
  /** light wrapping around thin or soft material */
  soft?: number;
  emissive?: number;
  /** small-scale colour and roughness variation */
  grain?: 'stone' | 'wood' | 'cloth' | 'leather' | 'metal';
  gem?: boolean;
  double?: boolean;
}

const recipes: Record<string, Recipe> = {
  matte: { rough: 0.82 },
  skin: { rough: 0.55, soft: 0.22, sheen: 0.12, ao: 0.5 },
  cloth: { rough: 0.92, sheen: 0.45, grain: 'cloth', soft: 0.04 },
  leather: { rough: 0.52, clearcoat: 0.18, grain: 'leather' },
  hair: { rough: 0.48, sheen: 0.35, soft: 0.05 },
  wood: { rough: 0.7, grain: 'wood' },
  stone: { rough: 0.86, grain: 'stone' },
  foliage: { rough: 0.78, soft: 0.14, sheen: 0.2 },
  bone: { rough: 0.6, soft: 0.06 },
  metal: { rough: 0.54, metal: 0.2, grain: 'metal' },
  gold: { rough: 0.5, metal: 0.25, grain: 'metal' },
  gem: { rough: 0.06, clearcoat: 1, gem: true, ao: 0.4 },
  glow: { rough: 0.5, emissive: 2.1, ao: 0 },
  eye: { rough: 0.12, clearcoat: 1, ao: 0.3 },
};

/** Dissolve pattern: solid below the reveal height, eaten away above it. */
const revealField: N = Fn(() => {
  const n = mx_noise_float(positionWorld.mul(9)).mul(0.12).add(mx_noise_float(positionWorld.mul(24)).mul(0.05));
  return u.reveal.sub(positionWorld.y.div(u.revealHeight)).add(n);
});

const grainOf = (kind: Recipe['grain'], p: N): { color: N; rough: N } => {
  switch (kind) {
    case 'stone': {
      const n = mx_fractal_noise_float(p.mul(7), 3);
      const speck = smoothstep(0.35, 0.6, mx_noise_float(p.mul(46)));
      return { color: float(1).add(n.mul(0.13)).sub(speck.mul(0.1)), rough: n.mul(0.1) };
    }
    case 'wood': {
      const warp = mx_noise_float(p.mul(vec3(2.2, 9, 9)));
      const lines = sin(p.y.add(p.z).mul(95).add(warp.mul(7))).mul(0.5).add(0.5);
      return { color: float(0.95).add(pow(lines, 3).mul(0.09)).add(warp.mul(0.06)), rough: lines.mul(0.08) };
    }
    case 'cloth': {
      const n = mx_noise_float(p.mul(30));
      return { color: float(1).add(n.mul(0.045)), rough: float(0) };
    }
    case 'leather': {
      const n = mx_fractal_noise_float(p.mul(22), 2);
      return { color: float(1).add(n.mul(0.1)), rough: n.mul(0.16) };
    }
    case 'metal': {
      const n = mx_fractal_noise_float(p.mul(16), 3);
      return { color: float(1).add(n.mul(0.045)), rough: n.mul(0.035) };
    }
    default:
      return { color: float(1), rough: float(0) };
  }
};

export function upgradeMaterial(source: Material): MeshPhysicalNodeMaterial {
  const name = source.name.replace(/\.\d+$/, '');
  const r = recipes[name] ?? recipes.matte;
  const m = new MeshPhysicalNodeMaterial();
  m.name = name;
  m.side = r.double ? DoubleSide : FrontSide;

  const painted: N = attribute('color', 'vec4');
  const p: N = positionGeometry.mul(u.extent);
  const grain = grainOf(r.grain, p);
  const clayTint = vec3(0.62, 0.56, 0.52);
  // rim lights cast no shadows; darken deep cavities so they do not light up from behind
  const cavity: N = r.ao === 0 ? float(1) : smoothstep(0, 0.34, painted.a).mul(0.72).add(0.28);
  const base: N = mix(painted.rgb.mul(grain.color), clayTint, u.clay).mul(cavity).toVar();
  const facing: N = saturate(normalView.dot(positionViewDirection));

  m.colorNode = base;
  m.metalnessNode = float(r.metal ?? 0).mul(float(1).sub(u.clay));
  m.roughnessNode = mix(float(r.rough).add(grain.rough).clamp(0.04, 1), 0.8, u.clay);
  m.aoNode = mix(1, painted.a, r.ao ?? 1);
  if (r.sheen) {
    m.sheenNode = base.mul(0.6).add(0.25).mul(r.sheen);
    m.sheenRoughnessNode = float(0.45);
  }
  if (r.clearcoat) {
    m.clearcoatNode = float(r.clearcoat).mul(float(1).sub(u.clay));
    m.clearcoatRoughnessNode = float(name === 'leather' ? 0.38 : 0.06);
  }

  const edge: N = smoothstep(0.075, 0.0, revealField()).mul(smoothstep(8, 1.6, u.reveal));
  let emit: N = u.revealColor.mul(edge).mul(7);
  if (r.soft) emit = emit.add(base.mul(pow(float(1).sub(facing), 2)).mul(r.soft));
  if (r.emissive) {
    const beat = float(1).add(sin(u.now.mul(2.1)).mul(0.6).add(sin(u.now.mul(5.3)).mul(0.2)).mul(u.pulse));
    // hot core: bright faces drift towards white instead of clipping flat
    const hot = mix(painted.rgb, vec3(1), pow(facing, 3).mul(0.1));
    emit = emit.add(hot.mul(r.emissive).mul(beat).mul(u.glow).mul(float(1).sub(u.clay)));
  }
  if (r.gem) {
    // cheap internal light: facets glow where light would exit the stone
    const inner = pow(facing, 1.5).mul(0.55).add(pow(float(1).sub(facing), 3).mul(0.9));
    emit = emit.add(painted.rgb.mul(inner).mul(0.85).mul(float(1).sub(u.clay)));
  }
  m.emissiveNode = emit;
  m.maskNode = revealField().greaterThan(0);

  m.outputNode = Fn(() => {
    const lit: N = output.toVar();
    // cel shading: quantise how strongly the surface is lit, keep its own colour
    const amount = luminance(lit.rgb).div(max(luminance(base), 0.02));
    const step1 = smoothstep(0.2, 0.24, amount);
    const step2 = smoothstep(0.62, 0.67, amount);
    const spec = smoothstep(2.4, 2.6, amount).mul(0.55);
    const shade = mix(vec3(0.3, 0.27, 0.46), vec3(0.72, 0.7, 0.8), step1);
    const cel = base.mul(mix(shade, vec3(1.12, 1.09, 1.02), step2)).add(spec).add(emit.mul(0.8));
    lit.rgb.assign(mix(lit.rgb, cel, u.toon));
    lit.rgb.assign(mix(lit.rgb, painted.rgb, u.unlit));
    lit.rgb.assign(mix(lit.rgb, normalView.mul(0.5).add(0.5), u.normals));
    return vec4(lit.rgb, 1);
  })();
  return m;
}

