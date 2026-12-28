import { test, expect, MOCK_STORE_KEY, makeJpeg, mapReady, openMap, openUploader } from './fixtures.js';

// Free trials and the upgrade dialog (docs/API.md "Free trials", "Map limits"; 7 Dec 2026, the
// user's wishes: "Try Business" and "Try First Class" for 30 days, a trial taking a card and
// charged when it ends unless cancelled, and one dialog wherever a plan's limit is hit). Mock
// mode: the seeded test user pays monthly for Business; taking the subscription out of the
// store puts them on Economy. Mock mode's Checkout takes the card at once and comes back to
// the account page (`?billing=trial`).

const planCard = (page) => page.getByRole('region', { name: 'Your plan' });
const fileInput = (panel) => panel.getByLabel(/choose photos/i);
const countryChoice = (panel) => panel.getByRole('combobox', { name: 'Country for photos with no location' });
const trialNote = (page) => page.getByRole('region', { name: 'Your free trial' });

/** Change the saved demo data, then load the page again so mock mode reads it. */
async function editStore(page, edit, arg) {
  await page.evaluate(
    ({ key, source, value }) => {
      const db = JSON.parse(localStorage.getItem(key));
      new Function('db', 'value', source)(db, value);
      localStorage.setItem(key, JSON.stringify(db));
    },
    { key: MOCK_STORE_KEY, source: `(${edit.toString()})(db, value);`, value: arg },
  );
  await page.reload();
}

/** `count` more photos of `countryCode` on `mapId` (copies of a seeded one), and Economy if asked. */
async function addPhotos(page, { mapId = 'map-home', countryCode = 'FR', count = 30, economy = false } = {}) {
  await editStore(
    page,
    (db, { mapId: map, countryCode: code, count: n, economy: free }) => {
      if (free) db.subscriptions = db.subscriptions.filter((s) => s.userId !== 'mock-user');
      const model = db.photos.find((p) => p.id === 'photo-eiffel');
      const owner = db.maps.find((m) => m.id === map).ownerId;
      for (let i = 0; i < n; i++) {
        db.photos.push({ ...model, id: `photo-full-${i}`, mapId: map, uploaderId: owner, tripId: null, countryCode: code, caption: `Full ${i + 1}`, countryPosition: 1000 + i });
      }
    },
    { mapId, countryCode, count, economy },
  );
}

test.describe('The upgrade dialog and free trials', () => {
  test('Economy at France’s 30 photos: the dialog offers both plans, and a Business trial makes room for another', async ({ page }) => {
    await openMap(page);
    await addPhotos(page, { economy: true });
    await mapReady(page);
    const panel = await openUploader(page);
    await countryChoice(panel).selectOption({ label: 'France' });
    await expect(panel.getByText(/^\d+ of 30 photos of France on this map\.$/)).toBeVisible();
    await expect(fileInput(panel)).toBeDisabled();

    await panel.getByRole('button', { name: 'Make room for more' }).click();
    const dialog = page.getByRole('dialog', { name: 'France is full' });
    await expect(dialog.getByText(/^\d+ of 30 photos of France on this map\.$/)).toBeVisible();
    await expect(dialog.locator('[data-upgrade-plan]')).toHaveCount(2);
    await expect(dialog.locator('[data-upgrade-plan="REGULAR"]')).toContainText('200 photos of each country');
    // Yearly first, as a month (19 Dec 2026, the user's wish); this trial is monthly
    await expect(dialog.locator('[data-upgrade-plan="REGULAR"]')).toContainText('£4.00 a month, paid yearly (£47.99 a year)');
    await dialog.getByText('Monthly', { exact: true }).click();
    await expect(dialog.locator('[data-upgrade-plan="REGULAR"]')).toContainText('£5.99 a month');
    await expect(dialog.locator('[data-upgrade-plan="PREMIUM"]')).toContainText('1,000 photos of each country');
    await expect(dialog.getByRole('button', { name: 'Choose Business' })).toBeVisible();
    await expect(dialog.getByText(/charged to your card when they end unless you cancel first/)).toBeVisible();

    // Stripe's Checkout takes the card, then back to the account page
    await dialog.getByRole('button', { name: 'Try Business free' }).click();
    await expect(page).toHaveURL(/\/account\?billing=trial$/);
    await expect(page.getByText(/^Your free trial has started: nothing is charged until it ends/)).toBeVisible();
    const card = planCard(page);
    await expect(card.locator('[data-trial="REGULAR"]')).toHaveText(/^Free trial: 30 days left, until /);
    await expect(card.getByText(/^Free until .+\. Your first payment, £5\.99 a month, is then, unless you cancel before\.$/)).toBeVisible();
    await expect(card.getByRole('button', { name: /^Try / })).toHaveCount(0);

    // The map is on Business: France has room, and a 31st photo goes in
    await openMap(page);
    const again = await openUploader(page);
    await countryChoice(again).selectOption({ label: 'France' });
    await expect(again.getByText(/^\d+ of 200 photos of France on this map\.$/)).toBeVisible();
    await fileInput(again).setInputFiles(await makeJpeg(page, { name: 'thirty-first.jpg' }));
    await expect(again.getByRole('listitem').filter({ hasText: 'thirty-first.jpg' })).toContainText('Added');
    await again.getByRole('button', { name: 'Close Add photos' }).click();

    // The trial's note, first in the map's notes: the first payment, and the account page's plan
    await expect(trialNote(page)).toContainText('Business trial: 30 days left');
    await expect(trialNote(page)).toContainText(/Then £5\.99 a month from /);
    await expect(trialNote(page).getByRole('link', { name: 'Your plan' })).toHaveAttribute('href', '/account#account-plan-heading');
    // Closed, it stays away for the day
    await trialNote(page).getByRole('button', { name: 'Close: your free trial' }).click();
    await expect(trialNote(page)).toHaveCount(0);
    await page.reload();
    await mapReady(page);
    await expect(trialNote(page)).toHaveCount(0);
  });

  // 28 Dec 2026, the user: "dont offer them first class free just tell them about upgrades. once
  // they purchase an account they cant have another offer"
  test('a paying Business member is offered no trial, just the upgrade, which asks first', async ({ page }) => {
    await page.goto('/account');
    const card = planCard(page);
    await expect(card.getByRole('button', { name: 'Upgrade to First Class' })).toBeVisible();
    await expect(card.getByRole('button', { name: /^Try / })).toHaveCount(0);
    await card.getByRole('button', { name: 'Upgrade to First Class' }).click();
    const asked = page.getByRole('dialog', { name: 'Upgrade to First Class?' });
    await expect(asked).toContainText('You’re on First Class from now, £7.99 a month. Stripe charges the difference today, for the time left until');
    await asked.getByRole('button', { name: 'Keep Business' }).click();
    await expect(asked).toHaveCount(0);
    await expect(card.getByText('Paid monthly, £5.99 a month')).toBeVisible();
  });

  test('an Economy member paying for an extra map alone may try First Class from the account page, and the map takes videos', async ({ page }) => {
    // The store is saved once mock mode has started on a page
    await openMap(page);
    await editStore(page, (db) => {
      const sub = db.subscriptions.find((s) => s.userId === 'mock-user');
      Object.assign(sub, { plan: 'FREE', extraMaps: 1 });
    });
    await page.goto('/account');
    const card = planCard(page);
    await expect(card.getByRole('button', { name: 'Try First Class free' })).toBeVisible();
    await expect(card.getByRole('button', { name: 'Try Business free' })).toBeVisible();
    // An upgrade is made at once on the card kept for the extra map, so it asks first
    await card.getByRole('button', { name: 'Upgrade to Business' }).click();
    const upgrade = page.getByRole('dialog', { name: 'Upgrade to Business?' });
    await expect(upgrade).toContainText('You’re on Business from now');
    await upgrade.getByRole('button', { name: 'Keep Economy' }).click();
    await expect(upgrade).toHaveCount(0);

    // The subscription moves to First Class at once, free for 30 days: no Checkout
    await card.getByRole('button', { name: 'Try First Class free' }).click();
    await expect(card.getByRole('status').filter({ hasText: /^First Class is yours free until .+\. Then £7\.99 a month, unless you change plan or cancel before then\.$/ })).toBeVisible();
    await expect(page).toHaveURL(/\/account$/);
    await expect(card.locator('[data-trial="PREMIUM"]')).toHaveText(/^Free trial: 30 days left, until /);
    await expect(card.getByText(/^Free until .+\. Your first payment, £7\.99 a month, is then, unless you cancel before\.$/)).toBeVisible();
    // Business instead is a change of plan, which ends the trial
    await expect(card.getByRole('button', { name: 'Change to Business' })).toBeVisible();
    await expect(card.getByRole('button', { name: /^Try / })).toHaveCount(0);

    // The main map is on the account's plan: First Class, with videos
    await openMap(page);
    await expect(trialNote(page)).toContainText('First Class trial: 30 days left');
    const panel = await openUploader(page);
    await expect(panel.getByText('Choose photos or videos')).toBeVisible();
    await expect(panel.getByRole('button', { name: 'Add videos with First Class' })).toHaveCount(0);
  });

  test('the pricing page offers each plan free for 30 days: once signed up, then by its button', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    await editStore(page, (db) => {
      db.subscriptions = db.subscriptions.filter((s) => s.userId !== 'mock-user');
    });
    await page.goto('/pricing');
    const business = page.getByRole('article', { name: 'Business' });
    const first = page.getByRole('article', { name: 'First Class' });
    await expect(business.getByRole('button', { name: 'Try free for 30 days' })).toBeVisible();
    await expect(first.getByRole('button', { name: 'Try free for 30 days' })).toBeVisible();
    await expect(page.getByRole('article', { name: 'Economy' }).getByRole('button', { name: 'Try free for 30 days' })).toHaveCount(0);

    await business.getByRole('button', { name: 'Try free for 30 days' }).click();
    await expect(page).toHaveURL(/\/account\?billing=trial$/);
    await expect(planCard(page).locator('[data-trial="REGULAR"]')).toHaveText(/^Free trial: 30 days left, until /);

    // Back on the pricing page: Business is the plan now, and nothing more to try while the
    // trial runs (free days never follow free days)
    await page.goto('/pricing');
    await expect(page.locator('[data-current-plan] h3')).toHaveText('Business');
    await expect(page.getByRole('button', { name: 'Try free for 30 days' })).toHaveCount(0);
  });

  test('an editor on someone else’s map is told the plan is the owner’s, and offered nothing to buy', async ({ page }) => {
    await openMap(page);
    // The test user an editor of Sam's map (Economy), with Thailand full there
    await editStore(page, (db) => {
      db.mapMembers.find((m) => m.mapId === 'map-sam' && m.userId === 'mock-user').role = 'EDITOR';
    });
    await addPhotos(page, { mapId: 'map-sam', countryCode: 'TH' });
    await openMap(page, '/maps/map-sam');
    const panel = await openUploader(page);
    await countryChoice(panel).selectOption({ label: 'Thailand' });
    await panel.getByRole('button', { name: 'How to add more' }).click();
    const dialog = page.getByRole('dialog', { name: 'Thailand is full' });
    await expect(dialog.getByText(/^A map’s plan is its owner’s\. Ask Sam.*, the map’s owner, if they’d like to upgrade it\.$/)).toBeVisible();
    await expect(dialog.locator('[data-upgrade-plan]')).toHaveCount(0);
    await expect(dialog.getByRole('button', { name: /^Try / })).toHaveCount(0);
    await dialog.getByRole('link', { name: 'Compare the plans' }).click();
    await expect(page).toHaveURL(/\/pricing$/);
  });
});
