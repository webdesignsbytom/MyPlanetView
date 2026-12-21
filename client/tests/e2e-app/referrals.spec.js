import { test, expect, goInApp, openMap, openSettings, signOut } from './fixtures.js';

// Give a month, get a month (docs/API.md "Give a month, get a month"; 21 Nov 2026, the user's
// wish): the account page's invite link (the test user is Charlie Reid), and what a friend
// who opens it sees on the sign-up page.

test('the account page gives an invite link, which tells a friend who invited them', async ({ page }) => {
  await page.goto('/account');
  const card = page.getByRole('region', { name: 'Invite a friend' });
  await card.getByRole('button', { name: 'Get my invite link' }).click();
  const link = card.getByRole('textbox', { name: 'Your invite link' });
  await expect(link).toHaveValue(/\/sign-up\?code=CHARLIE[2-9A-Z]{4}$/);
  // What it has brought, as a boarding pass's fields (20 Dec 2026)
  const counts = card.locator('[data-referral-counts]');
  await expect(counts.locator('[data-account-fact="joined"] dd')).toHaveText('0');
  await expect(counts.locator('[data-account-fact="paid"] dd')).toHaveText('0');
  await expect(counts.locator('[data-account-fact="earned"] dd')).toHaveText('0');
  await expect(counts.locator('[data-account-fact="left"] dd')).toHaveText('12');
  // Kept: the same link next time
  const url = await link.inputValue();
  await page.reload();
  await expect(page.getByRole('region', { name: 'Invite a friend' }).getByRole('textbox', { name: 'Your invite link' })).toHaveValue(url);

  // Never on the admins' list of codes
  await page.goto('/admin/promo-codes?mockRole=ADMIN');
  await expect(page.getByRole('heading', { level: 1, name: 'Promo Codes' })).toBeVisible();
  await expect(page.getByRole('article', { name: new URL(url).searchParams.get('code'), exact: true })).toHaveCount(0);

  // The friend's sign-up page, signed out (anyone signed in is sent on to their map): the code
  // filled in, and who it's from
  await signOut(page);
  await goInApp(page, new URL(url).pathname + new URL(url).search);
  await expect(page.getByRole('textbox', { name: 'Promo code (optional)' })).toHaveValue(new URL(url).searchParams.get('code'));
  await expect(page.locator('#promoCode-status')).toHaveText(/^Charlie invited you: your first month of Business or First Class is free\./);
});

// 21 Dec 2026, the user's wish: a link to give out from Settings too, not only the offer
// a shared map makes, and the same one the account page gives
test('Settings’ Plan gives the invite link under the free month, the same as the account page’s', async ({ page }) => {
  await openMap(page);
  const { part: plan } = await openSettings(page, 'Plan');
  const invite = plan.getByRole('region', { name: 'Your invite link' });
  await expect(invite).toContainText('whoever signs up with it gets the same free month');
  await invite.getByRole('button', { name: 'Get my invite link' }).click();
  const field = invite.getByRole('textbox', { name: 'Your invite link' });
  await expect(field).toHaveValue(/\/sign-up\?code=CHARLIE[2-9A-Z]{4}$/);
  const url = await field.inputValue();
  // The copy button inside the field, Share beside it
  await expect(invite.locator('[data-share-link-field] [data-share-link-copy]')).toBeVisible();
  await expect(invite.getByRole('button', { name: 'Share the link' })).toBeVisible();
  // There whether or not the switch offers the month on shared maps
  const offer = plan.getByRole('switch', { name: 'Offer people who see my map a free month from me' });
  await expect(offer).toBeChecked();
  await plan.getByText('Offer people who see my map a free month from me', { exact: true }).click();
  await expect(offer).not.toBeChecked();
  await expect(field).toHaveValue(url);

  await page.goto('/account');
  await expect(page.getByRole('region', { name: 'Invite a friend' }).getByRole('textbox', { name: 'Your invite link' })).toHaveValue(url);
});
