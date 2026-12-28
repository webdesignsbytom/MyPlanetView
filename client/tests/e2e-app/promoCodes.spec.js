import { test, expect, goInApp, signOut } from './fixtures.js';

// Influencer codes (docs/API.md, "Promo codes") against mock mode. The seed has SAMTRAVELS
// (up to 500 sign-ups) and TRAVELTALK (a podcast's; Jo and Tom used it). A creator's code gives
// the follower's first two months free on a paid plan (9 Dec 2026), as a trial on their first paid Checkout, or,
// made with a plan for life (the user's own codes), that plan from sign-up. Signing up in mock mode makes you the test user, renamed, with an address still
// to verify (and the test user's Business subscription, which the badge can take away).

const OFFER = (code) =>
  `${code}: your first two months of Business or First Class are free. Choose one on the next page. Stripe asks for a card, and nothing is charged for 60 days.`;

const PASSWORD = 'Passport#2027';
const INVALID = "That code isn't valid. Check it, or sign up without one.";

const promoField = (page) => page.getByRole('textbox', { name: 'Promo code (optional)' });
const promoStatus = (page) => page.locator('#promoCode-status');

/**
 * The sign-up page at `path`, signed out: anyone signed in is sent on to their map, and mock
 * mode signs the test user in on every page load, so sign out and move within the app.
 */
async function openSignUp(page, path) {
  await signOut(page);
  await goInApp(page, path);
  await expect(page.getByRole('heading', { level: 1, name: 'Join My Planet View' })).toBeVisible();
}

/** Everything on the sign-up form but the promo code. */
async function fillSignUp(page) {
  await page.getByRole('textbox', { name: 'Username' }).fill('New Traveller');
  await page.getByRole('textbox', { name: 'Email' }).fill('new.traveller@example.test');
  await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
  await page.getByLabel('Confirm Password', { exact: true }).fill(PASSWORD);
  await page.getByRole('checkbox', { name: /13 or over/ }).check();
}

/** The admin page, signed in as an admin (mock mode's ?mockRole). */
async function openAdmin(page) {
  await page.goto('/admin/promo-codes?mockRole=ADMIN');
  await expect(page.getByRole('heading', { level: 1, name: 'Promo Codes' })).toBeVisible();
}

const codeRow = (page, code) => page.getByRole('article', { name: code, exact: true });

test.describe('Promo codes', () => {
  test('a creator’s link fills the code and says what it gives; the first upgrade is two free months', { tag: '@phone' }, async ({ page }) => {
    await openSignUp(page, '/sign-up?code=SAMTRAVELS');
    await expect(promoField(page)).toHaveValue('SAMTRAVELS');
    await expect(promoStatus(page)).toHaveText(OFFER('SAMTRAVELS'));

    await fillSignUp(page);
    await page.getByRole('button', { name: 'Register your account' }).click();
    await expect(page).toHaveURL(/\/welcome$/);

    // Verifying gives nothing by itself: no membership
    await page.goto('/verify-email-address/mock-user/mock-token');
    await expect(page.getByText('Your email has been verified successfully.')).toBeVisible();

    // With no subscription (the badge takes the test user's away: no extra maps, then
    // Economy; each reloads), the plans offer the two free months, in place of the trials
    await page.goto('/account');
    await page.getByRole('button', { name: 'Mock mode' }).click();
    await page.getByRole('combobox', { name: 'Extra maps paid' }).selectOption('0');
    await page.getByRole('button', { name: 'Mock mode' }).click();
    await page.getByRole('combobox', { name: 'Plan' }).selectOption({ label: 'Economy' });
    const plan = page.getByRole('region', { name: 'Your plan' });
    await expect(plan.getByTestId('promo-trial')).toHaveText(
      'Your code SAMTRAVELS makes your first two months free on Business or First Class. Checkout asks for a card; nothing is charged for 60 days, and if you cancel before then you pay nothing.',
    );
    await expect(plan).not.toContainText('complimentary');
    await expect(plan.getByRole('button', { name: /^Try / })).toHaveCount(0);
    // Yearly comes first (19 Dec 2026); these free months then pay monthly
    await plan.getByText('Monthly', { exact: true }).click();
    await plan.getByRole('button', { name: 'Start two free months of Business' }).click();

    // Back from Checkout as a trial (nothing was paid): Business in its free months, and the offer is used
    await expect(page).toHaveURL(/\/account\?billing=trial$/);
    await expect(plan).toContainText('Your free trial has started');
    await expect(plan).not.toContainText('checkout went through');
    await expect(plan).toContainText('Free trial: 60 days left');
    await expect(plan).toContainText(/Free until \d{1,2} \w{3} \d{4}\. Your first payment, £5\.99 a month, is then, unless you cancel before\./);
    await expect(plan.getByTestId('promo-trial')).toHaveCount(0);

    // The creator's count: one sign-up, verified, in their free months (which count as paying)
    await openAdmin(page);
    await expect(codeRow(page, 'SAMTRAVELS').locator('dl').last()).toHaveText(
      /Sign-ups\s*1\s*Verified\s*1\s*Free months\s*1\s*Paying\s*1/,
    );
  });

  test('a code that can’t be used says so, and the sign-up works without it', async ({ page }) => {
    await openSignUp(page, '/sign-up');
    await fillSignUp(page);

    // Sent before it was checked: the sign-up is refused with the server's message
    await promoField(page).fill('no-such-code');
    await promoField(page).press('Enter');
    await expect(page.getByRole('alert')).toHaveText(INVALID);
    await expect(promoField(page)).toBeFocused();
    await expect(page).toHaveURL(/\/sign-up$/);
    // The check says so under the field too
    await expect(promoStatus(page)).toHaveText(INVALID);

    // Leaving the field checks a code at once; clearing it signs up without one
    await promoField(page).fill('ab');
    await promoField(page).blur();
    await expect(promoStatus(page)).toHaveText(INVALID);
    await promoField(page).fill('');
    await expect(promoStatus(page)).toHaveText('');
    await page.getByRole('button', { name: 'Register your account' }).click();
    await expect(page).toHaveURL(/\/welcome$/);
  });

  test('your own code gives a plan for life from sign-up, with no free month', async ({ page }) => {
    await openAdmin(page);
    const card = page.getByRole('region', { name: 'New code' });
    await card.getByRole('textbox', { name: 'Code', exact: true }).fill('friends4life');
    await card.getByRole('combobox', { name: 'What it gives' }).selectOption({ label: 'First Class, free for life' });
    await card.getByRole('textbox', { name: 'Label (only admins see it)' }).fill('Friends and family');
    await card.getByRole('button', { name: 'Make code' }).click();
    await expect(card.getByRole('status')).toHaveText('FRIENDS4LIFE is ready: whoever signs up with it gets First Class free, for life.');
    await expect(codeRow(page, 'FRIENDS4LIFE')).toContainText('First Class, free for life, once their email is verified');

    await openSignUp(page, '/sign-up?code=FRIENDS4LIFE');
    await expect(promoStatus(page)).toHaveText('FRIENDS4LIFE: First Class is yours, free for life. It starts once you’ve verified your email address.');
    await fillSignUp(page);
    await page.getByRole('button', { name: 'Register your account' }).click();
    await expect(page).toHaveURL(/\/welcome$/);

    // First Class for life once the address is verified, above the test user's own Business
    // subscription
    await page.goto('/verify-email-address/mock-user/mock-token');
    await expect(page.getByText('Your email has been verified successfully.')).toBeVisible();
    // (the badge's plan choice would clear memberships too, so it's left alone), and no free
    // month to start
    await page.goto('/account');
    const plan = page.getByRole('region', { name: 'Your plan' });
    await expect(plan).toContainText('First Class');
    await expect(plan).toContainText('Complimentary First Class for life');
    await expect(plan.getByTestId('promo-trial')).toHaveCount(0);
  });

  test('a creator gets a sign-up link for each platform, tagged with it, and each fills the code', async ({ page }) => {
    await openAdmin(page);
    const links = codeRow(page, 'SAMTRAVELS').getByRole('list', { name: 'Links for SAMTRAVELS' });
    await expect(links.getByRole('listitem')).toHaveCount(4);
    for (const [place, medium] of [
      ['TikTok', 'tiktok'],
      ['Instagram', 'instagram'],
      ['YouTube', 'youtube'],
      ['anywhere else', 'other'],
    ]) {
      await expect(links.locator(`[data-creator-link="${medium}"]`)).toContainText(
        `myplanetview.me/sign-up?code=SAMTRAVELS&utm_source=creator&utm_medium=${medium}`,
      );
      await expect(links.getByRole('button', { name: `Copy SAMTRAVELS’s link for ${place}` })).toBeVisible();
    }

    await links.getByRole('button', { name: 'Copy SAMTRAVELS’s link for YouTube' }).click();
    await expect(links.getByRole('button', { name: 'Copy SAMTRAVELS’s link for YouTube' })).toHaveText('Copied');
    const copied = new URL(await page.evaluate(() => navigator.clipboard.readText()));
    expect(copied.searchParams.get('utm_medium')).toBe('youtube');

    // The link opens the sign-up form with the code and its offer, as the plain link does
    await openSignUp(page, `${copied.pathname}${copied.search}`);
    await expect(promoField(page)).toHaveValue('SAMTRAVELS');
    await expect(promoStatus(page)).toHaveText(OFFER('SAMTRAVELS'));
  });

  test('a code from a link on another page is kept for the sign-up form', async ({ page }) => {
    await page.goto('/pricing?code=traveltalk');
    await expect(page.getByRole('heading', { level: 1, name: 'Choose your travel plan' })).toBeVisible();
    await openSignUp(page, '/sign-up');
    await expect(promoField(page)).toHaveValue('traveltalk');
    await expect(promoStatus(page)).toHaveText(OFFER('TRAVELTALK'));
  });

  test('an admin makes a code, sees it listed, changes it and turns it off', async ({ page }) => {
    await openAdmin(page);
    await expect(codeRow(page, 'SAMTRAVELS')).toContainText('First two months free on Business or First Class (60 days, with a card)');
    await expect(codeRow(page, 'SAMTRAVELS')).toContainText('Up to 500 sign-ups');
    await expect(codeRow(page, 'TRAVELTALK').locator('dl').last()).toHaveText(
      /Sign-ups\s*2\s*Verified\s*2\s*Free months\s*0\s*Paying\s*0/,
    );

    // A new code: typed loosely, stored upper case
    const card = page.getByRole('region', { name: 'New code' });
    await card.getByRole('textbox', { name: 'Code', exact: true }).fill('ada-adventures');
    await card.getByRole('textbox', { name: 'Label (only admins see it)' }).fill('Ada’s Adventures, summer 2027');
    // What it gives: the usual two free months unless one of the plans for life is chosen
    await expect(card.getByRole('combobox', { name: 'What it gives' })).toHaveValue('');
    await card.getByRole('button', { name: 'Make code' }).click();
    await expect(card.getByRole('status')).toHaveText('ADAADVENTURES is ready: their followers get their first two months free.');
    const row = codeRow(page, 'ADAADVENTURES');
    await expect(row).toContainText('First two months free on Business or First Class');
    await expect(row).toContainText('No limit');
    await expect(row).toContainText('myplanetview.me/sign-up?code=ADAADVENTURES');
    await expect(row.getByText('On', { exact: true })).toBeVisible();

    // A code that's taken is refused
    await card.getByRole('textbox', { name: 'Code', exact: true }).fill('samtravels');
    await card.getByRole('textbox', { name: 'Label (only admins see it)' }).fill('Again');
    await card.getByRole('button', { name: 'Make code' }).click();
    await expect(card.getByRole('alert')).toHaveText('That code is already in use.');

    // Its limits change; the code itself can't
    await row.getByRole('button', { name: 'Change ADAADVENTURES' }).click();
    const dialog = page.getByRole('dialog', { name: 'Change ADAADVENTURES' });
    await expect(dialog.getByRole('textbox', { name: 'Code', exact: true })).toHaveCount(0);
    await dialog.getByRole('spinbutton', { name: 'Most sign-ups (optional)' }).fill('100');
    await dialog.getByRole('button', { name: 'Save changes' }).click();
    await expect(dialog).toBeHidden();
    await expect(row).toContainText('Up to 100 sign-ups');

    // Off: nobody new can sign up with it
    await row.getByRole('button', { name: 'Turn off ADAADVENTURES' }).click();
    await expect(page.getByText('ADAADVENTURES is off: nobody new can use it.')).toBeVisible();
    await expect(row.getByText('Off', { exact: true })).toBeVisible();
    await expect(row.getByRole('button', { name: 'Turn on ADAADVENTURES' })).toBeVisible();

    await openSignUp(page, '/sign-up?code=ADAADVENTURES');
    await expect(promoStatus(page)).toHaveText(INVALID);
  });
});
