import { test, expect, HOME_MAP, MOCK_STORE_KEY, expectMapOpen, goInApp, signOut } from './fixtures.js';

// Two-step sign-in (31 Dec 2026, the audit's SEC-3; docs/API.md "Two-step sign-in"): set up on
// the account page, asked for at sign-in, and needed by staff for the admin pages. Mock mode's
// app code is always 123456 (src/dev/mock/twoStep.js), and a staff test user has it set up
// already, so the other admin tests open their pages as before.

const EMAIL = 'test@myplanetview.local';
const PASSWORD = '12345678';
const CODE = '123456';

const twoStepCard = (page) => page.getByRole('region', { name: 'Two-step sign-in', exact: true });
const codeStep = (page) => page.locator('[data-two-step-form]');

/** Change the saved demo data, then load the page again so mock mode reads it. */
async function editStore(page, edit) {
  await page.evaluate(
    ({ key, source }) => {
      const db = JSON.parse(localStorage.getItem(key));
      new Function('db', source)(db);
      localStorage.setItem(key, JSON.stringify(db));
    },
    { key: MOCK_STORE_KEY, source: `(${edit.toString()})(db);` },
  );
  await page.reload();
}

/** Set it up from the account page's card, the page already open; the backup codes shown. */
async function setUp(page) {
  const card = twoStepCard(page);
  await expect(card.getByRole('heading', { name: 'Two-step sign-in is off' })).toBeVisible();
  await card.getByRole('button', { name: 'Set it up' }).click();
  await card.getByRole('textbox', { name: 'Your password' }).fill(PASSWORD);
  await card.getByRole('button', { name: 'Continue' }).click();
  // The app's link as a QR code and its key, and the backup codes to keep
  await expect(card.locator('svg[data-two-step-qr]')).toBeVisible();
  await expect(card.locator('[data-two-step-key]')).toHaveText(/^[A-Z2-7]{4}( [A-Z2-7]{1,4})+$/);
  const codes = card.locator('[data-backup-codes] li');
  await expect(codes).toHaveCount(10);
  const backupCodes = await codes.allTextContents();
  await card.getByRole('textbox', { name: 'Code from your app' }).fill(CODE);
  await card.getByRole('button', { name: 'Turn it on' }).click();
  await expect(card.getByRole('heading', { name: 'Two-step sign-in is on' })).toBeVisible();
  await expect(card.getByText(/^Two-step sign-in is on\. Any other devices were signed out/)).toBeVisible();
  return backupCodes;
}

/** Sign out, then send the sign-in form from within the app. */
async function signInAgain(page) {
  await signOut(page);
  await goInApp(page, '/login');
  const form = page.getByRole('region', { name: 'Login form' });
  await form.getByLabel('Email', { exact: true }).fill(EMAIL);
  await form.getByLabel('Password', { exact: true }).fill(PASSWORD);
  await form.getByRole('button', { name: 'Sign in', exact: true }).click();
  await expect(codeStep(page).getByRole('heading', { name: 'Two-step sign-in' })).toBeVisible();
}

test.describe('Two-step sign-in', () => {
  test('a member sets it up on the account page, then signs in with the app’s code', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/account');
    await setUp(page);
    await signInAgain(page);
    const step = codeStep(page);
    await step.getByLabel('Code from your app', { exact: true }).fill('000000');
    await step.getByRole('button', { name: 'Verify' }).click();
    await expect(step.getByText('Invalid code')).toBeVisible();
    await step.getByLabel('Code from your app', { exact: true }).fill(CODE);
    await step.getByRole('button', { name: 'Verify' }).click();
    await expectMapOpen(page, HOME_MAP);
  });

  test('a backup code signs in in place of the app’s code, once', async ({ page }) => {
    await page.goto('/account');
    const [first] = await setUp(page);
    await signInAgain(page);
    await codeStep(page).getByRole('button', { name: 'Use a backup code instead' }).click();
    await codeStep(page).getByLabel('Backup code', { exact: true }).fill(first);
    await codeStep(page).getByRole('button', { name: 'Verify' }).click();
    await expectMapOpen(page, HOME_MAP);

    await signInAgain(page);
    await codeStep(page).getByRole('button', { name: 'Use a backup code instead' }).click();
    await codeStep(page).getByLabel('Backup code', { exact: true }).fill(first);
    await codeStep(page).getByRole('button', { name: 'Verify' }).click();
    await expect(codeStep(page).getByText('Invalid backup code')).toBeVisible();
  });

  test('a member turns it off by their password', async ({ page }) => {
    await page.goto('/account');
    await setUp(page);
    const card = twoStepCard(page);
    await card.getByRole('button', { name: 'Turn off' }).click();
    await card.getByRole('textbox', { name: 'Your password' }).fill(PASSWORD);
    await card.getByRole('button', { name: 'Turn it off' }).click();
    await expect(card.getByRole('heading', { name: 'Two-step sign-in is off' })).toBeVisible();
  });

  test('staff without it are shown why on the admin pages, and set it up from there', async ({ page }) => {
    await page.goto('/account?mockRole=ADMIN');
    await expect(page.getByRole('heading', { level: 1, name: 'Your account' })).toBeVisible();
    await editStore(page, (db) => {
      db.users[0].twoStep = { on: false, backupCodes: [], pending: null };
    });
    await goInApp(page, '/admin/users');
    await expect(page.getByRole('heading', { level: 1, name: 'Two-step sign-in needed' })).toBeVisible();
    await expect(page.getByText('The admin pages need two-step sign-in.')).toBeVisible();
    await page.getByRole('link', { name: 'Set up two-step sign-in' }).click();
    await expect(page).toHaveURL(/\/account#account-two-step-heading$/);
    await expect(twoStepCard(page).getByText('Staff accounts need it for the admin pages.')).toBeVisible();
    await setUp(page);
    // Staff keep it on
    await expect(twoStepCard(page).getByRole('button', { name: 'Turn off' })).toHaveCount(0);
    await goInApp(page, '/admin/users');
    await expect(page.getByRole('heading', { level: 1, name: 'User Admin' })).toBeVisible();
  });

  test('an admin resets a member’s lost app from the users page', async ({ page }) => {
    await page.goto('/admin?mockRole=ADMIN');
    await expect(page.getByRole('heading', { level: 1, name: 'Admin Dashboard' })).toBeVisible();
    await editStore(page, (db) => {
      db.users.find((user) => user.email === 'sam@example.test').twoStep = { on: true, backupCodes: ['aaaaa-bbbbb'], pending: null };
    });
    await goInApp(page, '/admin/users');
    const sam = page.getByRole('article', { name: 'Sam Rivers', exact: true });
    await expect(sam.locator('[data-user-two-step]')).toHaveText('Two-step on');
    await sam.getByRole('button', { name: 'Reset two-step sign-in for Sam Rivers' }).click();
    const dialog = page.getByRole('dialog');
    await expect(dialog).toContainText('Reset Two-Step Sign-In');
    await dialog.getByRole('button', { name: 'Confirm' }).click();
    await expect(page.getByText('Two-step sign-in is off for Sam Rivers.')).toBeVisible();
    await expect(sam.locator('[data-user-two-step]')).toHaveCount(0);
    await expect(sam.getByRole('button', { name: 'Reset two-step sign-in for Sam Rivers' })).toHaveCount(0);
  });
});
