import { test, expect, openMap, pressCountry, watchForWords } from './fixtures.js';

// A country's ticket's photos and moments (19 Dec 2026, the user's wishes, from a phone: with the
// map open a while, India's Moments and Album each showed "a boring loading spinner").

// What the map page loaded behind its loading screen shows for the whole visit, checked quietly
// each time the ticket opens; it showed for 20 minutes only, then loaded again behind a loader
test('a country’s photos and moments show at once with the map open over 20 minutes, never a loader', async ({ page }) => {
  await page.clock.install();
  await openMap(page);
  // 25 minutes on, firing none of the page's timers on the way
  const now = await page.evaluate(() => Date.now());
  await page.clock.setSystemTime(now + 25 * 60 * 1000);
  const photosLoading = await watchForWords(page, 'Loading photos…');
  const momentsLoading = await watchForWords(page, 'Loading moments…');

  await pressCountry(page, 'FR');
  const ticket = page.getByRole('dialog', { name: 'France' });
  await expect(ticket).toBeVisible();
  await expect(ticket.locator('[data-plain-photo]').first()).toBeVisible();
  await expect(ticket.locator('[data-moments-body] li').first()).toBeVisible();
  expect(await photosLoading()).toBe(false);
  expect(await momentsLoading()).toBe(false);
  await expect(ticket.locator('[data-list-loading]')).toHaveCount(0);
});

// A list that does have to load (a trip's album, loaded only when chosen) shows the panels' own
// loading stamp, the camera in its turning ring, never a plain spinner
test('a list that has to load shows its loading stamp, the camera in its turning ring', async ({ page }) => {
  await openMap(page);
  await pressCountry(page, 'FR');
  const ticket = page.getByRole('dialog', { name: 'France' });
  await expect(ticket).toBeVisible();
  const choices = ticket.locator('[data-country-trip]');
  await expect(choices.first()).toBeVisible();

  // Every loader added to the page, as it was when added
  await page.evaluate(() => {
    window.__listLoaders = [];
    new MutationObserver((records) => {
      for (const record of records) {
        for (const node of record.addedNodes) {
          if (!(node instanceof Element)) continue;
          const loaders = node.matches('[data-list-loading]') ? [node] : [...node.querySelectorAll('[data-list-loading]')];
          for (const loader of loaders) {
            window.__listLoaders.push({
              kind: loader.getAttribute('data-list-loading'),
              status: loader.getAttribute('role'),
              ring: Boolean(loader.querySelector('[data-busy-ring]')),
              icon: Boolean(loader.querySelector('svg')),
              words: loader.textContent,
            });
          }
        }
      }
    }).observe(document.body, { childList: true, subtree: true });
  });

  await choices.nth(1).click();
  await expect(choices.nth(1)).toHaveAttribute('aria-pressed', 'true');
  await expect(ticket.locator('[data-plain-photo]').first()).toBeVisible();
  await expect(ticket.locator('[data-list-loading]')).toHaveCount(0);
  const loaders = await page.evaluate(() => window.__listLoaders);
  expect(loaders.length).toBeGreaterThan(0);
  expect(loaders[0]).toEqual({ kind: 'photos', status: 'status', ring: true, icon: true, words: 'Loading photos…' });
});
