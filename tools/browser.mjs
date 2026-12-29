/** Shared by the capture tools: dev server + headless Chromium with software WebGPU. */
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { resolve } from 'node:path';
import { createServer } from 'vite';

export const root = resolve(import.meta.dirname, '..');

export function playwright() {
  const require = createRequire(import.meta.url);
  const tries = ['playwright', 'playwright-core'];
  const bases = [root, execSync('npm root -g').toString().trim(), '/opt/node-tools/node_modules'];
  for (const t of tries) for (const b of bases) {
    try {
      return require(require.resolve(t, { paths: [b] }));
    } catch {}
  }
  throw new Error('Playwright not found. Install it with: npm i -D playwright');
}

export async function open({ width = 900, height = 900, dpr = 1, webgl = false, path } = {}) {
  const server = await createServer({ root, logLevel: 'error', server: { port: 0, host: '127.0.0.1', hmr: false, watch: null } });
  await server.listen();
  const url = `http://127.0.0.1:${server.httpServer.address().port}`;
  const browser = await playwright().chromium.launch({
    args: webgl ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : ['--enable-unsafe-webgpu', '--use-webgpu-adapter=swiftshader', '--enable-features=Vulkan', '--use-vulkan=swiftshader'],
  });
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  const errors = [];
  const broken = new Promise((_, fail) => page.on('pageerror', (e) => (errors.push(e.message), fail(e))));
  broken.catch(() => {});
  page.on('console', (m) => (m.type() === 'error' || m.type() === 'warning') && errors.push(`${m.type()}: ${m.text().slice(0, 700)}`));
  await page.goto(url + (path ?? `/capture.html?dpr=${dpr}${webgl ? '&webgl' : ''}`));
  if (!path) await Promise.race([page.waitForFunction('window.ready', null, { timeout: 60000 }), broken]).catch(async () => {
    await browser.close();
    await server.close();
    throw new Error('stage did not start\n' + errors.join('\n'));
  });
  return { page, url, errors, close: async () => { await browser.close(); await server.close(); } };
}

/** Current stage image as a PNG buffer. */
export const grab = async (page) => Buffer.from((await page.evaluate(() => window.api.png())).split(',')[1], 'base64');
