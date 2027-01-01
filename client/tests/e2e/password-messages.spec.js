import { test, expect } from '@playwright/test';
import { SIGN_UP_PAGE_URL } from '../../src/utils/constants/routes.js';
import { PASSWORD_CONFIRM_MISSING, PASSWORD_MISMATCH } from '../../src/utils/regex/regex.js';

// Each password mistake in its own words on the signed-out forms (2 Jan 2027, the browser test
// run's finding 2: a weak password and a different copy were both "Passwords do not match or fail
// requirements"). The messages come before anything is sent: no account is made here, as the
// terms box is never ticked, and the reset link's token is made up.
const formAlert = (page) => page.locator('form > [role="alert"]');

test.describe('The sign-up form’s password messages', () => {
  const fill = async (page, { password, confirm }) => {
    await page.locator('#username').fill('Password Check');
    await page.locator('#email').fill('password-check@example.com');
    await page.locator('#password').fill(password);
    await page.locator('#confirmPassword').fill(confirm);
    await page.getByLabel('Register your account').click();
  };

  test('say which rule a password breaks, in the rule’s words', async ({ page }) => {
    await page.goto(SIGN_UP_PAGE_URL);
    await fill(page, { password: 'travel1!go', confirm: 'travel1!go' });
    await expect(formAlert(page)).toHaveText('Your password needs an uppercase letter.');
    await fill(page, { password: 'short', confirm: 'short' });
    await expect(formAlert(page)).toHaveText(
      'Your password is too short: use 8 to 128 characters. It needs an uppercase letter, a number and a special character.',
    );
    await fill(page, { password: 'Travel/go1', confirm: 'Travel/go1' });
    await expect(formAlert(page)).toHaveText('Your password needs a special character. It can’t use / \\ " or \'.');
  });

  test('tell a different copy from an empty one', async ({ page }) => {
    await page.goto(SIGN_UP_PAGE_URL);
    await fill(page, { password: 'Travel1!go', confirm: 'Travel1!gone' });
    await expect(formAlert(page)).toHaveText(PASSWORD_MISMATCH);
    await fill(page, { password: 'Travel1!go', confirm: '' });
    await expect(formAlert(page)).toHaveText(PASSWORD_CONFIRM_MISSING);
    await expect(page.locator('#confirmPassword')).toBeFocused();
  });

  test('never say the old joint message', async ({ page }) => {
    await page.goto(SIGN_UP_PAGE_URL);
    await fill(page, { password: 'weak', confirm: 'other' });
    await expect(formAlert(page)).toBeVisible();
    await expect(page.getByText('do not match or fail requirements')).toHaveCount(0);
  });
});

test.describe('The reset password form’s messages', () => {
  const RESET_PAGE = '/reset-password/e2e-user/e2e-made-up-token';

  test('put the rule under the password and a different copy under the copy', async ({ page }) => {
    await page.goto(RESET_PAGE);
    await page.locator('#password').fill('travel1!go');
    await page.locator('#confirmPassword').fill('travel1!go');
    await page.getByLabel('Set new password').click();
    await expect(page.locator('#password-error')).toHaveText('Your password needs an uppercase letter.');
    await expect(page.locator('#confirmPassword-error')).toHaveCount(0);

    await page.locator('#password').fill('Travel1!go');
    await page.locator('#confirmPassword').fill('Travel1!gone');
    await page.getByLabel('Set new password').click();
    await expect(page.locator('#confirmPassword-error')).toHaveText(PASSWORD_MISMATCH);
    await expect(page.locator('#password-error')).toHaveCount(0);
    await expect(page.locator('#confirmPassword')).toBeFocused();
  });
});
