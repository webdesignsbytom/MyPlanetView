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
