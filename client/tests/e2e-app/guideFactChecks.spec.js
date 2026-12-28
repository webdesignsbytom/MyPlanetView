import { test, expect } from './fixtures.js';

// 26 and 27 Dec 2026, the user: "i approve all drafts", then "check all the facts with mutliple
// sources" (docs/guides/FACT-CHECKS.md): the twenty guides and Antarctica, checked line by line
// and published. A few of them as a visitor finds them: open to search engines, shared with
// their own picture, dated, and in the words the sources backed.
const GUIDES = [
  { path: '/travel/europe/united-kingdom', name: 'United Kingdom', slug: 'united-kingdom', day: '26 December 2026', words: 'painted on the road' },
  { path: '/travel/asia/china', name: 'China', slug: 'china', day: '26 December 2026', words: "The world's longest high-speed rail network" },
  { path: '/travel/africa/kenya', name: 'Kenya', slug: 'kenya', day: '27 December 2026', words: "the hello you'll hear most as a visitor" },
  { path: '/travel/south-america/argentina', name: 'Argentina', slug: 'argentina', day: '27 December 2026', words: 'milongas (tango dances)' },
  { path: '/travel/antarctica', name: 'Antarctica', slug: 'antarctica', day: '27 December 2026', words: 'but the wind can make it feel much colder' },
];

test.describe('the guides checked line by line', () => {
  for (const guide of GUIDES) {
    test(`${guide.name}'s guide is published, dated and put right`, async ({ page }) => {
      await page.goto(guide.path);
      await expect(page.getByRole('heading', { level: 1 })).toContainText(guide.name, { timeout: 30_000 });
      await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', /^index,follow/);
      await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', new RegExp(`/brand/countries/${guide.slug}\\.jpg$`));
      const lastChecked = page.locator('dt', { hasText: 'Last checked' }).locator('xpath=following-sibling::dd[1]');
      await expect(lastChecked).toHaveText(guide.day);
      await expect(page.getByText(guide.words, { exact: false }).first()).toBeVisible();
    });
  }

  test('Antarctica keeps out what fewer than two sources backed', async ({ page }) => {
    await page.goto('/travel/antarctica');
    await expect(page.getByRole('heading', { level: 1 })).toContainText('Antarctica', { timeout: 30_000 });
    await expect(page.getByText('Penguin chicks hatch from late December.', { exact: false })).toBeVisible();
    await expect(page.locator('main')).not.toContainText('dearest');
    await expect(page.locator('main')).not.toContainText("ship's doctor");
    await expect(page.locator('[data-guide-fact="driving"]')).toContainText('None for visitors');
  });

  // 29 Dec 2026, the user: the posters come only from the adventure-posters folder, "never ever
  // use the old incorrect images". Aruba has none there yet, so its guide shares the default picture.
  test("Aruba's guide, with no poster yet, shares the default picture, never an old poster", async ({ page }) => {
    await page.goto('/travel/north-america/aruba');
    await expect(page.getByRole('heading', { level: 1 })).toContainText('Aruba', { timeout: 30_000 });
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', /\/brand\/og-default\.jpg$/);
    await expect(page.locator('img[src*="visitCountryPosters/aw-"]')).toHaveCount(0);
  });
});
