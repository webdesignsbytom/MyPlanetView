import { test, expect, mapReady } from './fixtures.js';

// The map's loading screen's bar (8 Dec 2026, the user's wish): under the word "Loading" (no
// dots), a bar filling as the map loads, with a plane flying along it, then a train, then a bus.
// The screen is gone in a moment in mock mode, so the page notes what it saw while it was up.

// Before the page's own code runs: every value the bar shows, and, the first time one is
// there, the word over it, its travellers in order, whether they show and how they move
const watchTheBar = () =>
  window.addEventListener('DOMContentLoaded', () => {
    const seen = { values: [], word: null, travellers: null, laneShown: null, runs: null };
    window.__loadingBar = seen;
    const look = () => {
      const bar = document.querySelector('[data-loading-bar]');
      if (!bar) return;
      const value = Number(bar.querySelector('[role="progressbar"]').getAttribute('aria-valuenow'));
      if (seen.values[seen.values.length - 1] !== value) seen.values.push(value);
      if (seen.travellers) return;
      seen.word = bar.parentElement.querySelector('[role="status"]')?.textContent ?? null;
      const travellers = [...bar.querySelectorAll('[data-vehicle]')];
      seen.travellers = travellers.map((el) => el.getAttribute('data-vehicle'));
      seen.laneShown = getComputedStyle(travellers[0].parentElement).display !== 'none';
      seen.runs = travellers.map((el) => getComputedStyle(el).animationName);
    };
    new MutationObserver(look).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['aria-valuenow'] });
    look();
  });

const seenBar = (page) => page.evaluate(() => window.__loadingBar);

// From the moment it runs until the map is drawn: what was first drawn in place of what was on
// screen (the empty app shell, or the page before), whether a spinner page ever showed (the app's
// "The content is loading" screen, or the sign-in guard's spinner) and whether the map's own
// loading screen did
const watchTheWayIn = () => {
  const seen = { first: null, spinner: false, stamps: false };
  window.__wayIn = seen;
  const root = document.getElementById('root');
  const before = document.querySelector('main');
  const look = () => {
    const replaced = before ? !before.isConnected : root.childElementCount > 0;
    if (seen.first === null && replaced) seen.first = root.querySelector('[data-loading-bar]') ? 'stamps' : 'something else';
    if (document.querySelector('#loading-screen, .animate-spin')) seen.spinner = true;
    if (document.querySelector('[data-loading-bar]')) seen.stamps = true;
    if (document.querySelector('svg[role="application"]')) observer.disconnect();
  };
  const observer = new MutationObserver(look);
  observer.observe(document.documentElement, { childList: true, subtree: true });
  look();
};

const STRAIGHT_IN = { first: 'stamps', spinner: false, stamps: true };

const seenWayIn = (page) => page.evaluate(() => window.__wayIn);

// The map page's code, held back a moment, so what shows while it downloads is seen
const slowMapPageCode = (page) =>
  page.route('**/src/pages/map/MapPage.jsx*', async (route) => {
    await new Promise((done) => setTimeout(done, 1500));
    await route.continue();
  });

// 13 Dec 2026, the user's wish: straight into the map's own loading screen, its code ready to go,
// never a page before it (App's MapRoute, AuthenticateUser's `waiting`, MapLoadingScreen, main.jsx)
test('a page load of the map draws its own loading screen first, with nothing before it', async ({ page }) => {
  await page.addInitScript(`window.addEventListener('DOMContentLoaded', ${watchTheWayIn.toString()})`);
  await slowMapPageCode(page);
  await page.goto('/map');
  await mapReady(page);
  expect(await seenWayIn(page)).toEqual(STRAIGHT_IN);
});

test('a map opened by its id draws its own loading screen first too', async ({ page }) => {
  await page.addInitScript(`window.addEventListener('DOMContentLoaded', ${watchTheWayIn.toString()})`);
  await slowMapPageCode(page);
  await page.goto('/maps/map-home');
  await mapReady(page);
  expect(await seenWayIn(page)).toEqual(STRAIGHT_IN);
});

test('going to the map from another page goes straight into its own loading screen', async ({ page }) => {
  await slowMapPageCode(page);
  await page.goto('/');
  const link = page.locator('#site-nav').getByRole('link', { name: 'My map', exact: true });
  await expect(link).toBeVisible();
  await page.evaluate(watchTheWayIn);
  await link.click();
  await mapReady(page);
  expect(await seenWayIn(page)).toEqual(STRAIGHT_IN);
});

test('the loading screen says "Loading" over a bar that fills, a plane, a train and a bus along it', async ({ page }) => {
  await page.addInitScript(watchTheBar);
  await page.goto('/map');
  await mapReady(page);
  const seen = await seenBar(page);
  expect(seen.word).toBe('Loading');
  expect(seen.travellers).toEqual(['plane', 'train', 'bus']);
  // It filled as the map loaded, never going back
  expect(seen.values.length).toBeGreaterThan(1);
  expect(Math.max(...seen.values)).toBeGreaterThan(0);
  seen.values.slice(1).forEach((value, i) => expect(value).toBeGreaterThanOrEqual(seen.values[i]));
  // The tests' browsers ask for reduced motion: the travellers stay away
  expect(seen.laneShown).toBe(false);
});

test.describe('with motion', () => {
  test.use({ contextOptions: { reducedMotion: 'no-preference' } });

  test('the plane, the train and the bus each take their turn along the bar', async ({ page }) => {
    await page.addInitScript(watchTheBar);
    await page.goto('/map');
    await mapReady(page);
    const seen = await seenBar(page);
    expect(seen.laneShown).toBe(true);
    expect(seen.runs).toEqual(['plane-run', 'train-run', 'bus-run']);
  });
});
