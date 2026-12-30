/**
 * Drives the built site like a visitor and saves screenshots to .forge/ui/.
 * Needs `npm run build` first. Uses WebGL2: headless Chromium cannot present WebGPU.
 *
 *   npm run ui [-- desktop|phone]
 */
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { preview } from 'vite';
import { playwright, root } from './browser.mjs';

const only = process.argv[2];
const out = join(root, '.forge', 'ui');
mkdirSync(out, { recursive: true });
const server = await preview({ root, logLevel: 'error', preview: { port: 0, host: '127.0.0.1' } });
const url = `http://127.0.0.1:${server.httpServer.address().port}`;
const { chromium } = playwright();
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const problems = [];
const check = (ok, what) => (ok ? console.log(`ok   ${what}`) : (problems.push(what), console.log(`FAIL ${what}`)));

async function visit(name, options) {
  const page = await browser.newPage(options);
  page.setDefaultTimeout(40_000);
  page.on('pageerror', (e) => problems.push(`${name}: ${e.message}`));
  page.on('console', (m) => m.type() === 'error' && problems.push(`${name}: ${m.text().slice(0, 300)}`));
  const shot = (n) => page.screenshot({ path: join(out, `${name}-${n}.png`) });
  const overflow = () => page.evaluate(() => document.documentElement.scrollWidth - innerWidth);

  await page.goto(url);
  await page.waitForLoadState('networkidle');
  await page.screenshot({ path: join(out, `${name}-library.png`), fullPage: true });
  check((await overflow()) <= 0, `${name}: library has no sideways scroll`);
  const cards = await page.locator('.niche:not(.vacant)').count();
  check(cards >= 2, `${name}: ${cards} models listed`);
  await page.getByRole('button', { name: /^Monster/ }).click();
  check((await page.locator('.niche:not(.vacant)').count()) < cards, `${name}: category filter`);
  await page.getByRole('button', { name: /^Alle/ }).click();
  await page.getByLabel('Modelle suchen').fill('gibtesnicht');
  check(await page.getByText('Kein Modell passt dazu.').isVisible(), `${name}: empty search result`);

  await page.goto(`${url}/modell/moosgolem?webgl&quality=spar`);
  await page.locator('.clips button:enabled').first().waitFor();
  await page.waitForTimeout(2500);
  await shot('viewer');
  check((await overflow()) <= 0, `${name}: viewer has no sideways scroll`);
  await page.locator('.clips').getByRole('button', { name: 'Slam', exact: true }).click();
  check((await page.locator('.clips [aria-pressed=true]').textContent()) === 'Slam', `${name}: clip starts`);
  await page.getByLabel('Zeitpunkt in der Animation').fill('1.4');
  check((await page.locator('.clock').textContent()).startsWith('1,40'), `${name}: timeline seeks`);
  await page.waitForTimeout(700);
  await shot('slam');
  if (!(await page.locator('.panel').isVisible())) await page.getByRole('button', { name: 'Einstellungen', exact: true }).click();
  await page.locator('.panel').getByRole('button', { name: 'Comic' }).click();
  await page.locator('.panel').getByRole('button', { name: 'Abendsonne' }).click();
  await page.waitForTimeout(1500);
  await shot('comic');
  await page.getByRole('button', { name: 'Feedback geben' }).click();
  await page.getByRole('button', { name: 'Bitte ändern' }).click();
  await page.getByLabel('Was fällt dir auf?').fill('Die Fäuste dürfen größer sein.');
  await page.waitForTimeout(300);
  await shot('feedback');
  const issue = await page.getByRole('link', { name: /GitHub-Issue/ }).getAttribute('href');
  check(issue.includes('issues/new') && issue.includes('comic'), `${name}: feedback carries the view`);
  await page.keyboard.press('Escape');
  await page.goto(`${url}/modell/kestrel-guard?webgl&quality=spar&clip=KestrelDive`);
  await page.locator('.clips button:enabled').first().waitFor();
  await page.getByLabel('Zeitpunkt in der Animation').fill('1.5');
  await page.waitForTimeout(6000); // touching the timeline must not freeze the appearing effect
  await shot('knight');
  check(await page.locator('.clips [aria-pressed=true]').evaluate((b) => b.getBoundingClientRect().right <= innerWidth && b.getBoundingClientRect().left >= 0), `${name}: playing clip is in sight`);
  check((await page.locator('.clips [aria-pressed=true]').textContent()) === 'KestrelDive', `${name}: clip from the address`);
  check((await overflow()) <= 0, `${name}: long clip list has no sideways scroll`);
  await page.goto(`${url}/modell/nocthar?webgl&quality=spar`);
  await page.locator('.clips button:enabled').first().waitFor();
  if (!(await page.locator('.hero:visible').count())) await page.getByRole('button', { name: 'Einstellungen', exact: true }).click();
  await page.locator('.hero:visible').getByRole('button', { name: /Mondsturz/ }).click();
  check((await page.locator('.clips [aria-pressed=true]').textContent()) === 'Moonfall', `${name}: ability plays its clip`);
  check(await page.locator('.hero:visible').getByText('Setzt den Mond wieder zusammen').isVisible(), `${name}: ability is explained`);
  await page.getByLabel('Zeitpunkt in der Animation').fill('2.7');
  await page.waitForTimeout(2500);
  await shot('hero');
  check((await overflow()) <= 0, `${name}: hero has no sideways scroll`);
  await page.goto(`${url}/modell/gibtesnicht`);
  check(await page.getByText('Dieses Fach gibt es nicht.').isVisible(), `${name}: unknown model`);
  await page.close();
}

const phone = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true };
await Promise.all([
  only !== 'phone' && visit('desktop', { viewport: { width: 1440, height: 900 } }),
  only !== 'desktop' && visit('phone', phone),
].filter(Boolean)).catch((e) => problems.push(e.message));
await browser.close();
await server.close();
if (problems.length) console.log('\nproblems:\n' + [...new Set(problems)].join('\n'));
process.exit(problems.length ? 1 : 0);
