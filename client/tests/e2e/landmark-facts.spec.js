import { test, expect } from '@playwright/test';

// The landmarks' facts come one country at a time (2 Jan 2027, the user's wish after the build's
// size check: the first card opened used to fetch every landmark's facts, about 340 KB compressed),
// and each icon comes with the pages that show it, not in the script every page loads.

const FACTS_LICENCE = /\[\s*["']CC BY-SA 4\.0["']\s*,\s*["']https:\/\/creativecommons\.org\/licenses\/by-sa\/4\.0\/["']\s*\]/;

// Far apart, so a game ends within six guesses whichever landmark is today's
const GUESSES = ['France', 'Japan', 'Brazil', 'Kenya', 'Canada', 'Australia', 'India'];

test.describe('The landmarks’ facts, one country at a time', () => {
  test('the daily landmark’s card fetches only its own country’s facts', async ({ page }) => {
    // The card's photo and name come from the landmark list (hooks/useLandmarks.js); the test runs
    // with no API, so it answers an empty one
    await page.route(/\/api\/landmarks/, (route) =>
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'success', data: { landmarks: [] } }) }),
    );
    const errors = [];
    page.on('console', (message) => {
      if (message.type() === 'error') errors.push(message.text());
    });
    // Every script that is a facts file: each starts with its licence, as a pair of words and address
    const factFiles = [];
    page.on('response', async (response) => {
      if (!/\.js(\?|$)/.test(response.url())) return;
      const body = await response.text().catch(() => '');
      if (FACTS_LICENCE.test(body)) factFiles.push({ url: response.url(), size: body.length });
    });

    await page.goto('/daily-landmark-game');
    const field = page.getByPlaceholder('Type a country');
    const about = page.locator('[data-daily-about]');
    for (const country of GUESSES) {
      if (await about.count()) break;
      await field.fill(country);
      await page.locator('[data-daily-guess-form] button[type="submit"]').click();
    }
    await expect(about).toBeVisible();
    await expect(page.locator('[data-daily-about-words]')).toBeVisible();

    // Whatever arrived is one country's file, a few KB, never the whole world's (390 KB before)
    await page.waitForLoadState('networkidle');
    // Most landmarks have words; when today's does, they came in its country's file
    if (await page.locator('[data-daily-about-words] > p.text-lg').count()) expect(factFiles.length).toBeGreaterThan(0);
    const total = factFiles.reduce((sum, file) => sum + file.size, 0);
    expect(total, factFiles.map((file) => file.url).join(', ')).toBeLessThan(60_000);
    expect(errors).toEqual([]);
  });
});

test.describe('The icons, with their pages', () => {
  test('the home page draws its icons, and its first script holds no icon set', async ({ page }) => {
    const scripts = [];
    page.on('response', async (response) => {
      if (response.request().resourceType() !== 'script') return;
      scripts.push({ url: response.url(), body: await response.text().catch(() => '') });
    });
    await page.goto('/');
    await page.waitForLoadState('networkidle');
    // Its icons draw in the text's colour
    expect(await page.locator('svg[stroke="currentColor"], svg[fill="currentColor"]').count()).toBeGreaterThan(0);
    const entry = scripts.find((script) => /\/assets\/index-[\w-]+\.js$/.test(script.url));
    expect(entry, 'the entry script').toBeTruthy();
    // Before, every react-icons drawing the site used was here (262, about 116 KB of its 563 KB); each
    // is `attr:{viewBox:...}` once built
    const icons = entry.body.match(/attr:\{\s*"?viewBox"?\s*:/g) || [];
    expect(icons.length).toBeLessThan(20);
  });
});
