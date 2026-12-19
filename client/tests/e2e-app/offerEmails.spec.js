import { test, expect, MOCK_STORE_KEY, goInApp, signOut } from './fixtures.js';

// Special offers emails (docs/API.md "Emails"; 17 Dec 2026): an unticked box on the sign-up form,
// and a switch on the account page's "Emails we send". A yes is kept with when and where. Mock
// mode signs the test user in on every page load, so signing up is done by signing out, then
// moving inside the app (goInApp); the account page after it is the new account.

async function signUp(page, { offers }) {
  await signOut(page);
  await goInApp(page, '/sign-up');
  await page.getByRole('textbox', { name: 'Username' }).fill('New Traveller');
  await page.getByRole('textbox', { name: 'Email' }).fill('new.traveller@example.test');
  await page.getByLabel('Password', { exact: true }).fill('Passport#2027');
  await page.getByLabel('Confirm Password', { exact: true }).fill('Passport#2027');
  await page.getByRole('checkbox', { name: /13 or over/ }).check();
  const box = page.getByRole('checkbox', { name: /Email me special offers/ });
  await expect(box).not.toBeChecked();
  if (offers) await box.check();
  await page.getByRole('button', { name: 'Register your account' }).click();
  await expect(page).toHaveURL(/\/welcome$/);
}

const offersSwitch = (page) => page.getByRole('region', { name: 'Emails we send' }).getByRole('switch', { name: /Special offers/ });

test('a sign-up that ticks special offers has them on, with when and where', async ({ page }) => {
  await signUp(page, { offers: true });
  const user = (await page.evaluate((key) => JSON.parse(localStorage.getItem(key)), MOCK_STORE_KEY)).users[0];
  expect(user).toMatchObject({ offerEmails: true, offerEmailsVia: 'sign-up' });

  await page.goto('/account');
  await expect(offersSwitch(page)).toBeChecked();
});

test('a sign-up that doesn’t has them off, and the account page turns them on', async ({ page }) => {
  await signUp(page, { offers: false });
  await page.goto('/account');
  const card = page.getByRole('region', { name: 'Emails we send' });
  await expect(offersSwitch(page)).not.toBeChecked();
  await expect(offersSwitch(page)).toBeEnabled();
  // A switch, pressed by its words as Settings' are (20 Dec 2026)
  await card.getByText('Special offers', { exact: true }).click();
  await expect(offersSwitch(page)).toBeChecked();
  await expect(card.getByText('Saved.')).toBeVisible();
  await page.reload();
  await expect(offersSwitch(page)).toBeChecked();
  const user = (await page.evaluate((key) => JSON.parse(localStorage.getItem(key)), MOCK_STORE_KEY)).users[0];
  expect(user.offerEmailsVia).toBe('account');
});
