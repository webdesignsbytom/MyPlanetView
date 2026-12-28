import { test, expect, MOCK_STORE_KEY, openMap } from './fixtures.js';

// The founding members' price (docs/API.md "Founding members' price"; job 14): Business £4.49 /
// £35.99 and First Class £5.99 / £47.99 for the first 250 paying members, kept while they keep paying.
// Mock mode counts the places as the server does (src/dev/mock/foundingPlaces.js); here 249 are
// taken by other people (the fixtures' `foundingTaken`), so one is left. Taking the seeded test
// user's subscription out of the store puts them on Economy; mock mode's Checkout takes the card
// at once and comes back to the account page.

test.use({ foundingTaken: 249 });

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
    // Its words (the stamp on its left has its own lettering)
    await expect(page.locator('[data-founding-offer] p')).toHaveText(
      'Founding members’ price 1 of 250 places left. For the first 250 members. Keep it for as long as you keep paying.',
    );
    // The places left on a line of their own, under the name (the user's wish)
    const name = await page.locator('[data-founding-offer] strong').boundingBox();
    const places = await page.locator('[data-founding-places]').boundingBox();
    expect(places.y).toBeGreaterThanOrEqual(name.y + name.height - 1);
    // 16 Dec 2026, the user's wish: it stands out from the page's other notes, a price tag beside it
    await expect(page.locator('[data-founding-offer] [data-founding-icon] svg')).toBeVisible();
    // Two lines as the plan cards have, and their own shadow, never a gold glow (the user:
    // "i dont like it glowing", "the other container have 2 borders"): since 19 Dec 2026 the
    // plans' tickets' edge and the dashed line inside it
    const edges = (el) => {
      const style = getComputedStyle(el);
      const inner = getComputedStyle(el, '::before');
      return { border: style.borderTopWidth, shadow: style.boxShadow, inner: inner.borderTopStyle, inset: inner.top };
    };
    const offerEdges = await page.locator('[data-founding-offer]').evaluate(edges);
    const cardEdges = await first.evaluate(edges);
    expect(offerEdges).toEqual(cardEdges);
    expect(offerEdges.inner).toBe('dashed');
    await expect(business.locator('[data-founding-price="REGULAR"]')).toBeVisible();
    // The yearly price first, as a month (19 Dec 2026, the user's wish), then the monthly one
    await expect(business.locator('[data-ticket-per-month]')).toContainText('£3.00');
    await expect(business.locator('[data-ticket-yearly]')).toHaveText('Billed £35.99 a year: about four months free');
    await expect(business.locator('[data-ticket-monthly]')).toHaveText('or £4.49 paid monthly');
    await expect(first.locator('[data-ticket-per-month]')).toContainText('£4.00');
    await expect(first.locator('[data-ticket-yearly]')).toHaveText('Billed £47.99 a year: about four months free');
    await expect(first.locator('[data-ticket-monthly]')).toHaveText('or £5.99 paid monthly');
    await expect(page.getByRole('article', { name: 'Economy' }).locator('[data-founding-price]')).toHaveCount(0);

    // The trial takes the last place, and ends in the founding price
    await business.getByRole('button', { name: 'Try free for 30 days' }).click();
    await expect(page).toHaveURL(/\/account\?billing=trial$/);
    const card = planCard(page);
    await expect(card.locator('[data-trial="REGULAR"]')).toHaveText(/^Free trial: 30 days left, until /);
    await expect(card.getByText(/^Free until .+\. Your first payment, £4\.49 a month, is then, unless you cancel before\.$/)).toBeVisible();
    await expect(card.locator('[data-founding-member="TRIAL"]')).toHaveText(
      'Founding member: your first payment is at the founding members’ price, and you keep it for as long as you keep paying.',
    );

    // None left: the usual prices, as the page was before the offer
    await page.goto('/pricing');
    await expect(page.locator('[data-current-plan] h3')).toHaveText('Business');
    await expect(business.locator('[data-ticket-per-month]')).toContainText('£4.00');
    await expect(business.locator('[data-ticket-yearly]')).toHaveText('Billed £47.99 a year: about four months free');
    await expect(business.locator('[data-ticket-monthly]')).toHaveText('or £5.99 paid monthly');
    await expect(first.locator('[data-ticket-per-month]')).toContainText('£5.34');
    await expect(first.locator('[data-ticket-yearly]')).toHaveText('Billed £63.99 a year: about four months free');
    await expect(first.locator('[data-ticket-monthly]')).toHaveText('or £7.99 paid monthly');
    await expect(page.locator('[data-founding-offer]')).toHaveCount(0);
    await expect(page.locator('[data-founding-price]')).toHaveCount(0);
  });

  test('a Checkout makes a founding member, who keeps the price on a change of plan with none left', async ({ page }) => {
    await onEconomy(page);
    await page.goto('/account');
    const card = planCard(page);
    await expect(card.locator('[data-founding-offer]')).toContainText('Founding members’ price: 1 of 250 places left.');
    // Yearly first, as a month; then monthly
    await expect(card.locator('[data-founding-price="REGULAR"]')).toHaveText('£4.00 £3.00 a month, paid yearly (£35.99 a year, usually £47.99), the founding members’ price');
    await card.getByText('Monthly', { exact: true }).click();
    await expect(card.locator('[data-founding-price="REGULAR"]')).toHaveText('£5.99 £4.49 a month (usually £5.99), the founding members’ price');

    await card.getByRole('button', { name: 'Upgrade to Business' }).click();
    await expect(page).toHaveURL(/\/account\?billing=success$/);
    await expect(planCard(page).getByText('Paid monthly, £4.49 a month')).toBeVisible();
    await expect(planCard(page).locator('[data-founding-member="MEMBER"]')).toHaveText(
      /^Founding member since \d{1,2} \w{3} \d{4}\. You keep your price for as long as you keep paying\.$/,
    );

    // Every place gone now, but a member's price carries on to First Class
    await expect(planCard(page).locator('[data-founding-offer="member"]')).toBeVisible();
    await expect(planCard(page).locator('[data-founding-price="PREMIUM"]')).toContainText('£5.99 a month');
    await planCard(page).getByRole('button', { name: 'Upgrade to First Class' }).click();
    // A paying member's upgrade asks first, at the founding price (28 Dec 2026)
    const asked = page.getByRole('dialog', { name: 'Upgrade to First Class?' });
    await expect(asked).toContainText('You’re on First Class from now, £5.99 a month.');
    await asked.getByRole('button', { name: 'Upgrade to First Class' }).click();
    await expect(planCard(page).getByText('Paid monthly, £5.99 a month')).toBeVisible();
    await expect(planCard(page).locator('[data-founding-member="MEMBER"]')).toBeVisible();

    // The Pricing page is everyone's: no places left there
    await page.goto('/pricing');
    await expect(page.locator('[data-founding-offer]')).toHaveCount(0);
    await expect(page.getByRole('article', { name: 'First Class' }).locator('[data-ticket-monthly]')).toHaveText('or £7.99 paid monthly');
  });
});
