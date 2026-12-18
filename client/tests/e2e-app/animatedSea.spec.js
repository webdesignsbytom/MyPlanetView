import { test, expect, HOME_MAP, openMap, openTool, pressCountry, pressTool } from './fixtures.js';

// The animated sea (13 Dec 2026, the user's wishes, after the map panels' scroll freeze:
// docs/launch/_SiteChecks/Scroll-freeze-on-map-panels.md): it changes in small steps a few
// times a second instead of on every frame, and stands still while a menu from the menu bar is
// open ("not little things like popups or badge achieved modals or progress menus").
// The other tests run with reduced motion, which leaves the sea still, so these turn motion on,
// once the map has loaded: loading it with the sea moving, four browsers at once kept headless
// Chromium drawing every frame, and the map took over 20 s (17 Dec 2026). The sea's animation
// follows the setting as it changes (motion-reduce:animate-none).
async function openMapWithMotion(page) {
  await openMap(page);
  await page.emulateMedia({ reducedMotion: 'no-preference' });
}

// The sea's two layers' animations, as the browser runs them
const seaAnimations = (page) =>
  page.evaluate(() =>
    document
      .getAnimations()
      .filter((a) => /^ocean-/.test(a.animationName || ''))
      .map((a) => ({ name: a.animationName, state: a.playState, easings: a.effect.getKeyframes().map((k) => k.easing) })),
  );
const expectSea = async (page, state) => {
  await expect.poll(async () => (await seaAnimations(page)).map((a) => a.state)).toEqual([state, state]);
  if (state === 'paused') await expect(page.locator('[data-sea="animated"]')).toHaveAttribute('data-sea-paused', '');
  else await expect(page.locator('[data-sea="animated"]')).not.toHaveAttribute('data-sea-paused');
};

test('the sea changes in steps, a few dozen colours a part, not on every frame', async ({ page }) => {
  await openMapWithMotion(page);
  const animations = await seaAnimations(page);
  expect(animations.map((a) => a.name).sort()).toEqual(['ocean-deep', 'ocean-mid']);
  // Each part's ease is a staircase (CSS linear()), sea-mid dropping at once at 75%
  const mid = animations.find((a) => a.name === 'ocean-mid');
  const deep = animations.find((a) => a.name === 'ocean-deep');
  expect(mid.easings[0]).toMatch(/^linear\(/);
  // (step-start, which the browser writes as steps(1, start))
  expect(mid.easings.filter((e) => /^(step-start|steps\(1, start\))$/.test(e))).toHaveLength(1);
  expect(deep.easings.filter((e) => e.startsWith('linear('))).toHaveLength(2);

  // Over the first part (12 s), sea-mid's layer takes only its steps' values: 37 at most,
  // where a smooth fade gives a new one on every frame
  const values = await page.evaluate(async () => {
    const sea = document.querySelector('[data-sea="animated"]');
    const layer = document.getAnimations().find((a) => a.animationName === 'ocean-mid');
    const was = layer.currentTime;
    const seen = new Set();
    for (let ms = 0; ms <= 12000; ms += 20) {
      layer.currentTime = ms;
      seen.add(getComputedStyle(sea, '::before').opacity);
    }
    layer.currentTime = was;
    return [...seen];
  });
  expect(values.length).toBeGreaterThan(20);
  expect(values.length).toBeLessThanOrEqual(37);
});

test('the sea stands still while a menu from the menu bar is open, and moves under a country’s ticket', async ({ page }) => {
  await openMapWithMotion(page);
  await expectSea(page, 'running');

  // A menu from the menu bar, then another, then none
  await openTool(page, 'Country list', 'Countries');
  await expectSea(page, 'paused');
  const settings = await openTool(page, 'Map settings', 'Settings');
  await expectSea(page, 'paused');
  await page.keyboard.press('Escape');
  await expect(settings).toBeHidden();
  await expectSea(page, 'running');

  // The share dialog is one of them too
  await pressTool(page, 'Share this map');
  const share = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
  await expect(share).toBeVisible();
  await expectSea(page, 'paused');
  await page.keyboard.press('Escape');
  await expect(share).toBeHidden();
  await expectSea(page, 'running');

  // A country's ticket, opened from the map, isn't
  await pressCountry(page, 'BR');
  await expect(page.getByRole('dialog', { name: 'Brazil' })).toBeVisible();
  await expectSea(page, 'running');
});
