/**
 * TSL without static types. The published typings reject many valid node graphs
 * (mixed vec/float maths, named loops), so shader code imports from here instead.
 */
import * as TSL from 'three/tsl';

export const {
  Fn, If, Loop, abs, atan, attribute, builtinAOContext, cameraPosition, color, cos, dot, float, floor, fract, hash, instanceIndex, int,
  length, luminance, max, min, mix, mrt, mx_fractal_noise_float, mx_noise_float, normalView, normalWorldGeometry, output, pass, perspectiveDepthToViewZ,
  positionGeometry, positionLocal, positionViewDirection, positionWorld, pow, saturate, select, screenSize, screenUV, sin, smoothstep, step, uv, vec2, vec3, vec4,
} = TSL as unknown as Record<string, any>;

export { uniform } from 'three/tsl';
