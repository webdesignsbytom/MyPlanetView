import { test, expect, MOCK_STORE_KEY, openMap } from './fixtures.js';

// Challenges for almost anything (docs/history/HISTORY.md job 23; docs/API.md "Friends challenges"). The mock
// seeds one of each kind besides "Two years on the road": "The Mongol Rally crew" (a list, the
// test user's gondola ride ticked with a photo), "Most landmarks ever" (all time, the test user's
// own), "1,000 miles in 2026" (distance) and "Summer of 2025" (finished, the test user's win).

const RALLY = '/challenges/challenge-rally-crew';
const LANDMARKS = '/challenges/challenge-landmarks-ever';
const TWO_YEARS = '/challenges/challenge-two-years';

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

test.describe('Challenges for almost anything', () => {
  test('a list to do: tick a thing off with a photo from your albums, shown to everyone as proof', async ({ page }) => {
    await page.goto(RALLY);
    await expect(page.getByRole('heading', { level: 1, name: 'The Mongol Rally crew' })).toBeVisible();
    const things = page.getByRole('list', { name: 'Things to do' }).getByRole('listitem');
    await expect(things).toHaveCount(3);
    await expect(things.nth(0)).toHaveAttribute('data-challenge-thing-row', 'done');
    // A One Shot thing ticks itself from the map
    await expect(things.nth(2).locator('[data-challenge-thing-one-shot]')).toBeVisible();

    await things.nth(1).getByRole('button', { name: 'Tick off The Mongol Rally with a photo' }).click();
    const dialog = page.getByRole('dialog', { name: 'Tick off: The Mongol Rally' });
    await expect(dialog).toContainText('never where it was taken');
    await dialog.getByRole('button', { name: 'Choose from your albums' }).click();
    const picker = page.getByRole('dialog', { name: 'Choose your photos' });
    // A photo shown on the map (a hidden one can't be proof)
    await picker.locator('[data-album-photo="photo-colosseum"]').click();
    await picker.getByRole('button', { name: 'Done' }).click();
    await dialog.getByRole('textbox', { name: 'A few words (optional)' }).fill('Ulaanbaatar at last');
    await dialog.getByRole('button', { name: 'Tick it off' }).click();
    await expect(dialog).toBeHidden();

    await expect(things.nth(1)).toHaveAttribute('data-challenge-thing-row', 'done');
    const proofs = page.getByRole('list', { name: 'Photos added as proof' }).getByRole('listitem');
    await expect(proofs.first()).toContainText('You: The Mongol Rally');
    await expect(proofs.first()).toContainText('“Ulaanbaatar at last”');
    const me = page.getByRole('list', { name: 'Leaderboard' }).locator('[data-you]');
    await expect(me).toContainText('2');
  });

  test('since you last looked: the board, the list, the site bar and the map say what changed', async ({ page }) => {
    // The first look notes what was seen
    await page.goto(LANDMARKS);
    await expect(page.getByRole('list', { name: 'Leaderboard' }).getByRole('listitem')).toHaveCount(2);
    await expect(page.locator('[data-challenge-news]')).toHaveCount(0);
    await expect.poll(() => page.evaluate((key) => JSON.parse(localStorage.getItem(key)).challengeEntries.find((e) => e.challengeId === 'challenge-landmarks-ever' && e.userId === 'mock-user')?.seenAt ?? null, MOCK_STORE_KEY)).not.toBeNull();

    // Jo ticks the Colosseum "been here" (the page reloaded on the list, which never marks it seen)
    await page.goto('/challenges');
    await editStore(page, (db) => {
      db.landmarkVisits.push({ mapId: 'map-jo', landmarkId: 'lm-colosseum', createdById: 'mock-jo', createdAt: new Date().toISOString() });
      // Counted an hour and a bit ago, so the list counts it again
      const challenge = db.challenges.find((c) => c.id === 'challenge-landmarks-ever');
      challenge.countedAt = new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString();
    });

    await page.goto('/challenges');
    const row = page.locator('[data-challenge-row]').filter({ hasText: 'Most landmarks ever' });
    await expect(row.locator('[data-challenge-news-mark]')).toHaveText('New results');
    if (page.viewportSize().width >= 1200) await expect(page.locator('#site-nav [data-nav-news]')).toBeVisible();

    // The map's note, with the way to it
    await openMap(page);
    const note = page.locator('[data-challenge-note="challenge-landmarks-ever"]');
    await expect(note).toContainText('You’re 1st in Most landmarks ever');
    await note.getByRole('link', { name: 'Open the challenge' }).click();

    await expect(page.getByRole('heading', { level: 1, name: 'Most landmarks ever' })).toBeVisible();
    const news = page.locator('[data-challenge-news]');
    await expect(news).toContainText('Since you last looked');
    await expect(news).toContainText('Jo Patel: +1 landmark');
    await expect(page.getByRole('list', { name: 'Leaderboard' }).locator('[data-leaderboard-gain]')).toHaveText('+1 since you last looked');

    // Seen: the list's mark goes
    await page.goto('/challenges');
    await expect(page.locator('[data-challenge-row]').filter({ hasText: 'Most landmarks ever' }).locator('[data-challenge-news-mark]')).toHaveCount(0);

    // Your own count going up since is no news: no mark, no dot on the site bar or the Menu button
    await editStore(page, (db) => {
      const mine = db.challengeEntries.find((e) => e.challengeId === 'challenge-landmarks-ever' && e.userId === 'mock-user');
      mine.seenCounts['mock-user'] -= 1;
    });
    await page.goto('/challenges');
    await expect(page.locator('[data-challenge-row]').filter({ hasText: 'Most landmarks ever' })).toBeVisible();
    await expect(page.locator('[data-challenge-news-mark]')).toHaveCount(0);
    await expect(page.locator('[data-nav-news], [data-menu-news]')).toHaveCount(0);
  });

  test('finishing an all-time challenge: its medal celebrated once, then the result, and the win badge', async ({ page }) => {
    await page.goto(LANDMARKS);
    const settings = page.getByRole('region', { name: 'Edit the challenge' });
    await settings.getByRole('button', { name: 'Finish the challenge' }).click();
    await settings.getByRole('button', { name: 'Finish it' }).click();
    const won = page.getByRole('dialog', { name: 'You won Most landmarks ever!' });
    await expect(won).toBeVisible();
    await won.getByRole('button', { name: 'Carry on' }).click();
    await expect(won).toBeHidden();
    await expect(page.locator('[data-challenge-result="GOLD"]')).toContainText('You won!');
    // Once: the next look has no celebration
    await page.reload();
    await expect(page.locator('[data-challenge-result="GOLD"]')).toBeVisible();
    await expect(page.getByRole('dialog', { name: 'You won Most landmarks ever!' })).toHaveCount(0);
    await expect(page.getByRole('region', { name: 'Edit the challenge' })).toHaveCount(0);
  });

  test('what has no photo opens its place on your map', async ({ page }) => {
    await page.goto(TWO_YEARS);
    const unproved = page.locator('[data-challenge-unproved]');
    await expect(unproved).toContainText('1 of your countries has no photo yet');
    await unproved.getByRole('link', { name: 'Austria' }).click();
    await expect(page.getByRole('dialog', { name: 'Austria' })).toBeVisible();
  });

  test('on a wide screen what has no photo is listed in more than two columns', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(TWO_YEARS);
    const list = page.locator('[data-unproved-list]');
    await expect(list).toBeVisible();
    const columns = await list.evaluate((ul) => getComputedStyle(ul).gridTemplateColumns.split(' ').length);
    expect(columns).toBeGreaterThan(2);
  });

  test('start one of each kind: all time, your own results and a list', async ({ page }) => {
    await page.goto('/challenges');
    const start = page.getByRole('region', { name: 'Start a challenge' });
    await start.getByRole('textbox', { name: 'Title' }).fill('Most dives');
    await start.getByRole('radio', { name: /Your own results/ }).check();
    await start.getByRole('radio', { name: /All time/ }).check();
    await start.getByRole('textbox', { name: 'What’s counted' }).fill('dives');
    await start.getByRole('button', { name: 'Start it' }).click();
    await expect(page.getByRole('heading', { level: 1, name: 'Most dives' })).toBeVisible();
    await expect(page.getByText(/^Your own results: dives, all time\.$/)).toBeVisible();
    await expect(page.getByRole('button', { name: 'Add a result' })).toBeVisible();

    await page.goto('/challenges');
    await start.getByRole('textbox', { name: 'Title' }).fill('Before we’re 40');
    await start.getByRole('radio', { name: /A list to do/ }).check();
    await start.getByRole('textbox', { name: 'Thing 1' }).fill('A zipline');
    await start.getByRole('textbox', { name: 'Thing 2' }).fill('The Mongol Rally');
    await start.getByRole('button', { name: 'Start it' }).click();
    await expect(page.getByRole('heading', { level: 1, name: 'Before we’re 40' })).toBeVisible();
    await expect(page.getByRole('list', { name: 'Things to do' }).getByRole('listitem')).toHaveCount(2);
  });

  test('a race to a target you’re already past stays open while you’re alone in it', async ({ page }) => {
    await page.goto('/challenges');
    const start = page.getByRole('region', { name: 'Start a challenge' });
    await start.getByRole('textbox', { name: 'Title' }).fill('First to one landmark');
    await start.getByRole('combobox', { name: 'What it counts' }).selectOption({ label: 'Landmarks' });
    await start.getByRole('radio', { name: /All time/ }).check();
    await start.getByRole('spinbutton', { name: 'First to… (optional)' }).fill('1');
    await start.getByRole('button', { name: 'Start it' }).click();
    await expect(page.getByRole('heading', { level: 1, name: 'First to one landmark' })).toBeVisible();
    await expect(page.getByRole('list', { name: 'Leaderboard' }).getByRole('listitem')).toHaveCount(1);
    // Not finished: no result, and friends can still be invited
    await expect(page.locator('[data-challenge-result]')).toHaveCount(0);
    await expect(page.getByRole('region', { name: 'Invite friends' })).toBeVisible();
  });

  test('leaving takes the photos you added as proof with you', async ({ page }) => {
    const myProofs = () =>
      page.evaluate((key) => JSON.parse(localStorage.getItem(key)).challengeProofs.filter((p) => p.challengeId === 'challenge-rally-crew' && p.userId === 'mock-user').length, MOCK_STORE_KEY);
    await page.goto(RALLY);
    await expect(page.getByRole('list', { name: 'Photos added as proof' }).getByRole('listitem')).toHaveCount(1);
    expect(await myProofs()).toBe(1);
    await page.getByRole('button', { name: 'Leave the challenge' }).click();
    await expect(page).toHaveURL(/\/challenges$/);
    await expect.poll(myProofs).toBe(0);
  });

  test('the page answers how challenges work, one question open at a time', async ({ page }) => {
    await page.goto('/challenges');
    const questions = page.getByRole('region', { name: 'How challenges work' });
    await questions.scrollIntoViewIfNeeded();
    const what = questions.getByRole('button', { name: 'What can a challenge count?' });
    const when = questions.getByRole('button', { name: 'When are the results final?' });
    await what.click();
    await expect(what).toHaveAttribute('aria-expanded', 'true');
    await expect(questions.getByText(/^Almost anything\./)).toBeVisible();
    await when.click();
    await expect(when).toHaveAttribute('aria-expanded', 'true');
    await expect(what).toHaveAttribute('aria-expanded', 'false');
  });
});
