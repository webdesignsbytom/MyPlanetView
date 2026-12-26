import { test, expect } from './fixtures.js';

// Dates for Americans (26 Dec 2026, the user's wish: "show the date and time in the american
// format just for americans using mm/dd/yyyy or mm/dd/yy"): a browser in a US time zone reads
// 11/14/2026, everyone else 14 November 2026 (utils/functions/usDates.js). The pre-rendered pages
// switch after their first render (hooks/useUsDates.js).

const MM_DD_YYYY = /^\d{2}\/\d{2}\/\d{4}$/;
const DAY_IN_WORDS = /^\d{1,2} [A-Z][a-z]+ \d{4}$/;

// The members' words with one review, as membersSay.spec.js serves them
const WORDS = `
export const MEMBER_QUOTES = [];
export const MEMBER_REVIEWS = [
  { rating: 5, words: 'The map looks lovely on our wall.', name: 'Jo', date: '2027-02-03', site: 'Trustpilot', url: 'https://www.trustpilot.com/reviews/example-1' },
];
export const REVIEW_SITE = null;
`;

const lastChecked = (page) => page.locator('dt:text-is("Last checked") + dd');

test.describe('Dates for Americans', () => {
  test.describe('in New York', () => {
    test.use({ timezoneId: 'America/New_York' });

    test('a country guide says when it was last checked month first', async ({ page }) => {
      await page.goto('/travel/asia/japan');
      await expect(lastChecked(page)).toHaveText(MM_DD_YYYY);
    });

    test('a review on the Pricing page is dated month first', async ({ page }) => {
      await page.route('**/src/utils/data/membersSayData.js*', (route) => route.fulfill({ contentType: 'text/javascript', body: WORDS }));
      await page.goto('/pricing');
      await expect(page.getByRole('link', { name: 'Jo on Trustpilot, 02/03/2027 (opens in a new tab)' })).toBeVisible();
    });
  });

  test.describe('in London', () => {
    test.use({ timezoneId: 'Europe/London' });

    test('a country guide says when it was last checked in words', async ({ page }) => {
      await page.goto('/travel/asia/japan');
      await expect(lastChecked(page)).toHaveText(DAY_IN_WORDS);
    });
  });
});
