import { test, expect, mapReady, openMap, openTool } from './fixtures.js';

// The map's loading stamps (14 Dec 2026, the user's report: "the custom loading page for the map
// seems to have blips. Where the stamps disappear for a fraction or a second and then come
// back"). Opening a map waits on the sign-in check, the map page's code, the map's details, the
// map's code and the map's own jobs, and each drew a loading screen of its own, the stamps
// landing again or starting over at each swap. Then the user's wish: "Those shouldnt be seperate
// screens. Just functions lined up on one loading screen" (MapLoading, MapLoadingStep).
test.use({ contextOptions: { reducedMotion: 'no-preference' } });

// The map's loading screen, and what shows once it has gone
const MAP = { screen: '[data-map-loading]', ready: 'nav[aria-label="Map tools"]' };
// A country's own map's, in the map's place, and its states drawn
const COUNTRY_MAP = { screen: '[data-country-map-loading]', ready: '[data-country-map] [data-state]' };

// Every frame from the first stamp until the map is open: each stamp on screen by its key with
// its opacity, which screen's box holds them, and whether that screen has the loading bar. In the
// page, so no frame is missed.
function watchTheStamps({ screen, ready }) {
  const seen = { frames: [], boxes: [], started: false };
  window.__stampsSeen = seen;
  const done = () => !document.querySelector(screen) && document.querySelector(ready);
  const tick = () => {
    if (done()) return;
    const stamps = [...document.querySelectorAll('[data-loading-stamp]')];
    if (stamps.length) seen.started = true;
    if (seen.started) {
      const box = stamps[0]?.parentElement ?? null;
      if (box && !seen.boxes.includes(box)) seen.boxes.push(box);
      const opacities = {};
      for (const stamp of stamps) opacities[stamp.dataset.loadingStamp] = parseFloat(getComputedStyle(stamp).opacity);
      const bar = Boolean(document.querySelector(`${screen} [data-loading-bar]`));
      seen.frames.push({ opacities, box: seen.boxes.indexOf(box), bar });
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

// What went wrong, frame by frame: a frame with no stamps, a stamp that went (the load is far
// shorter than the 32 s it takes to press every stamp once, so none is ever taken off), and a
// stamp that had landed going faint again
const stampTrouble = (page) =>
  page.evaluate(() => {
    const { frames, boxes } = window.__stampsSeen;
    const landed = new Set();
    const seenKeys = new Set();
    const trouble = { blank: [], gone: [], faintAgain: [] };
    frames.forEach(({ opacities, box }, index) => {
      const keys = Object.keys(opacities);
      if (!keys.length) trouble.blank.push(index);
      for (const key of seenKeys) if (!(key in opacities)) trouble.gone.push({ key, frame: index, screen: box + 1 });
      for (const key of keys) {
        seenKeys.add(key);
        if (opacities[key] >= 0.95) landed.add(key);
        else if (landed.has(key) && opacities[key] < 0.5) trouble.faintAgain.push({ key, frame: index, screen: box + 1, opacity: opacities[key] });
      }
      // Count a stamp gone only once
      for (const { key } of trouble.gone) seenKeys.delete(key);
    });
    const noBar = frames.filter(({ bar }) => !bar).length;
    return { frames: frames.length, screens: boxes.length, stamps: seenKeys.size, noBar, ...trouble };
  });

// One loading screen, drawn once, from the first stamp until the map is open, its bar on it
function expectOneSteadyScreen(seen) {
  expect(seen.frames).toBeGreaterThan(10);
  expect(seen.screens).toBe(1);
  expect(seen.noBar, 'frames with no loading bar').toBe(0);
  expect(seen.blank, 'frames with no stamps on screen').toEqual([]);
  expect(seen.gone.slice(0, 5), `stamps taken off the screen (${seen.gone.length})`).toEqual([]);
  expect(seen.faintAgain.slice(0, 5), `landed stamps faint again (${seen.faintAgain.length})`).toEqual([]);
}

test('opening the map is one loading screen, its stamps never blinking', async ({ page }) => {
  await page.addInitScript(watchTheStamps, MAP);
  await page.goto('/map');
  await mapReady(page);
  expectOneSteadyScreen(await stampTrouble(page));
});

// 14 Dec 2026, the user's report: "i have the same loading issue when opening a country on a map.
// it doesnt match the map page loading screen with the animation and loading bar. and the stamps
// flash out of existance and come back". A country's own map waits on its code, then its states
// and pins: one screen in the map's place, the same as the map's (MapExperience's MapLoading inMap).
test('opening a country’s own map is the map’s loading screen, once, its stamps never blinking', async ({ page }) => {
  // Its code and its outlines held back a moment, so both waits are seen (the code may have
  // been fetched already while the browser was idle)
  const holdBack = (pattern, ms) =>
    page.route(pattern, async (route) => {
      await new Promise((done) => setTimeout(done, ms));
      await route.continue();
    });
  await holdBack('**/src/components/countryMap/CountryMapView.jsx*', 800);
  await holdBack('**/src/utils/map/countryMaps/FR.js*', 1500);
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'France', exact: true }).click();
  const ticket = page.getByRole('dialog', { name: 'France' });
  await page.evaluate(watchTheStamps, COUNTRY_MAP);
  await ticket.getByRole('button', { name: 'Open France on its own map' }).click();
  const screen = page.locator(COUNTRY_MAP.screen);
  await expect(screen).toBeVisible();
  // The map's look: the bar and "Loading", in the map's place, the toolbar still over it
  await expect(screen.getByRole('status')).toHaveText('Loading');
  await expect(page.locator(MAP.screen)).toHaveCount(0);
  await expect(page.getByRole('navigation', { name: 'Map tools' })).toBeVisible();
  await expect(page.locator(COUNTRY_MAP.ready).first()).toBeVisible({ timeout: 15000 });
  await expect(screen).toHaveCount(0);
  expectOneSteadyScreen(await stampTrouble(page));
});
