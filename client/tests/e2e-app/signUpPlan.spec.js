import { test, expect, goInApp, signOut } from './fixtures.js';

// The plan page straight after sign-up (25 Dec 2026, the user's wish: pick a plan after the
// sign-up page and go right on to pay): Economy, Business and First Class as tickets; Economy goes
// on to the map's setup, a trial or a plan to Stripe's Checkout (in mock mode, at once), which
// comes back to the map's setup, or to the plan page when cancelled. Paying needs no verified
// email, so a new account can pay before clicking the link. Mock mode signs up as the test user,
// renamed, keeping its Business subscription, so the badge takes that away first.

const PASSWORD = 'Passport#2027';
const plans = (page) => page.locator('li[data-plan-choice]');

/** The test user on Economy with no subscription (the badge: no extra maps, then Economy). */
async function makeEconomy(page) {
  await page.goto('/account');
  await page.getByRole('button', { name: 'Mock mode' }).click();
  await page.getByRole('combobox', { name: 'Extra maps paid' }).selectOption('0');
  await page.getByRole('button', { name: 'Mock mode' }).click();
  await page.getByRole('combobox', { name: 'Plan' }).selectOption({ label: 'Economy' });
  await expect(page.getByRole('region', { name: 'Your plan' }).getByRole('button', { name: 'Try Business free' })).toBeVisible();
}

/** The sign-up form filled in and sent, from wherever the page is now. */
async function register(page) {
  await expect(page.getByRole('heading', { level: 1, name: 'Join My Planet View' })).toBeVisible();
  await page.getByRole('textbox', { name: 'Username' }).fill('New Traveller');
  await page.getByRole('textbox', { name: 'Email' }).fill('new.traveller@example.test');
  await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
  await page.getByLabel('Confirm Password', { exact: true }).fill(PASSWORD);
  await page.getByRole('checkbox', { name: /13 or over/ }).check();
  await page.getByRole('button', { name: 'Register your account' }).click();
}

test.describe('The plan page after sign-up', () => {
  test('offers Economy, Business and First Class; Economy goes on to set up the map', { tag: '@phone' }, async ({ page }) => {
    await makeEconomy(page);
    await signOut(page);
    await goInApp(page, '/sign-up');
    await register(page);

    await expect(page).toHaveURL(/\/welcome\/plan$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Choose your plan' })).toBeVisible();
    await expect(plans(page)).toHaveCount(3);
    expect(await plans(page).evaluateAll((items) => items.map((li) => li.getAttribute('data-plan-choice')))).toEqual(['FREE', 'REGULAR', 'PREMIUM']);
    await expect(page.getByRole('button', { name: 'Try Business free' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Try First Class free' })).toBeVisible();

    await page.getByRole('button', { name: 'Carry on with Economy' }).click();
    await expect(page).toHaveURL(/\/welcome$/);
    await expect(page.getByRole('heading', { level: 1, name: /^Welcome/ })).toBeVisible();
  });

  test('a plan picked on the Pricing page is named, and its trial goes through Checkout to the map setup, unverified', async ({ page }) => {
    await makeEconomy(page);
    await signOut(page);
    await goInApp(page, '/pricing');
    await page.getByRole('link', { name: 'Start with First Class' }).click();
    await expect(page).toHaveURL(/\/sign-up\?plan=first-class$/);
    await register(page);

    await expect(page).toHaveURL(/\/welcome\/plan\?plan=first-class$/);
    await expect(page.getByText('You picked First Class on the Pricing page: try it free below, or choose another.')).toBeVisible();
    await page.getByRole('button', { name: 'Try First Class free' }).click();

    // Back from Checkout to the map's setup, the address still to verify
    await expect(page).toHaveURL(/\/welcome\?billing=trial$/);
    await expect(page.getByText(/Your free trial has started: nothing is charged until it ends/)).toBeVisible();
    await expect(page.getByText(/We’ve emailed a link to/)).toBeVisible();
    await page.goto('/account');
    await expect(page.getByRole('region', { name: 'Your plan' })).toContainText('Free trial: 30 days left');
  });

  // One free trial per card (26 Dec 2026, the user's wish): the badge's "Card had a free trial"
  // stands for a card that had one on another account, so the trial is refused as the webhook
  // refuses it, and the page Checkout comes back to says so
  test('a card that had a free trial already: the trial is refused, nothing charged, and the plans still there', async ({ page }) => {
    await makeEconomy(page);
    await page.getByRole('button', { name: 'Mock mode' }).click();
    await page.getByText('Card had a free trial', { exact: true }).click();
    await expect(page.getByRole('switch', { name: 'Card had a free trial' })).toBeChecked();
    await page.getByRole('button', { name: 'Mock mode' }).click();
    await signOut(page);
    await goInApp(page, '/sign-up');
    await register(page);

    await expect(page).toHaveURL(/\/welcome\/plan$/);
    await page.getByRole('button', { name: 'Try First Class free' }).click();
    await expect(page).toHaveURL(/\/welcome\?billing=trial$/);
    await expect(page.getByText(/This card has had a free trial already, on another account, so this one wasn’t started and nothing was charged/)).toBeVisible();
    await expect(page.getByText(/Your free trial has started/)).toHaveCount(0);

    // The account page says the same, and the trials are still on offer for another card
    await page.getByRole('link', { name: 'See the plans' }).click();
    await expect(page).toHaveURL(/\/account#account-plan-heading$/);
    const plan = page.getByRole('region', { name: 'Your plan' });
    await expect(page.getByText(/This card has had a free trial already/)).toBeVisible();
    await expect(plan.getByRole('button', { name: 'Try First Class free' })).toBeVisible();
    await expect(plan).not.toContainText('Free trial: 30 days left');
  });

  test('a cancelled Checkout comes back to it, saying nothing was charged', async ({ page }) => {
    await makeEconomy(page);
    await page.goto('/welcome/plan?billing=cancelled');
    await expect(page.getByText('Checkout was cancelled, so nothing was charged. Choose again, or carry on with Economy.')).toBeVisible();
    await expect(plans(page)).toHaveCount(3);
  });

  test('on a plan already, it goes straight on to the map setup', async ({ page }) => {
    // The test user's own Business subscription
    await page.goto('/welcome/plan');
    await expect(page).toHaveURL(/\/welcome$/);
    await expect(page.getByRole('heading', { level: 1, name: /^Welcome/ })).toBeVisible();
  });
});

// 27 Dec 2026, the user: "we selected the sign up country as UK but we still offered them prices
// in $. the sign up country should help us figure out the currency": with no currency picked in
// this browser, the sign-up's country names it, there and on every page after
test.describe('The sign-up country and the prices', () => {
  test.use({ currency: null });

  test('a sign-up from France sees euros on the plan page and the account page', async ({ page }) => {
    await makeEconomy(page);
    await signOut(page);
    await goInApp(page, '/sign-up');
    await page.getByRole('combobox', { name: 'Country' }).selectOption('France');
    await register(page);

    await expect(page).toHaveURL(/\/welcome\/plan$/);
    await expect(plans(page).filter({ hasText: 'Business' })).toContainText('€');
    await expect(plans(page).filter({ hasText: 'Business' })).not.toContainText('£');
    expect(await page.evaluate(() => localStorage.getItem('mpv:currency'))).toBe('EUR');

    await page.goto('/account');
    await expect(page.getByRole('region', { name: 'Your plan' })).toContainText('€');
  });
});
