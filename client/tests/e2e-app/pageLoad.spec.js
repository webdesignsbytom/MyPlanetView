import { test, expect } from './fixtures.js';

// 21 Dec 2026, the user's report and wish: a trip's address opened afresh showed "The content is
// loading, please wait..." with a spinner while the trip page's code downloaded; "all pages should
// just load and then have empty panels while we wait for content". The first render now waits for
// any page's code (main.jsx, lazyPages.js preloadPage), and anything still waiting (the sign-in
// check) shows only the page's frame: the site's bar over the empty page (LoadingScreen).

// From the moment the document is parsed until the page's h1 shows: whether the old loading words
// or a spinner ever showed outside the page itself, and whether the frame ever did
const watchTheLoad = () => {
  const seen = { words: false, frameSpinner: false, frame: false };
  window.__pageLoad = seen;
  const look = () => {
    if (/content is loading|please wait/i.test(document.body?.textContent || '')) seen.words = true;
    const frame = document.querySelector('[data-page-frame]');
    if (frame) {
      seen.frame = true;
      if (frame.querySelector('.animate-spin, svg[role="status"]')) seen.frameSpinner = true;
    }
  };
  new MutationObserver(look).observe(document.documentElement, { childList: true, subtree: true, characterData: true });
  look();
};

// (The sign-in check's frame is the guards' unit tests': mock mode answers the session inside the
// page, so it can't be held back here.)
const seenLoad = (page) => page.evaluate(() => window.__pageLoad);

test.describe('Opening a page afresh', () => {
  test('a trip’s address never shows a loading page, even while its code is slow to arrive', async ({ page }) => {
    // The trip page's code, held back, so the old loading page would have shown meanwhile
    await page.route('**/src/pages/trips/TripPage.jsx*', async (route) => {
      await new Promise((done) => setTimeout(done, 1500));
      await route.continue();
    });
    await page.addInitScript(`window.addEventListener('DOMContentLoaded', ${watchTheLoad.toString()})`);
    await page.goto('/trips/trip-italy');
    await expect(page.getByRole('heading', { level: 1, name: /Italian summer/i })).toBeVisible({ timeout: 30000 });
    const seen = await seenLoad(page);
    expect(seen.words).toBe(false);
    expect(seen.frameSpinner).toBe(false);
  });
});
