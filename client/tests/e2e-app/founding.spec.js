import { test, expect, MOCK_STORE_KEY, openMap } from './fixtures.js';

// The founding members' price (docs/API.md "Founding members' price"; job 14): Business £3.99 /
// £39 and First Class £7.99 / £79 for the first 500 paying members, kept while they keep paying.
// Mock mode counts the places as the server does (src/dev/mock/foundingPlaces.js); here 499 are
// taken by other people (the fixtures' `foundingTaken`), so one is left. Taking the seeded test
// user's subscription out of the store puts them on Economy; mock mode's Checkout takes the card
// at once and comes back to the account page.

test.use({ foundingTaken: 499 });

const planCard = (page) => page.getByRole('region', { name: 'Your plan' });

/** The test user on Economy: their subscription taken out of the saved demo data. */
async function onEconomy(page) {
  await openMap(page);
  await page.evaluate((key) => {
    const db = JSON.parse(localStorage.getItem(key));
    db.subscriptions = db.subscriptions.filter((s) => s.userId !== 'mock-user');
    localStorage.setItem(key, JSON.stringify(db));
  }, MOCK_STORE_KEY);
}

test.describe("The founding members' price", () => {
  test('with one place left, a trial takes it and the Pricing page then shows the usual prices', { tag: '@phone' }, async ({ page }) => {
    await onEconomy(page);
    await page.goto('/pricing');
    const business = page.getByRole('article', { name: 'Business' });
    const first = page.getByRole('article', { name: 'First Class' });
    await expect(page.locator('[data-founding-offer]')).toHaveText(
      'Founding members’ price: 1 of 500 places left. For the first 500 members. Keep it for as long as you keep paying.',
    );
    await expect(business.locator('[data-founding-price="REGULAR"]')).toBeVisible();
    await expect(business.getByText('£3.99', { exact: true })).toBeVisible();
    await expect(business.getByText('or £39 a year: two months free')).toBeVisible();
    await expect(first.getByText('£7.99', { exact: true })).toBeVisible();
    await expect(first.getByText('or £79 a year: two months free')).toBeVisible();
    await expect(page.getByRole('article', { name: 'Economy' }).locator('[data-founding-price]')).toHaveCount(0);

    // The trial takes the last place, and ends in the founding price
    await business.getByRole('button', { name: 'Try free for 30 days' }).click();
    await expect(page).toHaveURL(/\/account\?billing=trial$/);
    const card = planCard(page);
    await expect(card.locator('[data-trial="REGULAR"]')).toHaveText(/^Free trial: 30 days left, until /);
    await expect(card.getByText(/^Free until .+\. Your first payment, £3\.99 a month, is then, unless you cancel before\.$/)).toBeVisible();
    await expect(card.locator('[data-founding-member="TRIAL"]')).toHaveText(
      'Founding member: your first payment is at the founding members’ price, and you keep it for as long as you keep paying.',
    );

    // None left: the usual prices, as the page was before the offer
    await page.goto('/pricing');
    await expect(page.locator('[data-current-plan] h3')).toHaveText('Business');
    await expect(business.getByText('£4.99', { exact: true })).toBeVisible();
    await expect(business.getByText('or £49 a year: two months free')).toBeVisible();
    await expect(first.getByText('£9.99', { exact: true })).toBeVisible();
    await expect(page.locator('[data-founding-offer]')).toHaveCount(0);
    await expect(page.locator('[data-founding-price]')).toHaveCount(0);
  });

  test('a Checkout makes a founding member, who keeps the price on a change of plan with none left', async ({ page }) => {
    await onEconomy(page);
    await page.goto('/account');
    const card = planCard(page);
    await expect(card.locator('[data-founding-offer]')).toContainText('Founding members’ price: 1 of 500 places left.');
    await expect(card.locator('[data-founding-price="REGULAR"]')).toHaveText('£4.99 £3.99 a month (usually £4.99), the founding members’ price');

    await card.getByRole('button', { name: 'Upgrade to Business' }).click();
    await expect(page).toHaveURL(/\/account\?billing=success$/);
    await expect(planCard(page).getByText('Paid monthly, £3.99 a month')).toBeVisible();
    await expect(planCard(page).locator('[data-founding-member="MEMBER"]')).toHaveText(
      /^Founding member since \d{1,2} \w{3} \d{4}\. You keep your price for as long as you keep paying\.$/,
    );

    // Every place gone now, but a member's price carries on to First Class
    await expect(planCard(page).locator('[data-founding-offer="member"]')).toBeVisible();
    await expect(planCard(page).locator('[data-founding-price="PREMIUM"]')).toContainText('£7.99 a month');
    await planCard(page).getByRole('button', { name: 'Upgrade to First Class' }).click();
    await expect(planCard(page).getByText('Paid monthly, £7.99 a month')).toBeVisible();
    await expect(planCard(page).locator('[data-founding-member="MEMBER"]')).toBeVisible();

    // The Pricing page is everyone's: no places left there
    await page.goto('/pricing');
    await expect(page.locator('[data-founding-offer]')).toHaveCount(0);
    await expect(page.getByRole('article', { name: 'First Class' }).getByText('£9.99', { exact: true })).toBeVisible();
  });
});
