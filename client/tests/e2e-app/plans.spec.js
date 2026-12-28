import { test, expect, HOME_MAP, MOCK_STORE_KEY, expectMapOpen, makeJpeg, mapReady, openMap, openSettings, openShareRow, openSwitcher, openTool, openUploader, pressTool } from './fixtures.js';

// Paid plans (docs/API.md, "Plans and billing", "Map limits", "Transferring a map",
// "Leaving") against mock mode, where Checkout applies at once and comes back to
// /account?billing=success. The seeded test user pays monthly for Business with one extra
// map, and owns one map, so one more fits; the mock badge's Plan and Extra maps change that.

const planCard = (page) => page.getByRole('region', { name: 'Your plan' });

/** A mock badge dropdown (Plan, Extra maps paid): choosing reloads the page. */
async function chooseInBadge(page, name, label) {
  const badge = page.getByRole('complementary', { name: 'Mock mode' });
  await badge.getByRole('button', { name: 'Mock mode' }).click();
  await badge.getByRole('combobox', { name }).selectOption({ label });
  await page.waitForLoadState();
  await expect(badge.getByRole('combobox', { name })).toHaveCount(0);
  // On a map, the reloaded map's own wait (past the suite's 10 s on a busy machine: 19 Dec 2026)
  if (/^\/maps?(\/|$)/.test(new URL(page.url()).pathname)) await mapReady(page);
}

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

/** A new map from the switcher; resolves once its page is open. */
async function newMap(page, currentName, name) {
  await expectMapOpen(page, currentName);
  const switcher = await openSwitcher(page);
  await switcher.getByRole('button', { name: 'New map' }).click();
  await switcher.getByText('Just me', { exact: true }).click();
  await switcher.getByRole('textbox', { name: 'Map name' }).fill(name);
  await switcher.getByRole('button', { name: 'Create map' }).click();
  return switcher;
}

test.describe('Plans', () => {
  test('the pricing page shows the three plans, their prices and the extra maps', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/pricing');
    await expect(page.getByRole('heading', { level: 1, name: 'Choose your travel plan' })).toBeVisible();
    for (const name of ['Economy', 'Business', 'First Class']) {
      await expect(page.getByRole('heading', { level: 3, name, exact: true })).toBeVisible();
    }
    const business = page.getByRole('article', { name: 'Business' });
    await expect(business).toContainText('£5.99');
    // The yearly price first, as a month (19 Dec 2026, the user's wish)
    await expect(business.locator('[data-ticket-per-month]')).toContainText('£4.00');
    await expect(business).toContainText('Billed £47.99 a year: about four months free');
    await expect(business).toContainText('or £5.99 paid monthly');
    await expect(business).toContainText('200 photos of each country, on each map');
    await expect(page.getByRole('article', { name: 'First Class' })).toContainText('£7.99');
    // Each paid plan's list starts with "Ad free" (29 Nov 2026, the user's wish)
    for (const name of ['Business', 'First Class']) {
      await expect(page.getByRole('article', { name }).getByRole('listitem').first()).toHaveText('Ad free');
    }
    await expect(page.getByRole('article', { name: 'Economy' }).getByText('Ad free', { exact: true })).toHaveCount(0);
    // Signed in, the account's own plan says so (the test user pays for Business)
    await expect(business.getByRole('link', { name: 'Your plan' })).toBeVisible();
    await expect(page.getByRole('article', { name: 'Economy' }).getByRole('link', { name: 'Move to Economy' })).toBeVisible();
    await expect(page.getByRole('article', { name: 'First Class' }).getByRole('link', { name: 'Choose First Class' })).toBeVisible();
    await expect(page.getByText('Business and First Class members never see ad cards on a map.')).toBeVisible();
    await expect(page.getByRole('region', { name: 'Create extra maps' })).toContainText('£3.99 a month');
    await expect(page.getByRole('region', { name: 'What every plan includes' })).toBeVisible();
    // In the footer's Explore links
    await expect(page.getByRole('contentinfo').getByRole('link', { name: 'Pricing' })).toBeVisible();
  });

  // 21 Dec 2026, the user's report: "Move to Business" opened the account page at its top, and on a
  // First Class for life account it led nowhere
  test('a plan’s button opens the account page at its plan card; a plan given as a membership has no “Move to”', async ({ page }) => {
    await page.goto('/pricing');
    await page.getByRole('article', { name: 'Economy' }).getByRole('link', { name: 'Move to Economy' }).click();
    await expect(page).toHaveURL(/\/account#account-plan-heading$/);
    await expect(page.getByRole('heading', { name: 'Your plan', exact: true })).toBeInViewport();

    await chooseInBadge(page, 'Plan', 'First Class, free');
    await page.goto('/pricing');
    const firstClass = page.getByRole('article', { name: 'First Class' });
    await expect(firstClass.getByRole('link', { name: 'Your plan' })).toHaveAttribute('href', '/account#account-plan-heading');
    for (const name of ['Economy', 'Business']) {
      await expect(page.getByRole('article', { name }).getByRole('link')).toHaveCount(0);
      await expect(page.getByRole('article', { name }).locator('[data-ticket-stub] [data-barcode]')).toBeVisible();
    }
  });

  test('the account page shows the plan, upgrades it, and adds an extra map', async ({ page }) => {
    await page.goto('/account');
    const card = planCard(page);
    await expect(card.getByText('Business', { exact: true })).toBeVisible();
    await expect(card.getByText('Paid monthly, £5.99 a month')).toBeVisible();
    await expect(card.getByText(/^Renews on /)).toBeVisible();
    await expect(card).toContainText('You own 1 map. Your 3 free maps are all on your plan. You pay for 1 extra map (0 in use), each one more map on your plan.');

    // An upgrade changes the subscription in place, once asked (28 Dec 2026, the user's wish)
    await card.getByRole('button', { name: 'Upgrade to First Class' }).click();
    const asked = page.getByRole('dialog', { name: 'Upgrade to First Class?' });
    await expect(asked).toContainText('You’re on First Class from now, £7.99 a month. Stripe charges the difference today, for the time left until');
    await asked.getByRole('button', { name: 'Upgrade to First Class' }).click();
    await expect(card.getByRole('status').filter({ hasText: 'Done: you’re on First Class, paid monthly.' })).toBeVisible();
    await expect(card.getByText('First Class', { exact: true }).first()).toBeVisible();
    await expect(card.getByText('Paid monthly, £7.99 a month')).toBeVisible();

    // An extra map on First Class costs more, and goes on the same payment
    await expect(card.getByText(/^£3\.99 a month, on your monthly payment/)).toBeVisible();
    await card.getByRole('button', { name: 'Add an extra map' }).click();
    await expect(card.getByRole('status').filter({ hasText: 'Done: you pay for 2 extra maps.' })).toBeVisible();

    // Stripe's billing page is the account page in mock mode, back on the plan (28 Dec 2026: it came
    // back at the page's top)
    await card.getByRole('button', { name: 'Manage billing' }).click();
    await expect(page).toHaveURL(/\/account\?billing=portal$/);
    await expect(planCard(page).getByRole('heading', { name: 'Your plan' })).toBeInViewport();
  });

  // 21 Dec 2026, the user's wish: "give this section for upgrading our ticket style"
  test('each plan to move to is a ticket: its fare class, its rows, and a stub with its buttons', async ({ page }) => {
    await page.goto('/account');
    const card = planCard(page);
    await card.locator('[data-interval-choice="YEAR"]').click();
    const tickets = card.locator('li[data-plan-choice]');
    // Business yearly, First Class, and Economy last (24 Dec 2026)
    await expect(tickets).toHaveCount(3);
    await expect(tickets.last()).toHaveAttribute('data-plan-choice', 'FREE');
    const business = card.locator('li[data-plan-choice="REGULAR"]');
    await expect(business.locator('[data-plan-ticket-label]')).toHaveText('Boarding passFare class J');
    await expect(business.locator('[data-ticket-stamp="J"]')).toBeVisible();
    // The Pricing page's tickets' rows
    await expect(business.locator('dl[data-plan-fields] dt')).toHaveText(['Photos per country', 'Photos kept as', 'Videos per country']);
    await expect(business.locator('dl[data-plan-fields] dd')).toHaveText(['200', 'Originals', 'None']);
    const stub = business.locator('[data-plan-stub]');
    await expect(stub.getByRole('button', { name: 'Pay yearly instead' })).toBeVisible();
    await expect(stub.locator('[data-barcode]')).toBeVisible();
    // Side by side, their tear lines level; a paying member is offered no trial, so First Class's
    // stub has the upgrade alone (28 Dec 2026)
    await expect(card.locator('li[data-plan-choice="PREMIUM"] [data-plan-stub] button')).toHaveCount(1);
    const tops = await tickets.evaluateAll((items) => items.map((item) => Math.round(item.querySelector('[data-plan-stub]').getBoundingClientRect().top)));
    expect(tops[0]).toBe(tops[1]);
  });

  // 24 Dec 2026, the user's wishes: "a card for both options of other tiers", and "an are you sure
  // modal" before a downgrade with what happens to content over the lower plan's limits
  test('a paying member can move down: each lower plan asks first and says what happens over its limits', async ({ page }) => {
    await page.goto('/account');
    await chooseInBadge(page, 'Plan', 'First Class');
    const card = planCard(page);
    await expect(card.locator('li[data-plan-choice]')).toHaveCount(2);

    // Business asks first; keeping First Class changes nothing
    await card.getByRole('button', { name: 'Change to Business' }).click();
    const business = page.getByRole('dialog', { name: 'Change to Business?' });
    await expect(business).toContainText('You’re on Business from now, and Stripe takes the time left on First Class off your next payment. Nothing is deleted.');
    await expect(business.locator('[data-downgrade-limits] li')).toHaveCount(4);
    await expect(business).toContainText('A country with more than 200 photos on a map keeps them all, but takes no new ones until it has fewer than 200.');
    await business.getByRole('button', { name: 'Keep First Class' }).click();
    await expect(business).toBeHidden();
    await expect(card.getByRole('status').filter({ hasText: /^Done:/ })).toHaveCount(0);

    // With an extra map paid for, Economy is at once and the extra map carries on
    await card.getByRole('button', { name: 'Change to Economy' }).click();
    const atOnce = page.getByRole('dialog', { name: 'Change to Economy?' });
    await expect(atOnce).toContainText('You’re on Economy from now');
    await expect(atOnce).toContainText('Your extra maps carry on.');
    await atOnce.getByRole('button', { name: 'Change to Economy' }).click();
    await expect(card.getByRole('status').filter({ hasText: 'Done: you’re on Economy, and your extra maps carry on.' })).toBeVisible();
    await expect(card.locator('li[data-plan-choice="FREE"]')).toHaveCount(0);

    // Without, Stripe's page cancels First Class at the end of the time paid for (the account
    // page itself in mock mode)
    await chooseInBadge(page, 'Plan', 'First Class');
    await chooseInBadge(page, 'Extra maps paid', '0');
    await expect(card.locator('li[data-plan-choice="FREE"] [data-plan-fare]')).toHaveText(/^Free, from .+, when the time you’ve paid for ends\.$/);
    await card.getByRole('button', { name: 'Change to Economy' }).click();
    const cancel = page.getByRole('dialog', { name: 'Change to Economy?' });
    await expect(cancel).toContainText(/Stripe’s page opens to cancel First Class\. You keep it until .+, the end of the time you’ve paid for, and then you’re on Economy\./);
    await expect(cancel).toContainText('The full-size originals you’ve uploaded stay; new photos are kept as print copies, good up to A4.');
    await cancel.getByRole('button', { name: 'Change to Economy' }).click();
    await expect(planCard(page).getByText(/^Cancelled: it stops on /)).toBeVisible();
    await expect(planCard(page).locator('li[data-plan-choice="FREE"]')).toHaveCount(0);
  });

  test('on Economy, an upgrade goes through Checkout and comes back to the account page', async ({ page }) => {
    await page.goto('/account');
    await chooseInBadge(page, 'Plan', 'Economy');
    await chooseInBadge(page, 'Extra maps paid', '0');
    const card = planCard(page);
    await expect(card.getByText('Free', { exact: true })).toBeVisible();

    await card.getByText('Yearly', { exact: true }).click();
    await card.getByRole('button', { name: 'Upgrade to Business' }).click();
    await expect(page).toHaveURL(/\/account\?billing=success$/);
    // The page opens on the plan, already recorded (POST /billing/sync), not at its top
    await expect(page.locator('#account-plan-heading')).toBeInViewport();
    await expect(page.locator('#account-profile-heading')).not.toBeInViewport();
    await expect(planCard(page).getByText('Thank you: checkout went through, and it’s all in place below.')).toBeVisible();
    await expect(planCard(page).getByText('Paid yearly, £47.99 a year')).toBeVisible();
  });

  // 28 Dec 2026 (docs/API.md "Refunds"): the first payment back in its 14 days, asked first
  test('in the 14 days after the first payment, “Cancel and refund” gives it back and moves to Economy', async ({ page }) => {
    await page.goto('/account');
    await chooseInBadge(page, 'Plan', 'Economy');
    await chooseInBadge(page, 'Extra maps paid', '0');
    await expect(planCard(page).getByRole('button', { name: 'Cancel and refund' })).toHaveCount(0);
    await planCard(page).getByRole('button', { name: 'Upgrade to Business' }).click();
    await expect(page).toHaveURL(/\/account\?billing=success$/);

    const card = planCard(page);
    await expect(card.getByText(/^Until .+, you can have your first payment back in full\./)).toBeVisible();
    await card.getByRole('button', { name: 'Cancel and refund' }).click();
    const dialog = page.getByRole('dialog');
    await expect(dialog.getByText(/^Your plan ends now and you move to Economy\./)).toBeVisible();
    await dialog.getByRole('button', { name: 'Cancel and refund' }).click();
    await expect(card.getByText(/^Done: £\d+\.\d\d is on its way back to your card, and you’re on Economy\./)).toBeVisible();
    await expect(card.getByRole('button', { name: 'Cancel and refund' })).toHaveCount(0);
    await expect(card.getByText('Free', { exact: true })).toBeVisible();
  });

  test('a map beyond the free and paid ones asks to pay for an extra map, then is made', async ({ page }) => {
    // Five map loads in one test: 60 s ran out under load (26 Dec 2026)
    test.slow();
    await openMap(page);
    // Two free maps, and the seed's extra map makes room for one more
    await newMap(page, HOME_MAP, 'Road trips');
    await newMap(page, 'Road trips', 'Weekends');
    await newMap(page, 'Weekends', 'City breaks');
    await expectMapOpen(page, 'City breaks');

    // The next is refused (402): the dialog offers the plan's price, then makes it
    const switcher = await newMap(page, 'City breaks', 'Family');
    const dialog = page.getByRole('dialog', { name: 'Pay for another map' });
    // The refusal is the same wait as a map being made (expectMapOpen's)
    await expect(dialog.getByText('An extra map is £2.99 a month or £29.00 a year.')).toBeVisible({ timeout: 30_000 });
    await dialog.getByRole('button', { name: 'Pay £2.99 a month' }).click();
    await expect(dialog).toBeHidden();
    await expect(switcher).toBeHidden();
    await expectMapOpen(page, 'Family');
  });

  test('on Economy with no extra maps, a new map waits for Checkout and is made on the account page', async ({ page }) => {
    await openMap(page);
    await chooseInBadge(page, 'Plan', 'Economy');
    await chooseInBadge(page, 'Extra maps paid', '0');
    await expectMapOpen(page, HOME_MAP);

    // Two more are free; the fourth waits for Checkout
    await newMap(page, HOME_MAP, 'Weekends');
    await newMap(page, 'Weekends', 'City breaks');
    await newMap(page, 'City breaks', 'Girls’ trips');
    const dialog = page.getByRole('dialog', { name: 'Pay for another map' });
    await dialog.getByText('Yearly', { exact: true }).click();
    await dialog.getByRole('button', { name: 'Go to checkout' }).click();

    await expect(page).toHaveURL(/\/account\?billing=success$/);
    const card = planCard(page);
    await expect(card.getByText('Your new map “Girls’ trips” is ready.')).toBeVisible();
    await card.getByRole('link', { name: 'Open it' }).click();
    await expectMapOpen(page, 'Girls’ trips');
  });

  test('a map that isn’t paid for takes no photos, says why, and paying unlocks it', async ({ page }) => {
    await openMap(page);
    await newMap(page, HOME_MAP, 'Weekends');
    await newMap(page, 'Weekends', 'City breaks');
    await newMap(page, 'City breaks', 'Road trips');
    await expectMapOpen(page, 'Road trips');
    // No extra maps paid any more: the newest map is locked (the other two are free maps)
    await chooseInBadge(page, 'Extra maps paid', '0');

    const banner = page.getByRole('region', { name: 'This map isn’t paid for' });
    await expect(banner).toBeVisible();
    const upload = await openUploader(page);
    await expect(upload.getByText(/^This map isn’t paid for, so it can’t take new photos\./)).toBeVisible();
    await expect(upload.getByLabel(/choose photos/i)).toHaveCount(0);
    await upload.getByRole('button', { name: 'Close Add photos' }).click();

    await banner.getByRole('button', { name: 'Pay for this map' }).click();
    const dialog = page.getByRole('dialog', { name: 'Pay for this map' });
    await dialog.getByRole('button', { name: 'Pay £2.99 a month' }).click();
    await expect(banner).toHaveCount(0);
    const unlocked = await openUploader(page);
    await expect(unlocked.getByLabel(/choose photos/i)).toBeAttached();
  });

  // 19 Nov 2026: a new account from an invite to a First Class map gets the invite offer
  test('the invite offer shows half prices on the account page until it ends', async ({ page }) => {
    await page.goto('/account');
    await chooseInBadge(page, 'Plan', 'Economy');
    await chooseInBadge(page, 'Extra maps paid', '0');
    await editStore(page, (db, endsAt) => {
      const me = db.users.find((u) => u.email === 'test@myplanetview.local');
      Object.assign(me, { inviteOfferPlan: 'PREMIUM', inviteOfferEndsAt: endsAt, inviteOfferUsedAt: null, promoCodeId: null });
    }, new Date(Date.now() + 5 * 86400000).toISOString());
    const card = planCard(page);
    await expect(card.getByTestId('invite-offer')).toContainText('First Class or Business at half price for your first 3 months, or £11.99 off a year of First Class.');
    // Yearly comes first: the monthly half prices once monthly is chosen
    await card.getByText('Monthly', { exact: true }).click();
    await expect(card).toContainText('£3.99 a month for 3 months, then £7.99 a month');
    await expect(card).toContainText('£2.99 a month for 3 months, then £5.99 a month');
  });

  // 25 Dec 2026, the user's wish: every free map is on the account's plan, none on Economy
  test('a new map runs on the account’s plan straight away, as all its maps do', async ({ page }) => {
    await openMap(page);
    await newMap(page, HOME_MAP, 'Road trips');
    await newMap(page, 'Road trips', 'Weekends');
    await expectMapOpen(page, 'Weekends');

    // Settings' "Plan" (18 Dec 2026, the user's redesign of Settings)
    const { part } = await openSettings(page, 'Plan');
    const plan = part.getByRole('region', { name: 'This map’s plan' });
    await expect(plan).toContainText('“Weekends” runs on your Business plan, as all your maps do.');
    await expect(plan.getByRole('button')).toHaveCount(0);
    await expect(part).toContainText('Like all your maps, it travels on your Business plan.');
  });

  test('on Economy an upload keeps a print copy, not the original', async ({ page }) => {
    await openMap(page);
    await chooseInBadge(page, 'Plan', 'Economy');
    const upload = await openUploader(page);
    await expect(upload.getByText('Economy keeps a print-quality copy (good up to A4). Business keeps your full-size originals.')).toBeVisible();
    await upload.getByRole('combobox', { name: 'Country for photos with no location' }).selectOption({ label: 'Germany' });
    await expect(upload.getByText('0 of 30 photos of Germany on this map.')).toBeVisible();
    // The mock bucket and presign refuse an ORIGINAL on Economy, as the server does
    const file = await makeJpeg(page, { name: 'print.jpg' });
    await upload.getByLabel(/choose photos/i).setInputFiles(file);
    await expect(upload.getByRole('listitem').filter({ hasText: 'print.jpg' })).toContainText('Added');
    await expect(upload.getByText('1 of 30 photos of Germany on this map.')).toBeVisible();
    await upload.getByRole('button', { name: 'Close Add photos' }).click();

    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('germany');
    await list.getByRole('button', { name: 'Germany', exact: true }).click();
    await page.getByRole('dialog', { name: 'Germany' }).getByRole('button', { name: 'Open Photo' }).click();
    const viewer = page.getByRole('dialog', { name: 'Photo' });
    const download = viewer.getByRole('link', { name: 'Download print copy' });
    await expect(download).toBeVisible();
    await expect(viewer.getByRole('link', { name: 'Download original' })).toHaveCount(0);
    // The kept copy is the browser's JPEG
    const href = await download.getAttribute('href');
    expect(await page.evaluate((url) => fetch(url).then((r) => r.blob()).then((b) => b.type), href)).toBe('image/jpeg');
  });

  test('a full country stops the uploader, and a photo can’t be moved there', async ({ page }) => {
    await openMap(page);
    // France has 3 photos; 27 more fills it on Economy (30 per country), with no subscription
    await editStore(page, (db) => {
      const eiffel = db.photos.find((p) => p.id === 'photo-eiffel');
      for (let i = 0; i < 27; i++) {
        const copy = { ...eiffel, id: `photo-fill-${i}`, caption: `Paris ${i}` };
        delete copy.countryPosition;
        db.photos.push(copy);
      }
      db.subscriptions = [];
    });
    await expectMapOpen(page, HOME_MAP);

    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    await page.getByRole('dialog', { name: 'France' }).getByRole('button', { name: 'Add photos', exact: true }).click();
    const upload = page.getByRole('dialog', { name: 'Add photos: France' });
    await expect(upload.getByText('30 of 30 photos of France on this map.')).toBeVisible();
    await expect(upload.getByLabel(/choose photos/i)).toBeDisabled();
    // The upgrade dialog (7 Dec 2026): what the plans keep of each country
    await upload.getByRole('button', { name: 'Make room for more' }).click();
    const upgrade = page.getByRole('dialog', { name: 'France is full' });
    await expect(upgrade.getByText('30 of 30 photos of France on this map.')).toBeVisible();
    await expect(upgrade.locator('[data-upgrade-plan]')).toHaveCount(2);
    await upgrade.getByRole('button', { name: 'Not now' }).click();
    await expect(upgrade).toBeHidden();
    await upload.getByRole('button', { name: 'Close Add photos: France' }).click();

    // Moving a Dutch photo to France is refused with the cap's message
    const again = await openTool(page, 'Country list', 'Countries');
    await again.getByRole('searchbox', { name: 'Search countries' }).fill('netherlands');
    await again.getByRole('button', { name: 'Netherlands', exact: true }).click();
    await page.getByRole('dialog', { name: 'Netherlands' }).getByRole('button', { name: 'Open Canals at dusk' }).click();
    const viewer = page.getByRole('dialog', { name: 'Canals at dusk' });
    await viewer.getByRole('button', { name: 'Edit this photo' }).click();
    const edit = page.getByRole('dialog', { name: 'Edit this photo' });
    await edit.getByRole('combobox', { name: 'Country' }).selectOption({ label: 'France' });
    await edit.getByRole('button', { name: 'Save', exact: true }).click();
    // Refused: the edit dialog stays open, saying why
    await expect(edit.getByRole('alert')).toHaveText('30 of 30 photos of France on this map. Upgrade to add more.');
  });

  test('the owner makes an editor the owner and stays on as an editor', async ({ page }) => {
    await openMap(page);
    await pressTool(page, 'Share this map');
    const share = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
    await openShareRow(share, 'People with access');
    await expect(share.getByRole('region', { name: 'People with access' })).toBeVisible();

    // Escape closes the question only
    await share.getByRole('button', { name: 'Make Alex Morgan the owner' }).click();
    const confirm = page.getByRole('dialog', { name: 'Make Alex Morgan the owner?' });
    await expect(confirm.getByRole('checkbox', { name: 'Stay on the map as an editor' })).toBeChecked();
    await page.keyboard.press('Escape');
    await expect(confirm).toBeHidden();
    await expect(share).toBeVisible();

    await share.getByRole('button', { name: 'Make Alex Morgan the owner' }).click();
    await confirm.getByRole('button', { name: 'Make owner' }).click();
    await expect(share).toBeHidden();
    await expect(page).toHaveURL(/\/maps\/map-home$/);

    // The default map went with it, so the test user has a new one of their own; this one
    // is now Alex's, with the test user as its editor
    await expectMapOpen(page, HOME_MAP);
    const switcher = await openSwitcher(page);
    await expect(switcher.getByRole('link', { name: /^My map/ })).toBeVisible();
    await expect(switcher.getByRole('link', { name: /Editor, Alex Morgan’s map/ })).toBeVisible();
  });

  test('the editor cap shows as an error in the share dialog', async ({ page }) => {
    await openMap(page);
    // Alex and four more editors: five (co-owners never count)
    await editStore(page, (db) => {
      for (let i = 0; i < 4; i++) {
        db.mapMembers.push({ mapId: 'map-home', userId: `mock-extra-editor-${i}`, role: 'EDITOR', createdAt: new Date().toISOString() });
      }
    });
    await pressTool(page, 'Share this map');
    const share = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
    await openShareRow(share, 'People with access');
    await share.getByRole('combobox', { name: 'Role for Sam Rivers' }).selectOption('Editor');
    await expect(share.getByRole('alert')).toHaveText('A map can have up to 5 editors.');
    await expect(share.getByRole('combobox', { name: 'Role for Sam Rivers' })).toHaveValue('VIEWER');
  });

  test('deleting the account asks about each map and the photos left on other maps', async ({ page }) => {
    const saved = [];
    page.on('console', (msg) => {
      if (msg.text().startsWith('[mock] leaving plan saved')) saved.push(msg.text());
    });
    await page.goto('/account');
    const card = page.getByRole('region', { name: 'Delete account' });
    const map = card.getByRole('combobox', { name: `“${HOME_MAP}”` });
    // The default is the longest-standing editor, as the server's
    await expect(map).toHaveValue('mock-alex');
    await expect(map.getByRole('option')).toHaveText(['Give to Alex Morgan (editor)', 'Give to Sam Rivers (viewer)', 'Delete it']);
    const photos = card.getByRole('checkbox', { name: 'Leave my photos on maps shared with me' });
    await expect(photos).toBeChecked();

    await map.selectOption({ label: 'Delete it' });
    await photos.uncheck();
    await card.getByLabel('Your password').fill('12345678');
    await card.getByRole('button', { name: 'Delete my account' }).click();
    const confirm = page.getByRole('dialog', { name: 'Delete your account?' });
    await expect(confirm).toContainText(`“${HOME_MAP}” is deleted, with every trip and photo on it.`);
    await expect(confirm).toContainText('Your photos on other people’s maps are deleted.');
    await confirm.getByRole('button', { name: 'Confirm' }).click();

    await expect(page).toHaveURL(/\/$/);
    expect(saved).toEqual(['[mock] leaving plan saved {"maps":[{"mapId":"map-home","action":"DELETE"}],"leavePhotos":false}']);
  });
});
