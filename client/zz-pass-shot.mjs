import { chromium } from 'playwright';
const out = process.argv[2];
const tag = process.argv[3];
const browser = await chromium.launch();
for (const [name, opts] of [
  ['wide', { viewport: { width: 1920, height: 1000 }, colorScheme: 'light' }],
  ['dark', { viewport: { width: 1920, height: 1000 }, colorScheme: 'dark' }],
  ['phone', { viewport: { width: 390, height: 844 }, colorScheme: 'light', deviceScaleFactor: 2 }],
]) {
  const page = await browser.newPage(opts);
  await page.goto('http://localhost:5231/passport', { timeout: 90000 });
  const hero = page.locator('[data-passport-hero]');
  await hero.waitFor({ timeout: 90000 });
  await page.addStyleTag({ content: 'aside[aria-label="Mock mode"]{display:none!important}' });
  await page.waitForTimeout(3000);
  await (name === 'phone' ? page.locator('[data-passport-prints]') : hero).screenshot({ path: `${out}/pass-${name}-${tag}.png`, timeout: 60000 });
  await page.close();
}
await browser.close();
