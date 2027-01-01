import { test, expect } from '@playwright/test';

// Each continent's page opens with its own introduction (2 Jan 2027, the user's wish after the SEO
// check: a list page earns its place in search with words of its own), under the hero and over
// its guides, and wakes up with no hydration error.

const CONTINENTS = [
  ['europe', 'Europe'],
  ['asia', 'Asia'],
  ['africa', 'Africa'],
  ['north-america', 'North America'],
  ['south-america', 'South America'],
  ['oceania', 'Oceania'],
];

test.describe('The continents’ introductions', () => {
  for (const [slug, name] of CONTINENTS) {
    test(`${name}: its introduction, then its guides`, async ({ page }) => {
      const errors = [];
      page.on('console', (message) => {
        if (message.type() === 'error') errors.push(message.text());
      });
      await page.goto(`/travel/${slug}`);
      const intro = page.locator(`section[data-continent-intro="${slug}"]`);
      await expect(intro).toBeVisible();
      await expect(intro.locator('h2')).toHaveText(`${name} through the year`);
      const paragraphs = intro.locator('p.max-w-prose');
      expect(await paragraphs.count()).toBeGreaterThanOrEqual(2);
      await expect(paragraphs.first()).toHaveClass(/guide-dropcap/);
      // The guides' cards come after it
      const firstGuide = page.locator('[data-country-guide]').first();
      await expect(firstGuide).toBeVisible();
      const [introBox, guideBox] = [await intro.boundingBox(), await firstGuide.boundingBox()];
      expect(guideBox.y).toBeGreaterThan(introBox.y + introBox.height);
      await expect(page.locator('h1')).toHaveCount(1);

      expect(errors.filter((text) => /hydrat/i.test(text))).toEqual([]);
    });
  }

  test('Antarctica’s guide has no continent introduction', async ({ page }) => {
    await page.goto('/travel/antarctica');
    await expect(page.locator('h1')).toHaveCount(1);
    await expect(page.locator('section[data-continent-intro]')).toHaveCount(0);
  });
});
