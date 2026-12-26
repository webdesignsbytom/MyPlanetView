import { test, expect, HOME_TITLE } from './fixtures.js';

// What members say, and the countries coloured in (docs/history/HISTORY.md job 15; docs/API.md "Community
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

  // The top is the user's pick from the hero lab since 24 Dec 2026, with nothing under its buttons (the
  // user's word: "this text wasnt in the mock up"): the home page's quote leads the members' section
  test('the home page shows its quote first among the members’ quotes, and no count', { tag: '@phone' }, async ({ page }) => {
    await withWords(page);
    await page.goto('/');
    const quotes = page.locator('[data-home-quote]');
    await expect(quotes.locator('blockquote')).toHaveText(['“My kids love the passport.”', '“I finally have every trip in one place.”']);
    await expect(quotes.locator('[data-member-byline]')).toHaveText(['Ana from Lisbon, Business member', 'Sam from Manchester, First Class member']);
    await expect(page.locator('[data-home-hero] blockquote, [data-home-hero] figure')).toHaveCount(0);
    expect(await countAnswered(page)).toEqual({ countriesColouredIn: expect.any(Number) });
    await expect(page.locator('[data-community-count]')).toHaveCount(0);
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
      await expect(page.locator('[data-home-quote] blockquote').first()).toHaveText('“My kids love the passport. We fill it in after every holiday.”');
      await expect(page.locator('[data-home-quote]')).toHaveCount(3);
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
