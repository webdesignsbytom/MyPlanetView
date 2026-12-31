import { test, expect, MOCK_STORE_KEY, mapReady, openMap } from './fixtures.js';

// Special offers for free members (HISTORY.md job 22; docs/API.md "Special offers"): an offer sent by
// email (none are sent in mock mode, so it's put in the saved demo data) prices every paid plan at
// 25% off for as long as they keep it, until its last day, on the account page, in the upgrade
// dialog and on the Pricing page, with a note on the map. Taking it is a Checkout, which mock mode
// applies at once; the account page then says what they pay. The founding places are all taken
// here (the fixtures' `foundingTaken`, 500 by default), as offers only go once they are.

const planCard = (page) => page.getByRole('region', { name: 'Your plan' });
const dealNote = (page) => page.getByRole('region', { name: 'Your special offer' });

/** The test user on Economy with an offer running for five more days. -> its last day's words */
async function withOffer(page) {
  await openMap(page);
  return page.evaluate((key) => {
    const db = JSON.parse(localStorage.getItem(key));
    db.subscriptions = db.subscriptions.filter((s) => s.userId !== 'mock-user');
    const day = 24 * 60 * 60 * 1000;
    const start = new Date();
    const sentAt = new Date(Date.UTC(start.getUTCFullYear(), start.getUTCMonth(), start.getUTCDate()) - 2 * day);
    const endsAt = new Date(sentAt.getTime() + 7 * day);
    db.dealOffers = [{ id: 'deal-e2e', userId: 'mock-user', percentOff: 25, sentAt: sentAt.toISOString(), endsAt: endsAt.toISOString(), takenAt: null, plan: null }];
    localStorage.setItem(key, JSON.stringify(db));
    return new Date(endsAt.getTime() - 1).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' });
  }, MOCK_STORE_KEY);
}

test('an offer running shows on the map and the Pricing page, and a Checkout takes it', { tag: '@phone' }, async ({ page }) => {
  const lastDay = await withOffer(page);

  // The map's note: what it is, its last day, and the way to it
  await page.reload();
  await mapReady(page);
  await expect(dealNote(page)).toContainText('25% off, just for you');
  await expect(dealNote(page)).toContainText(`Business or First Class, for as long as you keep it. Until ${lastDay}.`);
  await expect(dealNote(page).getByRole('link', { name: 'See my offer' })).toHaveAttribute('href', '/account#account-plan-heading');

  // The Pricing page, signed in: every paid plan at it
  await page.goto('/pricing');
  await expect(page.locator('[data-deal-offer="25"]')).toContainText(`Until ${lastDay}.`);
  await expect(page.getByRole('article', { name: 'Business' })).toContainText('£4.49');
  await expect(page.getByRole('article', { name: 'First Class' })).toContainText('£5.99');
  await expect(page.locator('[data-deal-price]')).toHaveCount(2);

  // The account page: each plan at it, the usual one struck through; Checkout takes it
  await page.goto('/account');
  const card = planCard(page);
  await expect(card.locator('[data-deal-offer="25"]')).toHaveText(
    `Your special offer: 25% off Business or First Class, for as long as you keep it. Until ${lastDay}.`,
  );
  // Yearly first, as a month (19 Dec 2026, the user's wish); then monthly
  await expect(card.locator('[data-deal-price="REGULAR"]')).toHaveText('£4.00 £3.00 a month, paid yearly (£35.99 a year, usually £47.99), for as long as you keep it');
  await card.getByText('Monthly', { exact: true }).click();
  await expect(card.locator('[data-deal-price="REGULAR"]')).toHaveText('£5.99 £4.49 a month (usually £5.99), for as long as you keep it');
  await card.getByRole('button', { name: 'Upgrade to Business' }).click();
  await expect(page).toHaveURL(/\/account\?billing=success$/);
  await expect(planCard(page).getByText('Paid monthly, £4.49 a month')).toBeVisible();
  await expect(planCard(page).locator('[data-deal-kept="25"]')).toHaveText('Special offer: 25% off your plan, for as long as you keep paying.');
  await expect(planCard(page).locator('[data-deal-offer]')).toHaveCount(0);

  // Taken: no note on the map any more
  await openMap(page);
  await expect(dealNote(page)).toHaveCount(0);
});

// 31 Dec 2026, the bug hunt: a trial that took an offer said the usual price would follow it
test('a free trial started while it runs ends in the offer’s price, as the trial’s words say', async ({ page }) => {
  await withOffer(page);
  await page.goto('/account');
  const card = planCard(page);
  await card.getByText('Monthly', { exact: true }).click();
  await card.getByRole('button', { name: 'Try Business free' }).click();
  await expect(page).toHaveURL(/\/account\?billing=trial$/);
  await expect(planCard(page).getByText(/^Free until .+\. Your first payment, £4\.49 a month, is then, unless you cancel before\.$/)).toBeVisible();

  // The map's note of the trial gives the same price
  await openMap(page);
  await expect(page.getByRole('region', { name: 'Your free trial' })).toContainText(/Then £4\.49 a month from .+, your special offer’s price\./);
});

test('closed, the map’s note stays away for the day', async ({ page }) => {
  await withOffer(page);
  await page.reload();
  await mapReady(page);
  await dealNote(page).getByRole('button', { name: 'Close: your special offer' }).click();
  await expect(dealNote(page)).toHaveCount(0);
  await page.reload();
  await mapReady(page);
  await expect(dealNote(page)).toHaveCount(0);
});
