import { test, expect, goInApp, signOut } from './fixtures.js';

// Friends challenges (docs/API.md, "Friends challenges"). The mock seeds "Two years on the
// road" (countries been to in 2025–2026), started by Sam, with the test user (3: France, Italy
// and Austria, two with a photo) and Jo (1: Portugal) in; and one of each other kind (docs/history/HISTORY.md
// job 23: challengeKinds.spec.js). Names and counts only.

const SEEDED = 'Two years on the road';
const SEEDED_LINK = '/challenges/join/CHA2-YR5R-DTRP';
// The seeded challenge runs to the end of 2026: joining it is only possible until then
const seededRunning = () => Date.now() < Date.parse('2027-01-01T00:00:00Z');

// Notes whether `text` ever shows on the page from now on (a spinner's words)
async function watchForText(page, text) {
  await page.evaluate((words) => {
    window.__sawText = document.body.textContent.includes(words);
    new MutationObserver(() => {
      if (document.body.textContent.includes(words)) window.__sawText = true;
    }).observe(document.body, { childList: true, subtree: true, characterData: true });
  }, text);
}
const sawText = (page) => page.evaluate(() => window.__sawText);
// The list kept for the visit (hooks/useMyChallenges.js), read from the page's own panel cache
const keptChallenges = (page) =>
  page.evaluate(async () => (await import('/src/utils/data/panelCache.js')).recall('my-challenges', Infinity)?.map((c) => c.title) ?? null);

test.describe('Friends challenges', () => {
  // 14 Dec 2026, the user's wish: loaded in the background once signed in, remembered for the
  // visit, no spinner every time the page opens, but a quiet check for changes
  test('your challenges load in the background once signed in, and the page opens with them, no spinner', async ({ page }) => {
    await page.goto('/about');
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    await expect.poll(() => keptChallenges(page)).toContain(SEEDED);
    await watchForText(page, 'Loading your challenges…');
    await page.locator('#site-nav').getByRole('link', { name: 'Challenges' }).click();
    const list = page.getByRole('region', { name: 'Your challenges' });
    await expect(list).toContainText('You: 3 countries · 1st of 3');
    expect(await sawText(page)).toBe(false);

    // A challenge started is in the list the next time it opens, still with no spinner
    const start = page.getByRole('region', { name: 'Start a challenge' });
    await start.getByRole('textbox', { name: 'Title' }).fill('Summer of landmarks');
    await start.getByRole('button', { name: 'Start it' }).click();
    await expect(page.getByRole('heading', { level: 1, name: 'Summer of landmarks' })).toBeVisible();
    await expect.poll(() => keptChallenges(page)).toContain('Summer of landmarks');
    await watchForText(page, 'Loading your challenges…');
    await page.locator('#site-nav').getByRole('link', { name: 'Challenges' }).click();
    await expect(list.getByRole('link', { name: 'Summer of landmarks' })).toBeVisible();
    await expect(list.getByRole('link', { name: SEEDED })).toBeVisible();
    expect(await sawText(page)).toBe(false);
  });

  // 21 Dec 2026, the user's wish: "two images just like the about page hero, with the stamps. above
  // the questions on the challenges page"
  test('two photos with their stamps sit between Vs mode and the questions', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/challenges');
    await expect(page.getByRole('heading', { level: 1, name: 'Challenges' })).toBeVisible();
    const band = page.locator('[data-challenges-band-prints]');
    await band.scrollIntoViewIfNeeded();
    const prints = band.locator('[data-challenges-band-print] img');
    await expect(prints).toHaveCount(2);
    // The page's own photos (21 Dec 2026, the user's word: no other page's)
    await expect(band.locator('[data-challenges-band-print]').nth(0)).toHaveAttribute('data-challenges-band-print', 'brussels-marathon');
    await expect(band.locator('[data-challenges-band-print]').nth(1)).toHaveAttribute('data-challenges-band-print', 'mountain-snowboarder');
    // Both loaded once near the screen
    await expect.poll(() => prints.evaluateAll((imgs) => imgs.every((img) => img.complete && img.naturalWidth > 0))).toBe(true);
    // Under Vs mode, over the questions
    const vs = await page.getByRole('region', { name: 'Vs mode' }).boundingBox();
    const box = await band.boundingBox();
    const questions = await page.locator('[data-challenge-questions]').boundingBox();
    expect(box.y).toBeGreaterThanOrEqual(vs.y + vs.height);
    expect(box.y + box.height).toBeLessThanOrEqual(questions.y);
    // Four stamps, two postmarks and two country stamps (22 Dec 2026), each inside the screen, and
    // nothing wider than it
    await expect(band.locator('[data-challenges-band-postmark]')).toHaveCount(2);
    const stamps = band.locator('[data-challenges-band-postmark], [data-challenges-band-stamp]');
    await expect(stamps).toHaveCount(4);
    // Vienna's a hexagon, Brussels' a rosette (23 Dec 2026), and the top's brown "The great
    // adventure" shows on a phone and a large screen
    await expect(band.locator('[data-challenges-band-stamp="AT"] polygon')).toHaveCount(2);
    await expect(page.locator('[data-challenges-postmark="adventure"]')).toBeVisible();
    for (const stamp of await stamps.all()) {
      const spot = await stamp.boundingBox();
      expect(spot.x).toBeGreaterThanOrEqual(0);
      expect(spot.x + spot.width).toBeLessThanOrEqual(page.viewportSize().width);
    }
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  });

  // 19 Dec 2026, the user's wish: "a header like about, a form like the bucket list", Vs mode
  // with "a bg vs mode stamp like our company stamp on the contact page. and a proper button"
  test('the page: About’s top, the boarding pass, Vs mode’s stamp and button, and no sideways scroll', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/challenges');
    await expect(page.getByRole('heading', { level: 1, name: 'Challenges' })).toBeVisible();
    const hero = page.locator('[data-challenges-hero]');
    await expect(hero.locator('[data-challenges-print] img')).toHaveCount(4);
    await expect(page.getByRole('region', { name: 'Start a challenge' }).locator('[data-boarding-pass]')).toBeVisible();
    // Nothing wider than the screen, the title's one long word included
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
    const title = await page.getByRole('heading', { level: 1 }).boundingBox();
    expect(title.x).toBeGreaterThanOrEqual(0);
    expect(title.x + title.width).toBeLessThanOrEqual(page.viewportSize().width);

    // Vs mode: its stamp behind the card and the burgundy button
    const vs = page.getByRole('region', { name: 'Vs mode' });
    await vs.scrollIntoViewIfNeeded();
    await expect(vs.locator('[data-vs-stamp]')).toBeVisible();
    const open = vs.getByRole('link', { name: 'Open Vs mode' });
    await expect(open).toHaveCSS('border-radius', '999px');
    await open.click();
    await expect(page).toHaveURL(/\/travel-showdown$/);

    // Back on the list, a press anywhere on a challenge's card opens it
    // (a press on its words: the title's link covers the card, so they're never the target)
    await page.goBack();
    const yourCount = page.locator('[data-challenge-row]').filter({ hasText: SEEDED }).getByText(/^You: /);
    await yourCount.scrollIntoViewIfNeeded();
    const spot = await yourCount.boundingBox();
    await page.mouse.click(spot.x + spot.width / 2, spot.y + spot.height / 2);
    await expect(page.getByRole('heading', { level: 1, name: SEEDED })).toBeVisible();
    await expect(page.locator('[data-challenges-hero]')).toContainText('On now');
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  });

  // 19 Dec 2026, the user's wish: "why does a page need a loading spinner at all. they should just
  // load and then wait for the stuff to populate"
  test('a challenge opened from the list draws at once, its title from the list, and opens whole the next time', async ({ page }) => {
    await page.goto('/challenges');
    const list = page.getByRole('region', { name: 'Your challenges' });
    await expect(list).toContainText('You: 3 countries · 1st of 3');
    await watchForText(page, 'Opening the challenge…');
    await list.getByRole('link', { name: SEEDED }).click();
    await expect(page.getByRole('heading', { level: 1, name: SEEDED })).toBeVisible();
    await expect(page.getByRole('list', { name: 'Leaderboard' }).getByRole('listitem')).toHaveCount(3);
    await expect(page.locator('[data-list-loading]')).toHaveCount(0);
    expect(await sawText(page)).toBe(false);

    // Back to the list and in again: the whole challenge at once, the leaderboard never loading
    await page.locator('#site-nav').getByRole('link', { name: 'Challenges' }).click();
    await expect(list).toContainText('You: 3 countries · 1st of 3');
    await watchForText(page, 'Loading the leaderboard…');
    await list.getByRole('link', { name: SEEDED }).click();
    await expect(page.getByRole('list', { name: 'Leaderboard' }).getByRole('listitem')).toHaveCount(3);
    expect(await sawText(page)).toBe(false);
  });

  test('the list and a leaderboard: names and counts, you marked', async ({ page }) => {
    await page.goto('/challenges');
    await expect(page.getByRole('heading', { level: 1, name: 'Challenges' })).toBeVisible();
    const list = page.getByRole('region', { name: 'Your challenges' });
    await expect(list).toContainText('You: 3 countries · 1st of 3');
    await list.getByRole('link', { name: SEEDED }).click();

    await expect(page.getByRole('heading', { level: 1, name: SEEDED })).toBeVisible();
    const board = page.getByRole('list', { name: 'Leaderboard' }).getByRole('listitem');
    // How much of each score has a photo (docs/history/HISTORY.md job 23)
    await expect(board).toHaveText([
      /^1st\s*Charlie Reid \(you\)\s*2 with a photo\s*3\s*countries$/,
      /^2nd\s*Jo Patel\s*All with a photo\s*1\s*country$/,
      /^3rd\s*Sam Rivers\s*Started it\s*0\s*countries$/,
    ]);
    // 1st and 2nd wear their medals; 3rd with nought counted has none, just its place in a ring
    await expect(board.nth(0)).toHaveAttribute('data-leaderboard-row', 'gold');
    await expect(board.nth(1)).toHaveAttribute('data-leaderboard-row', 'silver');
    await expect(board.nth(2)).toHaveAttribute('data-leaderboard-row', 'rest');
    await expect(board.nth(0).locator('img[data-medal-art="gold"]')).toBeVisible();
    await expect(board.nth(2).locator('[data-medal-art]')).toHaveCount(0);
    await expect(page.getByRole('region', { name: 'Your map' })).toContainText("Counting “Charlie & Alex's travels”");
    // Not the starter: no changes, but leaving
    await expect(page.getByRole('region', { name: 'Edit the challenge' })).toHaveCount(0);
    await expect(page.getByRole('button', { name: 'Leave the challenge' })).toBeVisible();
  });

  // 24 Dec 2026, the user's wish: the medal under the status stamp made a finished challenge's
  // ticket too tall; on a phone it sits in the middle of the stub's strip before the barcode, on
  // a big screen right after the name
  test('a finished challenge’s medal: in the stub’s middle on a phone, after the name on a big screen, the ticket no taller', async ({ page }) => {
    await page.setViewportSize({ width: 400, height: 900 });
    await page.goto('/challenges');
    const list = page.getByRole('region', { name: 'Your challenges' });
    const finished = list.locator('[data-challenge-row]').filter({ hasText: 'Summer of 2025' });
    const plain = list.locator('[data-challenge-row]').filter({ hasText: SEEDED });
    await finished.scrollIntoViewIfNeeded();
    const inStub = finished.locator('[data-medal-place="stub"] img[data-medal-art="gold"]');
    const afterName = finished.locator('[data-medal-place="title"] img[data-medal-art="gold"]');
    await expect(inStub).toBeVisible();
    await expect(afterName).toBeHidden();
    // Between the number and the barcode, near the strip's middle
    const box = (locator) => locator.boundingBox();
    const [stub, medal, barcode] = await Promise.all([box(finished.locator('[data-tear-off]')), box(inStub), box(finished.locator('[data-barcode]'))]);
    expect(medal.y + medal.height / 2).toBeGreaterThan(stub.y);
    expect(medal.y + medal.height).toBeLessThan(stub.y + stub.height);
    expect(medal.x + medal.width).toBeLessThan(barcode.x);
    expect(Math.abs(medal.x + medal.width / 2 - (stub.x + stub.width / 2))).toBeLessThan(4);

    await page.setViewportSize({ width: 1280, height: 900 });
    await finished.scrollIntoViewIfNeeded();
    await expect(afterName).toBeVisible();
    await expect(inStub).toBeHidden();
    const [title, onTitle] = await Promise.all([box(finished.locator('h3')), box(afterName)]);
    expect(onTitle.x).toBeGreaterThan(title.x + title.width - 1);
    expect(onTitle.x - (title.x + title.width)).toBeLessThan(20);
    // As tall as a ticket with no medal
    expect((await box(finished)).height).toBe((await box(plain)).height);
  });

  test('start one, change it and delete it', async ({ page }) => {
    await page.goto('/challenges');
    const start = page.getByRole('region', { name: 'Start a challenge' });
    await start.getByRole('textbox', { name: 'Title' }).fill('Landmark race');
    await start.getByRole('combobox', { name: 'What it counts' }).selectOption({ label: 'Landmarks' });
    await start.getByRole('spinbutton', { name: 'First to… (optional)' }).fill('10');
    await start.getByRole('button', { name: 'Start it' }).click();

    await expect(page.getByRole('heading', { level: 1, name: 'Landmark race' })).toBeVisible();
    await expect(page.getByText(/^Landmarks, .+\. First to 10\.$/)).toBeVisible();
    const board = page.getByRole('list', { name: 'Leaderboard' }).getByRole('listitem');
    await expect(board).toHaveCount(1);
    await expect(board.first()).toContainText('Charlie Reid (you)');
    // The link to send friends
    await expect(page.getByRole('textbox', { name: 'Join link' })).toHaveValue(/\/challenges\/join\/[2-9A-Z]{4}-[2-9A-Z]{4}-[2-9A-Z]{4}$/);
    // The starter can't leave, only delete
    await expect(page.getByRole('button', { name: 'Leave the challenge' })).toHaveCount(0);

    const settings = page.getByRole('region', { name: 'Edit the challenge' });
    // What it counts stays as made: said, never a field
    await expect(settings.getByRole('combobox', { name: 'What it counts' })).toHaveCount(0);
    await expect(settings.locator('[data-challenge-counts-fixed]')).toContainText('Landmarks, between two dates');
    await settings.getByRole('textbox', { name: 'Title' }).fill('Landmark race 2');
    await settings.getByRole('button', { name: 'Save changes' }).click();
    await expect(page.getByRole('heading', { level: 1, name: 'Landmark race 2' })).toBeVisible();

    await settings.getByRole('button', { name: 'Delete Landmark race 2' }).click();
    await settings.getByRole('button', { name: 'Delete it' }).click();
    await expect(page).toHaveURL(/\/challenges$/);
    await expect(page.getByRole('region', { name: 'Your challenges' }).getByRole('link', { name: 'Landmark race 2' })).toHaveCount(0);
  });

  test('leave, then join again by its link, choosing the map that counts', async ({ page }) => {
    test.skip(!seededRunning(), 'the seeded challenge has finished');
    await page.goto('/challenges');
    await page.getByRole('link', { name: SEEDED }).click();
    await page.getByRole('button', { name: 'Leave the challenge' }).click();
    await expect(page).toHaveURL(/\/challenges$/);
    const list = page.getByRole('region', { name: 'Your challenges' });
    // Gone from the list; the seed's other challenges stay
    await expect(list.getByRole('link', { name: 'Most landmarks ever' })).toBeVisible();
    await expect(list.getByRole('link', { name: SEEDED })).toHaveCount(0);

    await page.goto(SEEDED_LINK);
    await expect(page.getByRole('heading', { level: 1, name: SEEDED })).toBeVisible();
    await expect(page.getByText('Started by Sam Rivers, 2 people in')).toBeVisible();
    await expect(page.getByRole('combobox', { name: 'The map that counts for you' })).toHaveValue('map-home');
    await page.getByRole('button', { name: 'Join the challenge' }).click();
    await expect(page.getByRole('list', { name: 'Leaderboard' }).getByRole('listitem')).toHaveCount(3);
    await expect(page).toHaveURL(/\/challenges\/challenge-two-years$/);
  });

  test('a join link signed out asks to sign in; someone already in goes to its page', async ({ page }) => {
    await page.goto(SEEDED_LINK);
    await expect(page).toHaveURL(/\/challenges\/challenge-two-years$/);
    // Signed out (a page load would sign the mock in again: move within the app)
    await signOut(page);
    await goInApp(page, SEEDED_LINK);
    await expect(page.getByRole('heading', { level: 1, name: SEEDED })).toBeVisible();
    if (seededRunning()) await expect(page.getByRole('link', { name: 'Sign in to join' })).toBeVisible();
    else await expect(page.getByText('This challenge has finished.')).toBeVisible();
    await goInApp(page, '/challenges/join/AAAA-AAAA-AAAA');
    await expect(page.getByText("That challenge link doesn't work. Ask for a new one.")).toBeVisible();
  });
});
