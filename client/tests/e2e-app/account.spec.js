import { test, expect, HOME_MAP, MOCK_STORE_KEY, goInApp, makeJpeg, signOut } from './fixtures.js';

// The account page's own forms (pages.spec.js checks its cards are there): the avatar, the
// email address, the password and deleting the account with its leaving plan. Mock mode is
// better-auth's replies (handlers/account.js): the test user's password is 12345678 until
// changed, and a change of address waits for the emailed links, so nothing changes here.

const card = (page, name) => page.getByRole('region', { name, exact: true });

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

async function openAccount(page) {
  await page.goto('/account');
  await expect(page.getByRole('heading', { level: 1, name: 'Your account' })).toBeVisible();
}

test.describe('The account page', () => {
  // 19 Dec 2026, the user's wish: "a full redesign to match the cool styles ... but we dont want to
  // go over the top cos its more of a data page": an index down the side from lg, a "Go to"
  // dropdown below it, each section's card with its icon, the form buttons their own size
  test('the index takes you to each section and marks the one being read; a phone has "Go to"', { tag: '@phone' }, async ({ page }) => {
    await openAccount(page);
    const wide = page.viewportSize().width >= 1024;
    const nav = page.getByRole('navigation', { name: 'Account sections' });
    const goTo = page.locator('[data-account-go-to] select');
    if (wide) {
      await expect(nav).toBeVisible();
      await expect(goTo).toBeHidden();
      await expect(nav.locator('[aria-current="true"]')).toHaveText('Profile');
      await nav.getByRole('link', { name: 'Your data' }).click();
      await expect(nav.locator('[aria-current="true"]')).toHaveText('Your data');
      // The index stays in view beside the card it took you to
      await expect(nav).toBeInViewport();
    } else {
      await expect(nav).toBeHidden();
      await expect(goTo).toHaveValue('profile');
      await goTo.selectOption('data');
    }
    await expect(page.locator('#account-data-heading')).toBeFocused();
    await expect(card(page, 'Your data')).toBeInViewport();
    await expect(page).toHaveURL(/\/account$/);
    if (!wide) await expect(goTo).toHaveValue('data');

    // A form's button is its own size, not the card's width
    const password = card(page, 'Password');
    const [button, form] = await Promise.all([password.getByRole('button', { name: 'Change password' }).boundingBox(), password.locator('form').boundingBox()]);
    expect(button.width).toBeLessThan(form.width - 40);
    // Each card has its icon beside its title
    await expect(page.locator('[data-account-section] [data-section-icon]')).toHaveCount(12);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  });

  // 21 Dec 2026: the sections fill in just after the title shows ("Your plan" alone about 1,200px),
  // and a jump made in that moment ended far above its card; the page now keeps the card in place
  test('a jump made as the page opens stays on its card while the sections above fill in', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/account');
    // In the very frame the index (or "Go to") first shows, before the sections' data arrives
    await page.waitForFunction(
      () => {
        const link = [...document.querySelectorAll('[data-account-nav] a')].find((a) => a.textContent.includes('Your data'));
        if (link && link.offsetParent) {
          link.click();
          return true;
        }
        const goTo = document.querySelector('[data-account-go-to] select');
        if (goTo && goTo.offsetParent) {
          goTo.value = 'data';
          goTo.dispatchEvent(new Event('change', { bubbles: true }));
          return true;
        }
        return false;
      },
      null,
      { polling: 'raf', timeout: 30000 },
    );
    // The sections fill in above it
    await expect(card(page, 'Your plan').locator('[data-plan-part="change"]')).toBeAttached();
    await expect(card(page, 'Your data')).toBeInViewport();
    await expect(page.locator('#account-data-heading')).toBeFocused();
  });

  // 20 Dec 2026, the user's wishes: as wide as the bucket list page and the others; no ring round
  // the chosen index pill's icon; each card's header on the lighter paper, as a country's ticket is
  // headed; its sections in the site's style
  test('it’s as wide as the bucket list’s, headed as the tickets are, the chosen pill’s icon unringed', async ({ page }) => {
    await page.goto('/bucket-list');
    const bucket = page.locator('[data-bucket-section]');
    await expect(bucket).toBeVisible({ timeout: 30000 });
    // Measured once it's there to measure: the section can be swapped while the list arrives
    let bucketWidth = 0;
    await expect
      .poll(async () => (bucketWidth = (await bucket.boundingBox())?.width ?? 0), { timeout: 15000 })
      .toBeGreaterThan(0);
    await openAccount(page);
    const layout = await page.locator('[data-account-layout]').boundingBox();
    expect(Math.abs(layout.width - bucketWidth)).toBeLessThan(2);

    // The chosen pill's icon has no ring, the others none either
    const chosenIcon = page.getByRole('navigation', { name: 'Account sections' }).locator('[aria-current="true"] .faq-topic-icon');
    await expect(chosenIcon).toHaveCSS('border-top-color', 'rgba(0, 0, 0, 0)');
    await expect(chosenIcon).toHaveCSS('background-color', 'rgba(0, 0, 0, 0)');

    // Every card headed on the lighter paper: its group, its title, a line saying what it's for
    const plan = card(page, 'Your plan');
    const strip = plan.locator('[data-account-header-strip]');
    await expect(strip.locator('[data-account-kicker]')).toHaveText('Membership');
    // The first group's cards say "Your" (21 Dec 2026, the user's wish), the index "You"
    await expect(card(page, 'Profile').locator('[data-account-kicker]')).toHaveText('Your');
    await expect(strip.locator('[data-account-blurb]')).toHaveText('Your travel class, your maps and how you pay.');
    await expect(page.locator('[data-account-header-strip]')).toHaveCount(12);
    const [stripColour, cardColour] = await Promise.all([
      strip.evaluate((el) => getComputedStyle(el).backgroundColor),
      plan.evaluate((el) => getComputedStyle(el).backgroundColor),
    ]);
    expect(stripColour).not.toBe(cardColour);

    // The plan as its stamp beside its fields; yearly or monthly as the site's choice buttons
    await expect(plan.locator('[data-plan-stamp]')).toBeVisible();
    await expect(plan.locator('[data-account-fact="class"] dd')).toHaveText('Business');
    await expect(plan.locator('[data-interval-choice]')).toHaveCount(2);
    // What a year saves is a line under the Yearly button, not inside it (21 Dec 2026, the user's wish)
    const yearly = plan.locator('[data-interval-choice="YEAR"]');
    const saving = plan.locator('[data-interval-hint="YEAR"]');
    await expect(yearly).toHaveText('Yearly');
    await expect(saving).toHaveText(/months free/);
    const [button, line] = await Promise.all([yearly.boundingBox(), saving.boundingBox()]);
    expect(line.y).toBeGreaterThanOrEqual(button.y + button.height);
    // The emails are Settings' switches
    await expect(card(page, 'Emails we send').getByRole('switch')).toHaveCount(3);
  });

  test('an avatar is uploaded and removed; only pictures are taken', async ({ page }) => {
    await openAccount(page);
    const profile = card(page, 'Profile');
    await expect(profile.getByText('PNG, JPEG, WebP or GIF, up to 5 MB.')).toBeVisible();
    const file = profile.locator('#avatar-file');

    await file.setInputFiles({ name: 'notes.txt', mimeType: 'text/plain', buffer: Buffer.from('not a picture') });
    await expect(profile.getByRole('alert')).toHaveText('Choose a PNG, JPEG, WebP or GIF image.');
    // Each message a slim ticket with a rubber stamp on its stub (21 Dec 2026, the user's wish: the
    // green box "looks terrible ... make it look cool"): "Not done" in red here
    const ticket = profile.locator('[data-account-alert]');
    await expect(ticket).toHaveAttribute('data-account-alert', 'error');
    await expect(ticket.locator('[data-account-alert-label]')).toHaveText('Not done');

    await file.setInputFiles(await makeJpeg(page, { name: 'me.jpg' }));
    await expect(profile.getByRole('alert')).toHaveText('Your avatar has been updated.');
    await expect(ticket).toHaveAttribute('data-account-alert', 'success');
    await expect(ticket.locator('[data-account-alert-label]')).toHaveText('Done');
    await expect(ticket.locator('[data-account-alert-stamp]')).toBeVisible();
    // The ticket's dashed line inside its edge, its stub's perforation, a double-ringed stamp in its
    // word's ink, all inside the card
    const look = await ticket.evaluate((el) => {
      const stub = el.querySelector('[data-account-alert-stub]');
      const stamp = getComputedStyle(el.querySelector('[data-account-alert-stamp]'));
      const card = el.closest('section').getBoundingClientRect();
      const box = el.getBoundingClientRect();
      return {
        outline: getComputedStyle(el).outlineStyle,
        perforation: getComputedStyle(stub).borderRightStyle,
        ring: stamp.borderTopStyle,
        sameInk: stamp.color === getComputedStyle(el.querySelector('[data-account-alert-label]')).color,
        inside: box.left >= card.left && box.right <= card.right,
      };
    });
    expect(look).toEqual({ outline: 'dashed', perforation: 'dashed', ring: 'double', sameInk: true, inside: true });
    // In the room under "Save name", beside the photo from sm, never a row of its own (21 Dec 2026,
    // the user's wish: "why have you put it on a new row when we have all this space on the right")
    await expect(profile.locator('[data-profile-side] [data-account-alert]')).toBeVisible();
    if (page.viewportSize().width >= 640) {
      const [photo, message] = await Promise.all([profile.locator('[data-profile-photo]').boundingBox(), ticket.boundingBox()]);
      expect(message.x).toBeGreaterThan(photo.x + photo.width);
      expect(message.y).toBeLessThan(photo.y + photo.height);
    }
    await expect(profile.getByRole('button', { name: 'Change avatar' })).toBeVisible();

    await profile.getByRole('button', { name: 'Remove', exact: true }).click();
    await expect(profile.getByRole('alert')).toHaveText('Your avatar has been removed.');
    await expect(profile.getByRole('button', { name: 'Upload avatar' })).toBeVisible();
    await expect(profile.getByRole('button', { name: 'Remove', exact: true })).toHaveCount(0);
  });

  test('the display name is saved, and can’t be left empty', async ({ page }) => {
    await openAccount(page);
    const profile = card(page, 'Profile');
    const name = profile.getByRole('textbox', { name: /^Display name/ });
    await expect(name).toHaveValue('Charlie Reid');
    await name.fill('   ');
    await profile.getByRole('button', { name: 'Save name' }).click();
    await expect(profile.getByText('Enter a display name.')).toBeVisible();
    await name.fill('Charlie R.');
    await profile.getByRole('button', { name: 'Save name' }).click();
    await expect(profile.getByRole('alert')).toHaveText('Your name has been updated.');
    await page.reload();
    await expect(card(page, 'Profile').getByRole('textbox', { name: /^Display name/ })).toHaveValue('Charlie R.');
  });

  test('an address that bounces is named on the emails card, until it changes (docs/API.md "Bounces")', async ({ page }) => {
    await openAccount(page);
    await editStore(page, (db) => {
      db.users[0].bouncedEmail = db.users[0].email;
    });
    const emails = card(page, 'Emails we send');
    await expect(emails.getByText(/keep coming back undelivered/)).toBeVisible();
    // The switches still work
    await expect(emails.getByRole('switch', { name: /On this day/ })).toBeEnabled();
    await editStore(page, (db) => {
      db.users[0].email = 'a-new-address@myplanetview.local';
    });
    await expect(card(page, 'Emails we send').getByRole('switch', { name: /On this day/ })).toBeEnabled();
    await expect(card(page, 'Emails we send').getByText(/keep coming back undelivered/)).toHaveCount(0);
  });

  test('an unverified address can resend its link and can’t add an avatar yet', async ({ page }) => {
    await openAccount(page);
    await editStore(page, (db) => {
      db.users[0].emailVerified = false;
    });
    const profile = card(page, 'Profile');
    await expect(profile.getByText('Verify your email to add a photo.')).toBeVisible();
    await expect(profile.getByRole('button', { name: 'Upload avatar' })).toHaveAttribute('aria-disabled', 'true');

    const email = card(page, 'Email');
    await expect(email).toContainText('Your email address isn\'t verified yet.');
    await email.getByRole('button', { name: 'Resend verification email' }).click();
    await expect(email.getByRole('alert')).toHaveText('Verification email sent to test@myplanetview.local.');
    // Unverified, a new address gets the link straight away
    await expect(email.getByText('We\'ll send a link to the new address to confirm it.')).toBeVisible();
  });

  test('a new email address is checked, then confirmed from the current one first', async ({ page }) => {
    await openAccount(page);
    const email = card(page, 'Email');
    await expect(email.getByText('Your email address is verified.')).toBeVisible();
    // The address and its status as a boarding pass's fields, the status a stamp (20 Dec 2026)
    const current = email.locator('[data-account-fact="current"] dd');
    await expect(current).toHaveText('test@myplanetview.local');
    await expect(email.locator('[data-email-status]')).toHaveText('Verified');
    const field = email.getByRole('textbox', { name: /^New email address/ });
    const submit = email.getByRole('button', { name: 'Change email' });

    await submit.click();
    await expect(email.getByText('Enter your new email address.')).toBeVisible();
    await field.fill('charlie@');
    await submit.click();
    await expect(email.getByText('Enter a valid email address.')).toBeVisible();
    await field.fill('TEST@myplanetview.local');
    await submit.click();
    await expect(email.getByText('That is already your email address.')).toBeVisible();

    await field.fill('charlie@example.test');
    await submit.click();
    await expect(email.getByRole('alert')).toHaveText(
      "If no other account uses charlie@example.test, we've sent a link to test@myplanetview.local to confirm the change. After that, we'll email a link to charlie@example.test; your email changes once you click it.",
    );
    await expect(field).toHaveValue('');
    // Nothing changes until the links are followed
    await expect(current).toHaveText('test@myplanetview.local');
  });

  test('the password changes after its checks, and the new one signs in', async ({ page }) => {
    await openAccount(page);
    const password = card(page, 'Password');
    const current = password.getByLabel(/^Current password/);
    const next = password.getByLabel(/^New password/);
    const again = password.getByLabel(/^Confirm new password/);
    const submit = password.getByRole('button', { name: 'Change password' });
    await expect(password.getByRole('checkbox', { name: 'Sign out of my other devices' })).toBeChecked();

    await submit.click();
    await expect(password.getByText('Enter your current password.')).toBeVisible();
    await expect(current).toBeFocused();

    await current.fill('12345678');
    await next.fill('weak');
    await again.fill('weak');
    await submit.click();
    await expect(password.locator('#newPassword-error')).toContainText('Use 8 to 128 characters');

    await next.fill('Passport2027!');
    await again.fill('Passport2027?');
    await submit.click();
    await expect(password.getByText('Passwords do not match.')).toBeVisible();

    // The server checks the current one
    await current.fill('wrong-one');
    await again.fill('Passport2027!');
    await submit.click();
    await expect(password.getByRole('alert')).toHaveText('Invalid password');

    await current.fill('12345678');
    await submit.click();
    await expect(password.getByRole('alert')).toHaveText('Your password has been updated.');
    await expect(current).toHaveValue('');

    await signOut(page);
    await goInApp(page, '/login');
    const form = page.getByRole('region', { name: 'Login form' });
    await form.getByLabel('Email', { exact: true }).fill('test@myplanetview.local');
    await form.getByLabel('Password', { exact: true }).fill('Passport2027!');
    await form.getByRole('button', { name: 'Sign in', exact: true }).click();
    await expect(page).toHaveURL(/\/map$/);
  });

  test('deleting the account wants the password; by default the map goes to its editor and the photos stay', async ({ page }) => {
    const saved = [];
    page.on('console', (msg) => {
      if (msg.text().startsWith('[mock] leaving plan saved')) saved.push(msg.text());
    });
    await openAccount(page);
    const del = card(page, 'Delete account');
    await expect(del.getByRole('combobox', { name: `“${HOME_MAP}”` })).toHaveValue('mock-alex');
    const submit = del.getByRole('button', { name: 'Delete my account' });

    await submit.click();
    await expect(del.getByText('Enter your password to confirm.')).toBeVisible();
    await expect(page.getByRole('dialog', { name: 'Delete your account?' })).toHaveCount(0);

    // A wrong password: the confirmation, then the server's answer, and nothing deleted
    await del.getByLabel('Your password').fill('not-it');
    await submit.click();
    const confirm = page.getByRole('dialog', { name: 'Delete your account?' });
    await expect(confirm).toContainText(`“${HOME_MAP}” goes to Alex Morgan.`);
    await expect(confirm).toContainText('Your photos on other people’s maps stay there.');
    await expect(confirm).toContainText('It cannot be undone.');
    await confirm.getByRole('button', { name: 'Confirm' }).click();
    await expect(del.getByRole('alert')).toHaveText('Invalid password');
    await expect(page).toHaveURL(/\/account$/);

    // Cancelled, nothing happens
    await del.getByLabel('Your password').fill('12345678');
    await submit.click();
    await confirm.getByRole('button', { name: 'Cancel' }).click();
    await expect(confirm).toBeHidden();
    await expect(page).toHaveURL(/\/account$/);

    await submit.click();
    await confirm.getByRole('button', { name: 'Confirm' }).click();
    await expect(page).toHaveURL(/:\d+\/$/);
    expect(saved.at(-1)).toBe(
      '[mock] leaving plan saved {"maps":[{"mapId":"map-home","action":"TRANSFER","toUserId":"mock-alex"}],"leavePhotos":true}',
    );
  });
});
