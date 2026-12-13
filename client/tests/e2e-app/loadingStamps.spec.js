import { test, expect, mapReady } from './fixtures.js';

// The map's loading stamps (14 Dec 2026, the user's report: "the custom loading page for the map
// seems to have blips. Where the stamps disappear for a fraction or a second and then come
// back"). Opening a map waits on the sign-in check, the map page's code, the map's details, the
// map's code and the map's own jobs, and each drew a loading screen of its own, the stamps
// landing again or starting over at each swap. Then the user's wish: "Those shouldnt be seperate
// screens. Just functions lined up on one loading screen" (MapLoading, MapLoadingStep).
test.use({ contextOptions: { reducedMotion: 'no-preference' } });

// Every frame from the first stamp until the map is open: each stamp on screen by its key with
// its opacity, and which screen's box holds them. In the page, so no frame is missed.
function watchTheStamps() {
  const seen = { frames: [], boxes: [], started: false };
  window.__stampsSeen = seen;
  const done = () => !document.querySelector('[data-map-loading]') && document.querySelector('nav[aria-label="Map tools"]');
  const tick = () => {
    if (done()) return;
    const stamps = [...document.querySelectorAll('[data-loading-stamp]')];
    if (stamps.length) seen.started = true;
    if (seen.started) {
      const box = stamps[0]?.parentElement ?? null;
      if (box && !seen.boxes.includes(box)) seen.boxes.push(box);
      const opacities = {};
      for (const stamp of stamps) opacities[stamp.dataset.loadingStamp] = parseFloat(getComputedStyle(stamp).opacity);
      seen.frames.push({ opacities, box: seen.boxes.indexOf(box) });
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
    return { frames: frames.length, screens: boxes.length, stamps: seenKeys.size, ...trouble };
  });

test('opening the map is one loading screen, its stamps never blinking', async ({ page }) => {
  await page.addInitScript(watchTheStamps);
  await page.goto('/map');
  await mapReady(page);
  const seen = await stampTrouble(page);
  expect(seen.frames).toBeGreaterThan(10);
  // One loading screen, drawn once, from the first stamp until the map is open
  expect(seen.screens).toBe(1);
  expect(seen.blank, 'frames with no stamps on screen').toEqual([]);
  expect(seen.gone.slice(0, 5), `stamps taken off the screen (${seen.gone.length})`).toEqual([]);
  expect(seen.faintAgain.slice(0, 5), `landed stamps faint again (${seen.faintAgain.length})`).toEqual([]);
});
