import { test, expect, HOME_MAP, MOCK_STORE_KEY, goInApp, openMap, openStats, signOut } from './fixtures.js';

// Vs mode (26 Nov 2026, the user's wish: "connect to another account and have all your stats and
// badges compared ... gold silver bronze ratings for top people"; at most 8 people; docs/API.md
// "Vs mode"). The mock seeds "Who has travelled most?", started by the test user with Sam and Jo
// in (the test user 10 golds, Sam 8 silvers, Jo 2 silvers and 6 bronzes), and Sam's crew, which
// the test user isn't in (its link: SAMC-RW22-VS88).

const SEEDED = 'Who has travelled most?';
const SAMS_LINK = '/travel-showdown/join/SAMC-RW22-VS88';
const table = (page) => page.getByRole('table', { name: 'The medal table' });
// Leaving the map: on the dev server the next page's code waited behind the map's idle
// preloads (each landmark model's picture was a module of its own there, about 1,770), which
// took 7 to 10 s (26 Nov 2026). The list names them by address since 14 Dec 2026; the longer
// wait stays as room for a slow machine.
const AFTER_THE_MAP = { timeout: 30_000 };

test.describe('Vs mode', () => {
  test('the statistics lead to it; the medal table, every category and the badges', async ({ page }) => {
    await openMap(page);
    await openStats(page);
    await page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('link', { name: 'VS mode', exact: true }).click();
    await expect(page).toHaveURL(/\/travel-showdown$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Vs mode' })).toBeVisible(AFTER_THE_MAP);
    const list = page.getByRole('region', { name: 'Your comparisons' });
    // Each a ticket, who's in it and who started it as its fields (21 Dec 2026, the challenges list's look)
    const ticket = list.locator('li[data-vs-group]').first();
    await expect(ticket).toHaveClass(/stub-ticket/);
    await expect(ticket.locator('[data-vs-field="people"] dd')).toHaveText('3 of 8');
    await expect(ticket.locator('[data-vs-field="started"] dd')).toHaveText('You');
    await list.getByRole('link', { name: SEEDED }).click();

    await expect(page.getByRole('heading', { level: 1, name: SEEDED })).toBeVisible();
    await expect(page.getByText('You’re 1st of 3: 10 gold.')).toBeVisible();
    await expect(table(page).locator('tbody tr')).toHaveText([
      /^1st\s*Charlie Reid \(you\)\s*10\s*0\s*0$/,
      /^2nd\s*Sam Rivers\s*0\s*8\s*0$/,
      /^3rd\s*Jo Patel\s*0\s*2\s*6$/,
    ]);
    // Three people: each category ranked, a tie sharing its medal
    const landmarks = page.getByRole('region', { name: 'Landmarks stamped' });
    await expect(landmarks.getByRole('listitem')).toHaveText([/^1st\s*Charlie Reid \(you\)\s*24/, /^2nd\s*Jo Patel\s*1/, /^2nd\s*Sam Rivers\s*1/]);
    await expect(landmarks.getByRole('img', { name: 'Silver' })).toHaveCount(2);
    await expect(page.getByRole('region', { name: 'Distance travelled' })).toContainText('101,211 km');
    await expect(page.locator('[data-vs-category]')).toHaveCount(10);
    await expect(page.locator('[data-vs-badge]').first()).toBeVisible();
    await expect(page.getByRole('textbox', { name: 'Join link' })).toHaveValue(/\/travel-showdown\/join\/VS22-FRND-8MAX$/);
    await expect(page.getByText(/^3 of 8 in\./)).toBeVisible();
  });

  // 21 Dec 2026, the user's wish: "need the back to map page cta at the bottom of this page"
  test('both pages end with the banner back to the map', async ({ page }) => {
    await page.goto('/travel-showdown');
    await expect(page.getByRole('heading', { level: 1, name: 'Vs mode' })).toBeVisible(AFTER_THE_MAP);
    let banner = page.locator('section[data-call-to-action]');
    await banner.scrollIntoViewIfNeeded();
    await expect(banner.getByRole('heading', { level: 2, name: 'Back to your map' })).toBeVisible();
    await expect(banner.getByRole('link', { name: 'Go to your My Planet View map' })).toHaveAttribute('href', '/map');
    // Last in the content, after the start form
    await expect(page.locator('[data-vs-content] > :last-child')).toHaveAttribute('data-call-to-action', '');

    // A comparison's: to the map that counts for you there
    await page.getByRole('region', { name: 'Your comparisons' }).getByRole('link', { name: SEEDED }).click();
    await expect(page.getByRole('heading', { level: 1, name: SEEDED })).toBeVisible();
    banner = page.locator('section[data-call-to-action]');
    await banner.scrollIntoViewIfNeeded();
    await expect(banner.getByRole('heading', { level: 2, name: 'Back to the map' })).toBeVisible();
    await expect(banner).toContainText(`Your numbers here come from ${HOME_MAP}.`);
    await banner.getByRole('link', { name: `Go to ${HOME_MAP}` }).click();
    await expect(page).toHaveURL(/\/maps\/map-home$/);
  });

  // 19 Dec 2026, the user's wish: "like the bucket list page, but with text in the center and a
  // image either side of travellers having fun somewhere beautiful"; two either side since 21 Dec
  // 2026 ("make it 4 images in both")
  test('its top: the words in the middle, two prints either side, two rows of two under them on a phone', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/travel-showdown');
    const hero = page.locator('[data-vs-hero]');
    const title = hero.getByRole('heading', { level: 1, name: 'Vs mode' });
    await expect(title).toBeVisible();
    await expect(hero).toContainText('They see names and numbers, never your map.');
    const prints = hero.locator('[data-vs-print]');
    await expect(prints).toHaveCount(4);
    // The trophies in the medals' place (21 Dec 2026, the user's wish), drawn
    const trophies = hero.locator('[data-vs-print="trophies-and-medals"]');
    await expect(trophies).toBeVisible();
    await expect.poll(() => trophies.locator('img').evaluate((img) => img.naturalWidth)).toBeGreaterThan(0);
    const boxes = await Promise.all([0, 1, 2, 3].map((at) => prints.nth(at).boundingBox()));
    const words = await title.boundingBox();
    const middle = (box) => box.x + box.width / 2;
    const [leftTop, leftLow, rightTop, rightLow] = boxes;
    if (test.info().project.name === 'phone') {
      // Two rows of two under the words, the left side's on the left
      for (const box of boxes) expect(box.y).toBeGreaterThan(words.y + words.height);
      expect(middle(leftTop)).toBeLessThan(middle(rightTop));
      expect(middle(leftLow)).toBeLessThan(middle(rightLow));
      expect(leftLow.y).toBeGreaterThan(leftTop.y);
      expect(rightLow.y).toBeGreaterThan(rightTop.y);
    } else {
      // Two either side of the words, the lower one under the top one
      for (const box of [leftTop, leftLow]) expect(middle(box)).toBeLessThan(words.x);
      for (const box of [rightTop, rightLow]) expect(middle(box)).toBeGreaterThan(words.x + words.width);
      expect(leftLow.y).toBeGreaterThan(leftTop.y);
      expect(rightLow.y).toBeGreaterThan(rightTop.y);
      expect(leftTop.y).toBeLessThan(words.y + words.height);
    }
    // Every stamp on the screen, over the prints
    for (const stamp of await hero.locator('[data-vs-postmark], [data-vs-stamp]').all()) await expect(stamp).toBeVisible();
    // Bangkok's a double rectangle, not a second oval (23 Dec 2026)
    await expect(hero.locator('[data-vs-stamp="TH"] rect')).toHaveCount(2);
    // The cards under the top, as wide as before
    const cards = page.locator('[data-vs-content]');
    expect((await cards.boundingBox()).y).toBeGreaterThan(Math.max(...boxes.map((box) => box.y + box.height)) - 40);
  });

  test('your medals as a picture to share', async ({ page }) => {
    await page.goto('/travel-showdown/vs-friends');
    await page.getByRole('button', { name: 'Share a picture' }).click();
    const dialog = page.getByRole('dialog', { name: 'Share your medals' });
    await expect(dialog).toBeVisible();
    await expect(dialog.getByRole('textbox', { name: 'Words to go with it' })).toHaveValue(/^1st place in “Who has travelled most\?”: 10 gold\./);
    await expect(dialog.locator('img')).toBeVisible();
  });

  test('start one, rename it, re-link it and delete it', async ({ page }) => {
    await page.goto('/travel-showdown');
    const start = page.getByRole('region', { name: 'Start a comparison' });
    await start.getByRole('textbox', { name: 'Title' }).fill('The gang');
    await expect(start.getByRole('combobox', { name: 'The map that counts for you' })).toHaveValue('map-home');
    await start.getByRole('button', { name: 'Start the comparison' }).click();

    await expect(page.getByRole('heading', { level: 1, name: 'The gang' })).toBeVisible();
    await expect(page.getByText('Your numbers so far. Medals come once a friend joins.')).toBeVisible();
    await expect(table(page).locator('tbody tr')).toHaveCount(1);
    await expect(page.getByRole('button', { name: 'Share a picture' })).toHaveCount(0);
    const link = page.getByRole('textbox', { name: 'Join link' });
    const first = await link.inputValue();
    expect(first).toMatch(/\/travel-showdown\/join\/[2-9A-Z]{4}-[2-9A-Z]{4}-[2-9A-Z]{4}$/);
    // The starter can't leave, only delete
    await expect(page.getByRole('button', { name: 'Leave the comparison' })).toHaveCount(0);

    const invite = page.getByRole('region', { name: 'Bring your friends' });
    await invite.getByRole('button', { name: 'Make a new link' }).click();
    await invite.getByRole('button', { name: 'Make a new link' }).first().click();
    await expect(link).not.toHaveValue(first);

    // On the site's boarding pass since 21 Dec 2026, as a challenge's "Edit the challenge"
    const settings = page.getByRole('region', { name: 'Edit the comparison' });
    await settings.getByRole('textbox', { name: 'Title' }).fill('The gang of eight');
    await settings.getByRole('button', { name: 'Save changes' }).click();
    await expect(page.getByRole('heading', { level: 1, name: 'The gang of eight' })).toBeVisible();
    await settings.getByRole('button', { name: 'Delete the comparison' }).click();
    await settings.getByRole('button', { name: 'Delete it' }).click();
    await expect(page).toHaveURL(/\/travel-showdown$/);
    await expect(page.getByRole('region', { name: 'Your comparisons' }).getByRole('link', { name: 'The gang of eight' })).toHaveCount(0);
  });

  test('join a friend’s by its link, then leave', async ({ page }) => {
    await page.goto(SAMS_LINK);
    await expect(page.getByRole('heading', { level: 1, name: 'Sam’s crew' })).toBeVisible();
    await expect(page.getByText(/Sam Rivers wants to compare travels/)).toBeVisible();
    await expect(page.getByText(/2 people are in so far, 8 at most\./)).toBeVisible();
    await page.getByRole('button', { name: 'Join the comparison' }).click();
    await expect(page).toHaveURL(/\/travel-showdown\/vs-sams-crew$/);
    await expect(table(page).locator('tbody tr')).toHaveCount(3);
    // Opening the link again goes straight to it
    await goInApp(page, SAMS_LINK);
    await expect(page).toHaveURL(/\/travel-showdown\/vs-sams-crew$/);
    await page.getByRole('button', { name: 'Leave the comparison' }).click();
    await expect(page).toHaveURL(/\/travel-showdown$/);
    await expect(page.getByRole('region', { name: 'Your comparisons' }).getByRole('link', { name: 'Sam’s crew' })).toHaveCount(0);
  });

  // 19 Dec 2026, the user's wish: an address that says what it is. A join link sent before still
  // opens, at the new address (the hosts send a 301 first; this is the app's own way there)
  test('an old /vs join link and page open at their new address', async ({ page }) => {
    await page.goto('/vs/join/SAMC-RW22-VS88?utm_source=chat');
    await expect(page).toHaveURL(/\/travel-showdown\/join\/SAMC-RW22-VS88\?utm_source=chat$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Sam’s crew' })).toBeVisible();
    await goInApp(page, '/vs');
    await expect(page).toHaveURL(/\/travel-showdown$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Vs mode' })).toBeVisible();
  });

  test('two people head to head', async ({ page }) => {
    await page.goto('/travel-showdown/vs-friends');
    await expect(page.getByRole('heading', { level: 1, name: SEEDED })).toBeVisible();
    // Jo leaves (in the saved demo data, read again on the reload), so it's the test user and Sam
    await page.evaluate((key) => {
      const db = JSON.parse(localStorage.getItem(key));
      db.vsMembers = db.vsMembers.filter((m) => !(m.groupId === 'vs-friends' && m.userId === 'mock-jo'));
      localStorage.setItem(key, JSON.stringify(db));
    }, MOCK_STORE_KEY);
    await page.reload();
    await expect(page.locator('[data-vs-head-to-head]')).toBeVisible();
    await expect(page.getByText('Head to head')).toBeVisible();
    await expect(page.getByRole('region', { name: 'Countries', exact: true })).toContainText(/20.*4/);
  });

  test('a join link signed out asks to sign in; a broken one says so', async ({ page }) => {
    await page.goto('/travel-showdown');
    await signOut(page);
    await goInApp(page, SAMS_LINK);
    await expect(page.getByRole('heading', { level: 1, name: 'Sam’s crew' })).toBeVisible();
    await expect(page.getByRole('link', { name: 'Sign in to join' })).toBeVisible();
    await goInApp(page, '/travel-showdown/join/AAAA-AAAA-AAAA');
    await expect(page.getByText("That link doesn't work. Ask for a new one.")).toBeVisible();
  });
});
