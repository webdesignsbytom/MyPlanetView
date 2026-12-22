import { test, expect, HOME_TITLE } from './fixtures.js';

// What members say, and the countries coloured in (docs/JOBS.md job 15; docs/API.md "Community
// counts"). Mock mode counts the store's maps and 48,173 more of other people's; the quotes and
// reviews come from a file (src/utils/data/membersSayData.js), empty until there are real ones,
// so a test that wants them serves the module with test entries in its place. In development the
// test site shows samples while the file is empty (src/dev/memberSamples.js): the tests start with
// them off (fixtures.js `memberSamples`), and the last ones turn them on.

const COUNT = /^\d{2},\d{3} countries coloured in on My Planet View$/;

// The data file as it will be once members have said yes: two quotes (the second the home
// page's), a review and the review site
const WORDS = `
export const MEMBER_QUOTES = [
  { words: 'I finally have every trip in one place.', name: 'Sam', from: 'Manchester', plan: 'PREMIUM', agreed: '2027-01-12, by email' },
  { words: 'My kids love the passport.', name: 'Ana', from: 'Lisbon', plan: 'REGULAR', agreed: '2027-01-20, in the beta group', home: true },
];
export const MEMBER_REVIEWS = [
  { rating: 5, words: 'The map looks lovely on our wall.', name: 'Jo', date: '2027-02-03', site: 'Trustpilot', url: 'https://www.trustpilot.com/reviews/example-1' },
];
export const REVIEW_SITE = { name: 'Trustpilot', url: 'https://www.trustpilot.com/review/example', rating: 4.8, count: 120, checked: '2027-03-01' };
`;
const withWords = (page) =>
  page.route('**/src/utils/data/membersSayData.js*', (route) => route.fulfill({ contentType: 'text/javascript', body: WORDS }));

// The page's own request for the count (asked once a visit, src/api/communityApi.js), answered,
// and a frame for React to draw what it said: so a count that isn't there never comes
async function countAnswered(page) {
  const answer = await page.evaluate(async () => (await import('/src/api/communityApi.js')).getCommunityCounts());
  await page.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))));
  return answer;
}

test.describe('What members say', () => {
  test('the Pricing page says how many countries are coloured in, and shows no quotes until there are real ones', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/pricing');
    await expect(page.locator('[data-community-count]')).toHaveText(COUNT);
    await expect(page.getByRole('heading', { name: 'What members say' })).toHaveCount(0);
    await expect(page.locator('[data-member-quote], [data-member-review]')).toHaveCount(0);
  });

  test('the Pricing page shows the quotes, the review and the review site’s rating under the plans', { tag: '@phone' }, async ({ page }) => {
    await withWords(page);
    await page.goto('/pricing');
    const card = page.getByRole('region', { name: 'What members say' });
    await expect(card.locator('[data-member-quote] blockquote')).toHaveText(['“I finally have every trip in one place.”', '“My kids love the passport.”']);
    await expect(card.locator('[data-member-quote] [data-member-byline]')).toHaveText(['Sam from Manchester, First Class member', 'Ana from Lisbon, Business member']);
    await expect(card.locator('[data-member-review]')).toContainText('The map looks lovely on our wall.');
    await expect(card.getByRole('link', { name: 'Jo on Trustpilot, 3 February 2027 (opens in a new tab)' })).toHaveAttribute(
      'href',
      'https://www.trustpilot.com/reviews/example-1',
    );
    await expect(card.getByRole('link', { name: /^Rated 4\.8 out of 5 from 120 reviews on Trustpilot \(March 2027\)/ })).toBeVisible();
    // The count first, then the card, both under the plans
    await expect(page.locator('[data-community-count]')).toHaveText(COUNT);
    const order = await page.locator('main').evaluate((main) =>
      [...main.querySelectorAll('#pricing-plans-heading, #pricing-members-heading, [data-community-count]')].map((el) => el.id || 'count'),
    );
    expect(order).toEqual(['pricing-plans-heading', 'count', 'pricing-members-heading']);
  });

  test('the home page shows its quote and the count under the button, and the count moves nothing', { tag: '@phone' }, async ({ page }) => {
    await withWords(page);
    await page.goto('/');
    const button = page.getByRole('link', { name: /Your Travel Map/ });
    await expect(page.locator('.home-quote blockquote')).toHaveText('“My kids love the passport.”');
    await expect(page.locator('.home-quote figcaption')).toHaveText('Ana from Lisbon, Business member');
    const count = page.locator('[data-community-count]');
    await expect(count).toHaveText(COUNT);
    await page.evaluate(() => document.fonts.ready);
    // Below the button and the quote, inside the hero, and fully on the page
    const [buttonBox, quoteBox, countBox, heroBox] = await Promise.all([
      button.boundingBox(),
      page.locator('.home-quote').boundingBox(),
      count.boundingBox(),
      page.locator('[data-home-page] .hero').boundingBox(),
    ]);
    expect(countBox.y).toBeGreaterThanOrEqual(quoteBox.y + quoteBox.height - 1);
    expect(countBox.y).toBeGreaterThan(buttonBox.y + buttonBox.height);
    expect(countBox.y + countBox.height).toBeLessThanOrEqual(heroBox.y + heroBox.height);
    expect(countBox.x).toBeGreaterThanOrEqual(0);
    expect(countBox.x + countBox.width).toBeLessThanOrEqual(page.viewportSize().width);

    // With no count (below the server's minimum), the button and the quote are where they were
    await page.evaluate(() => localStorage.setItem('mpv:mockColouredIn', '0'));
    await page.reload();
    await expect(page.locator('.home-quote')).toBeVisible();
    expect(await countAnswered(page)).toEqual({ countriesColouredIn: null });
    await page.evaluate(() => document.fonts.ready);
    await expect(page.locator('[data-community-count]')).toHaveCount(0);
    expect(await button.boundingBox()).toEqual(buttonBox);
    expect(await page.locator('.home-quote').boundingBox()).toEqual(quoteBox);
  });

  test('below the minimum, neither page says a count', async ({ page }) => {
    await page.addInitScript(() => localStorage.setItem('mpv:mockColouredIn', '0'));
    await page.goto('/');
    await expect(page.getByRole('heading', { level: 1, name: HOME_TITLE })).toBeVisible();
    expect(await countAnswered(page)).toEqual({ countriesColouredIn: null });
    await expect(page.locator('[data-community-count]')).toHaveCount(0);
    await page.goto('/pricing');
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    expect(await countAnswered(page)).toEqual({ countriesColouredIn: null });
    await expect(page.locator('[data-community-count]')).toHaveCount(0);
  });

  test.describe('the test site’s samples', () => {
    test.use({ memberSamples: true });

    // Audit 2 (22 Dec 2026), D1: WCAG 2.2's 24 px target size, on a phone too
    test('the review links on the Pricing page are 24 px tall at least', { tag: '@phone' }, async ({ page }) => {
      await page.goto('/pricing');
      const card = page.getByRole('region', { name: 'What members say' });
      const links = card.getByRole('link', { name: /opens in a new tab/ });
      await expect(links.first()).toBeVisible();
      const heights = await links.evaluateAll((all) => all.map((link) => link.getBoundingClientRect().height));
      expect(heights.length).toBeGreaterThan(1);
      for (const height of heights) expect(height).toBeGreaterThanOrEqual(24);
    });

    test('fill the Pricing page and the home page while there’s nothing real yet', { tag: '@phone' }, async ({ page }) => {
      await page.goto('/pricing');
      const card = page.getByRole('region', { name: 'What members say' });
      await expect(card.locator('[data-member-quote]')).toHaveCount(6);
      await expect(card.locator('[data-member-review]')).toHaveCount(3);
      await expect(card.locator('[data-review-site]')).toHaveText(/^Rated 4\.8 out of 5 from 126 reviews on Trustpilot \(December 2026\)/);
      await expect(card.locator('[data-member-quote] [data-member-byline]').first()).toHaveText('Hannah from Leeds, First Class member');
      await page.goto('/');
      await expect(page.locator('.home-quote blockquote')).toHaveText('“My kids love the passport. We fill it in after every holiday.”');
      await expect(page.locator('[data-community-count]')).toHaveText(COUNT);
    });

    test('fill in the count where the server keeps it back, and give way to real words', async ({ page }) => {
      await page.addInitScript(() => localStorage.setItem('mpv:mockColouredIn', '0'));
      await page.goto('/pricing');
      await expect(page.locator('[data-community-count]')).toHaveText('48,210 countries coloured in on My Planet View');
      await withWords(page);
      await page.reload();
      const card = page.getByRole('region', { name: 'What members say' });
      await expect(card.locator('[data-member-quote]')).toHaveCount(2);
      await expect(card.locator('[data-member-quote] [data-member-byline]')).toHaveText(['Sam from Manchester, First Class member', 'Ana from Lisbon, Business member']);
    });
  });
});
