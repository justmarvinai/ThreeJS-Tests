import { RenderTarget, UnsignedByteType, Vector2 } from 'three/webgpu';
import { assetById } from './catalog/catalog';
import { Stage } from './engine/Stage';
import { u } from './engine/uniforms';

const q = new URLSearchParams(location.search);

const stage = await Stage.create(document.querySelector('canvas')!, { webgl: q.has('webgl'), quality: (q.get('quality') as 'hoch') ?? 'hoch', dpr: Number(q.get('dpr') ?? 1) });

const size = stage.renderer.getDrawingBufferSize(new Vector2());
const target = new RenderTarget(size.x, size.y, { type: UnsignedByteType, depthBuffer: false });
stage.renderer.setRenderTarget(target);

const api = {
  stage,
  async load(id: string) {
    const asset = assetById(id);
    if (!asset) throw new Error(`unknown asset ${id}`);
    await stage.show(asset, false);
    return { clips: stage.model!.clips, height: stage.model!.height, backend: stage.backend };
  },
  /** Play a clip from its start to `t`, so that effects fired on the way are visible. */
  async run(clip: string, t: number, fps = 30) {
    stage.play(clip);
    stage.model!.play(clip, 0);
    stage.model!.seek(0); // drops whatever the previous shot left fading out
    stage.model!.paused = false;
    const n = Math.max(Math.round(t * fps), 1);
    for (let i = 0; i < n; i++) {
      u.now.value += t / n;
      stage.model!.update(t / n);
    }
    stage.model!.paused = true;
    stage.settle();
    await api.draw();
  },
  async draw(frames = 2) {
    for (let i = 0; i < frames; i++) {
      stage.tick(1 / 60);
      await new Promise((r) => requestAnimationFrame(r));
    }
  },
  /**
   * Current image as a data URL. Headless Chromium loses the WebGPU device as soon as it
   * presents to a canvas, so everything here renders into a target and reads that back.
   */
  async png() {
    stage.tick(0);
    const { width: w, height: h } = target;
    const raw = (await stage.renderer.readRenderTargetPixelsAsync(target, 0, 0, w, h)) as Uint8Array;
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const g = c.getContext('2d')!;
    const img = g.createImageData(w, h);
    const stride = raw.length / h;
    const flip = stage.backend === 'WebGL2';
    for (let y = 0; y < h; y++) {
      const from = (flip ? h - 1 - y : y) * stride;
      img.data.set(raw.subarray(from, from + w * 4), y * w * 4);
    }
    // stored premultiplied; PNG wants straight alpha
    for (let i = 0; i < img.data.length; i += 4) {
      const a = img.data[i + 3];
      if (a > 0 && a < 255) for (let k = 0; k < 3; k++) img.data[i + k] = Math.min(255, (img.data[i + k] * 255) / a);
    }
    g.putImageData(img, 0, 0);
    return c.toDataURL();
  },
  /** advance time without drawing, e.g. to let ambient particles spread */
  warm(seconds: number) {
    u.now.value += seconds;
  },
};
declare global {
  interface Window {
    api: typeof api;
    ready: boolean;
  }
}
window.api = api;
window.ready = true;
