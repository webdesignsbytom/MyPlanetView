import { test, expect, openMap } from './fixtures.js';
import { MAP_SETTINGS_STORAGE_KEY } from '../../src/utils/map/mapSettings.js';

// The country names at the world view (14 Dec 2026, the user's report: Madagascar and the
// Democratic Republic of the Congo had no name). A name too wide for its country shrinks a
// little (to three quarters of the usual size at most) and may then run a little past its
// country's edges (a quarter wider at most); the Republic of the Congo's, far wider than its
// country, still waits for a closer zoom. A wide screen, so the map opens at about zoom 1.
// Desktop only.

test.use({ viewport: { width: 1920, height: 1080 } });

test.beforeEach(async ({ page }) => {
  // Names are off to start with: this browser's copy of the settings turns them on (the mock's
  // profile has none, so it stands)
  await page.addInitScript((key) => {
    const saved = JSON.parse(localStorage.getItem(key) || '{}') || {};
    localStorage.setItem(key, JSON.stringify({ ...saved, showCountryNames: true }));
  }, MAP_SETTINGS_STORAGE_KEY);
});

const mapName = (page, name) => page.locator('[data-map-page] svg g.fill-map-names > text').filter({ hasText: new RegExp(`^${name}$`) });

test('the world view names Madagascar and the DR Congo, a little smaller than the rest', async ({ page }) => {
  await openMap(page);
  // The country names' group (the grid's and the poles' names share its colour class)
  const group = page.locator('[data-map-page] svg g.fill-map-names').filter({ has: page.locator('text', { hasText: /^Brazil$/ }) });
  const usual = Number(await group.getAttribute('font-size'));
  for (const name of ['Madagascar', 'Democratic Republic of the Congo']) {
    const text = mapName(page, name);
    await expect(text, name).toHaveCount(1);
    const size = Number(await text.getAttribute('font-size'));
    expect(size, name).toBeLessThan(usual);
    expect(size, name).toBeGreaterThanOrEqual(usual * 0.75 - 1e-6);
  }
  // Names that fit stay the usual size
  await expect(mapName(page, 'Brazil')).not.toHaveAttribute('font-size');
  // Far too wide for its country: not yet
  await expect(mapName(page, 'Republic of the Congo')).toHaveCount(0);
});
