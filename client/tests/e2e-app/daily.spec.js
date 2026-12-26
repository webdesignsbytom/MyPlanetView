import { test, expect, goInApp, signOut } from './fixtures.js';
import { MAP_SETTINGS_STORAGE_KEY } from '../../src/utils/map/mapSettings.js';

// The daily landmark (9 Dec 2026, the user's wish, docs/history/HISTORY.md job 16): one 3D model a day,
// its country guessed in six tries, a result in squares to paste into chats. Landmark #1 (9 Dec
// 2026, UTC) is Verla Mill in Finland; #2 (10 Dec) the Orkhon Valley in Mongolia. Plays are kept
// in the browser, so each test starts with none. On a phone too: there the open list of countries
// covered the Guess button while it sat under the box.

const DAY_ONE = new Date('2026-12-09T12:00:00Z');
const DAY_TWO = new Date('2026-12-10T12:00:00Z');
// The models' list (885 models) loads with the game; room for a slow machine
const LOADS = { timeout: 60_000 };

const guess = async (page, name) => {
  await page.getByRole('combobox', { name: 'Which country is it in?' }).fill(name);
  await page.getByRole('button', { name: 'Guess', exact: true }).click();
};

// The unit chosen in the map's Settings, kept in this browser (the mock's profile has none)
const chooseUnit = (page, distanceUnit) =>
  page.addInitScript(
    ([key, unit]) => {
      const saved = JSON.parse(localStorage.getItem(key) || '{}') || {};
      localStorage.setItem(key, JSON.stringify({ ...saved, distanceUnit: unit }));
    },
    [MAP_SETTINGS_STORAGE_KEY, distanceUnit],
  );

const openDaily = async (page) => {
  await page.goto('/daily-landmark-game');
  await expect(page.getByRole('heading', { level: 1, name: 'The daily landmark' })).toBeVisible(LOADS);
  await expect(page.getByAltText('Today’s landmark, a little 3D model')).toBeVisible(LOADS);
  // The loading stamp stands in for the model until its picture has loaded, then goes (20 Dec 2026,
  // the user's wish)
  await expect(page.locator('[data-daily-model-picture]')).toHaveAttribute('data-daily-model-picture', 'loaded', LOADS);
  await expect(page.locator('[data-daily-model-picture] [data-picture-loading]')).toHaveCount(0);
};

test('a day won: the guesses, the result to copy and share, and the landmark ticked on your map', { tag: '@phone' }, async ({ page }) => {
  await page.clock.setFixedTime(DAY_ONE);
  await chooseUnit(page, 'km');
  await openDaily(page);
  // No empty rows for the tries to come: the field says how many are left
  await expect(page.locator('[data-daily-guess]')).toHaveCount(0);
  await expect(page.getByText('6 guesses left')).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Today’s landmark' })).toBeVisible();
  // Never named while it's played
  await expect(page.locator('main')).not.toContainText('Verla Mill');
  // The card's top (the user's drawing): "Guess the country" beside "Today's landmark", never a number; the record shows
  // from the first look, beside the guess box on a wide screen and under it on a phone
  await expect(page.locator('[data-daily-header]')).toHaveText('Guess the countryToday’s landmark');
  const playSide = page.locator('[data-daily-side="play"]');
  await expect(playSide.locator('[data-daily-stats] dd')).toHaveText(['0', '0', '0', '0']);
  await expect(playSide.locator('[data-daily-guess-form]')).toBeVisible();

  // Chosen from the list with the keyboard, then guessed
  const box = page.getByRole('combobox', { name: 'Which country is it in?' });
  await box.fill('swe');
  await expect(page.locator('[data-daily-option]').first()).toHaveAttribute('data-daily-option', 'SE');
  await box.press('ArrowDown');
  await box.press('Enter');
  await expect(box).toHaveValue('Sweden');
  await page.getByRole('button', { name: 'Guess', exact: true }).click();
  const sweden = page.locator('[data-daily-guess="SE"]');
  await expect(sweden).toHaveAttribute('data-correct', 'false');
  // In the unit chosen alone, the way an arrow (the landmark is east of Sweden)
  await expect(sweden.locator('[data-daily-distance]')).toHaveText(/^[\d,]+ km away, to the east$/);
  await expect(sweden).not.toContainText('miles');
  await expect(sweden.locator('[data-daily-way]')).toHaveAttribute('data-daily-way', 'E');
  await expect(page.getByText('5 guesses left')).toBeVisible();
  // A miss in the site's blue button's colours (21 Dec 2026, the user's wish: the guesses didn't
  // stand out): the raised navy, lit from the top, a muted gold edge, cream words
  const look = (row) =>
    row.evaluate((el) => {
      const style = getComputedStyle(el);
      return { edge: style.borderTopColor, fill: style.backgroundImage, ink: style.color };
    });
  const missLook = await look(sweden);
  expect(missLook.edge).toBe('rgb(185, 148, 79)');
  expect(missLook.fill).toContain('rgb(12, 55, 98)');
  expect(missLook.ink).toBe('rgb(255, 237, 201)');

  await guess(page, 'Finland');
  const result = page.locator('[data-daily-result]');
  await expect(result).toHaveAttribute('data-daily-result', 'won');
  // The right one in the gold button's colours, navy words, ticked
  const finland = page.locator('[data-daily-guess="FI"]');
  await expect(finland.locator('[data-daily-right]')).toHaveText('Right!');
  const rightLook = await look(finland);
  expect(rightLook.edge).toBe('rgb(255, 218, 132)');
  expect(rightLook.fill).toContain('rgb(237, 189, 100)');
  expect(rightLook.ink).toBe('rgb(3, 29, 55)');
  await expect(result.getByRole('heading', { name: 'You got it in 2!' })).toBeVisible();
  await expect(page.locator('[data-daily-answer]')).toHaveText('It’s Verla Mill, in Finland.');
  await expect(page.locator('[data-daily-share-text]')).toContainText('Daily landmark, 9 Dec 2026: 2/6');
  await expect(page.locator('[data-daily-stats]')).toContainText('Played1');
  // The record as a postmark (21 Dec 2026, the user's wish), on a phone too: each figure in its
  // quarter of the inner ring (Played top left, Won top right, Streak bottom left, Best streak
  // bottom right), wholly inside the dashed ring (60 from the middle, at 100, 100) and clear of
  // the cross through the middle; and the ring's words clear of the dots between them
  const stamp = await page.locator('[data-daily-stats] svg').evaluate((svg) => {
    const figures = [...svg.querySelectorAll('[data-stamp-figure]')].map((text) => {
      const b = text.getBBox();
      // The digits' own height, not the line's: the middle half of the box
      const [top, bottom] = [b.y + b.height * 0.25, b.y + b.height * 0.75];
      const corners = [
        [b.x, top],
        [b.x + b.width, top],
        [b.x, bottom],
        [b.x + b.width, bottom],
      ];
      return {
        key: text.dataset.stampFigure,
        across: Math.sign(b.x + b.width / 2 - 100),
        down: Math.sign(top + (bottom - top) / 2 - 100),
        inside: corners.every(([x, y]) => Math.hypot(x - 100, y - 100) < 60),
        clearOfCross: b.x > 100 || b.x + b.width < 100,
      };
    });
    const dots = [...svg.querySelectorAll('[data-stamp-dot]')].map((dot) => dot.getBoundingClientRect());
    const words = [...svg.querySelectorAll('textPath')].map((path) => path.parentNode.getBoundingClientRect());
    // A word's box is its letters' (the box round letters on a curve is a little wider), so it
    // only has to miss each dot's middle
    const wordsClear = dots.every((dot) => {
      const [x, y] = [dot.left + dot.width / 2, dot.top + dot.height / 2];
      return words.every((word) => x < word.left || x > word.right || y < word.top || y > word.bottom);
    });
    return { figures, wordsClear };
  });
  expect(stamp.figures.map((figure) => [figure.key, figure.across, figure.down])).toEqual([
    ['played', -1, -1],
    ['won', 1, -1],
    ['streak', -1, 1],
    ['best', 1, 1],
  ]);
  expect(stamp.figures.every((figure) => figure.inside && figure.clearOfCross)).toBe(true);
  expect(stamp.wordsClear).toBe(true);
  await expect(page.locator('[data-daily-countdown]')).toContainText(/Next landmark in \d\d:\d\d:\d\d/);
  // The headline across the card, then under the model its flag, name and country, the guesses
  // and the score; the result beside them on a wide screen, under them on a phone
  const landmarkSide = page.locator('[data-daily-side="landmark"]');
  await expect(landmarkSide.locator('[data-daily-place]')).toHaveText('Verla Mill, Finland');
  const flag = landmarkSide.locator('figcaption img');
  await expect(flag).toHaveAttribute('src', '/flags/fi.svg');
  await expect(flag).toBeVisible();
  // The score a rubber stamp (21 Dec 2026, the user's wish), read as words by screen readers
  const score = landmarkSide.locator('[data-daily-score]');
  await expect(score).toHaveAttribute('data-daily-score', 'won');
  await expect(score).toContainText('Your score: 2/6');
  await expect(score.locator('[data-score-stamp]')).toBeVisible();
  await expect(score.locator('[data-score-figure]')).toHaveText('2/6');
  await expect(score.locator('[data-score-foot]')).toHaveText('FOUND IN 2 GUESSES');
  await expect(score.locator('[data-score-laurel]')).toHaveCount(2);
  const [headline, landmarkBox, playBox] = await Promise.all(
    [page.locator('[data-daily-headline]'), landmarkSide, playSide].map((part) => part.boundingBox()),
  );
  expect(landmarkBox.y).toBeGreaterThan(headline.y + headline.height - 1);
  const wide = (page.viewportSize()?.width ?? 0) >= 1024;
  if (wide) {
    expect(Math.abs(playBox.y - landmarkBox.y)).toBeLessThan(2);
    expect(playBox.x).toBeGreaterThan(landmarkBox.x + landmarkBox.width - 1);
  } else {
    expect(playBox.y).toBeGreaterThan(landmarkBox.y + landmarkBox.height - 1);
  }
  // The share button's words fit it
  const shareButton = page.getByRole('button', { name: 'Share your result', exact: true });
  expect(await shareButton.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(true);

  // The result to paste, never the answer, copied by the icon inside its box at its top right (21
  // Dec 2026, the user's wish: "this should have a copy icon inside the input")
  const copyIcon = page.getByRole('button', { name: 'Copy the result' });
  const [resultBox, icon] = await Promise.all([page.locator('[data-daily-share-text]').boundingBox(), copyIcon.boundingBox()]);
  expect(icon.x).toBeGreaterThan(resultBox.x + resultBox.width / 2);
  expect(icon.x + icon.width).toBeLessThanOrEqual(resultBox.x + resultBox.width + 1);
  expect(icon.y).toBeGreaterThanOrEqual(resultBox.y - 1);
  expect(icon.y + icon.height).toBeLessThan(resultBox.y + resultBox.height / 2 + icon.height);
  await copyIcon.click();
  await expect(copyIcon).toHaveAttribute('data-copied', 'true');
  await expect(page.getByText('The result is copied: paste it into a chat.')).toBeVisible();
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  // Sweden is under 1,000 km west of it: a yellow square, the arrow east
  expect(copied.replace(/\r\n/g, '\n')).toMatch(/^Daily landmark, 9 Dec 2026: 2\/6\n🟨➡️ 🟩\nhttps:\/\/[^\s]+\/daily-landmark-game$/u);
  expect(copied).not.toContain('Finland');

  await page.getByRole('button', { name: 'Share your result' }).click();
  const share = page.getByRole('dialog', { name: 'Share your result' });
  await expect(share.getByRole('textbox', { name: 'Your message' })).toHaveValue(/^Daily landmark, 9 Dec 2026: 2\/6/);
  await share.getByRole('button', { name: /^Close/ }).first().click();

  // The landmark's own card, then ticked "been here" on the test user's map
  const about = page.locator('[data-daily-about="verla"]');
  await expect(about.getByRole('heading', { name: 'About Verla Mill' })).toBeVisible();
  // On the page, not in a card, as About's story (21 Dec 2026, the user's wish): its photo under
  // the heading and over the words on a phone (the same day, the user's wish), under the heading
  // on the left of the words on a wide screen
  expect(await about.evaluate((el) => el.tagName === 'SECTION' && !el.closest('[data-atlas-card]'))).toBe(true);
  const [aboutHeading, aboutPhoto, aboutWords] = await Promise.all(
    [about.locator('#daily-about-title'), about.locator('[data-daily-about-photo]'), about.locator('[data-daily-about-words]')].map((part) => part.boundingBox()),
  );
  expect(aboutPhoto.y).toBeGreaterThan(aboutHeading.y + aboutHeading.height - 1);
  if (wide) expect(aboutWords.x).toBeGreaterThan(aboutPhoto.x + aboutPhoto.width - 1);
  else expect(aboutWords.y).toBeGreaterThan(aboutPhoto.y + aboutPhoto.height - 1);
  // Its button lettered as the banner back to the map's (21 Dec 2026, the user's wish)
  const tickButton = about.getByRole('button', { name: 'Been there? Tick it on my map' });
  const sizeOf = (control) => control.evaluate((el) => getComputedStyle(el).fontSize);
  expect(await sizeOf(tickButton)).toBe(await sizeOf(page.locator('[data-call-to-action] a').first()));
  await tickButton.click();
  await expect(about.getByText(/Ticked on your map: Verla Mill is stamped in your passport\./)).toBeVisible();

  // Kept: the day stays played after a reload
  await page.reload();
  await expect(page.locator('[data-daily-result]')).toHaveAttribute('data-daily-result', 'won', LOADS);
  await expect(page.getByRole('combobox', { name: 'Which country is it in?' })).toHaveCount(0);
});

test('a day lost: the name as a hint after three misses, the answer, and the closest miss', { tag: '@phone' }, async ({ page }) => {
  await page.clock.setFixedTime(DAY_ONE);
  await chooseUnit(page, 'km');
  await openDaily(page);
  for (const name of ['Sweden', 'Norway', 'Estonia']) await guess(page, name);
  await expect(page.locator('[data-daily-hint]')).toHaveAttribute('data-daily-hint', 'shown');
  await expect(page.locator('[data-daily-hint]')).toContainText('Verla Mill');
  await expect(page.getByText('3 guesses left')).toBeVisible();

  // A country can't be guessed twice
  await page.getByRole('combobox', { name: 'Which country is it in?' }).fill('Sweden');
  await page.getByRole('button', { name: 'Guess', exact: true }).click();
  await expect(page.getByRole('alert')).toHaveText('You’ve guessed Sweden already.');

  for (const name of ['Latvia', 'Denmark', 'Iceland']) await guess(page, name);
  await expect(page.locator('[data-daily-result]')).toHaveAttribute('data-daily-result', 'lost');
  await expect(page.getByRole('heading', { name: 'Not this time' })).toBeVisible();
  await expect(page.locator('[data-daily-answer]')).toHaveText('It’s Verla Mill, in Finland.');
  await expect(page.locator('[data-daily-share-text]')).toContainText('Daily landmark, 9 Dec 2026: X/6');
  await expect(page.locator('[data-daily-share-text]')).toContainText(/Closest: [\d,]+ km away/);
  await expect(page.locator('[data-daily-guess]')).toHaveCount(6);
  // The score's stamp says so, with no laurels
  const score = page.locator('[data-daily-score]');
  await expect(score).toHaveAttribute('data-daily-score', 'lost');
  await expect(score.locator('[data-score-figure]')).toHaveText('X/6');
  await expect(score.locator('[data-score-foot]')).toHaveText('TRY AGAIN TOMORROW');
  await expect(score.locator('[data-score-laurel]')).toHaveCount(0);
});

test('in miles when that’s the unit chosen: never both, and a long name whole on a phone', { tag: '@phone' }, async ({ page }) => {
  await page.clock.setFixedTime(DAY_ONE);
  await chooseUnit(page, 'miles');
  await openDaily(page);
  await guess(page, 'Bosnia and Herzegovina');
  const row = page.locator('[data-daily-guess="BA"]');
  await expect(row.locator('[data-daily-distance]')).toHaveText(/^[\d,]+ miles away, to the /);
  await expect(row).not.toContainText('km');
  // The name isn't cut short: it fits its row, wrapping if it must
  const name = row.locator('span').first();
  expect(await name.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(true);
  await expect(name).toContainText('Bosnia and Herzegovina');
  await expect(page.locator('[data-daily-how] [data-daily-key] li').nth(1)).toHaveText('🟨Under 621 miles away');
});

test('the next day brings the next landmark, the streak grows, and the history lists both', { tag: '@phone' }, async ({ page }) => {
  await page.clock.setFixedTime(DAY_ONE);
  await openDaily(page);
  // Nothing in the history before a game is played
  const history = page.locator('[data-daily-history]');
  await expect(history.locator('[data-daily-history-empty]')).toBeVisible();
  await guess(page, 'Finland');
  await expect(page.getByRole('heading', { name: 'First time!' })).toBeVisible();
  await expect(page.locator('[data-daily-stats] dd')).toHaveText(['1', '1', '1', '1']);
  await expect(history.locator('[data-daily-history-item]')).toHaveCount(1);

  await page.clock.setFixedTime(DAY_TWO);
  await openDaily(page);
  await expect(page.locator('[data-daily-number]')).toHaveAttribute('data-daily-number', '2');
  await guess(page, 'China');
  await expect(page.locator('[data-daily-guess="CN"]')).toHaveAttribute('data-correct', 'false');
  await guess(page, 'Mongolia');
  await expect(page.locator('[data-daily-answer]')).toHaveText('It’s Orkhon Valley, in Mongolia.');
  // Played 2, won 2, a streak of 2, the best 2
  await expect(page.locator('[data-daily-stats] dd')).toHaveText(['2', '2', '2', '2']);

  // The history under the game's card (the user's wish, 19 Dec 2026): newest first, each with
  // the day it was played, its landmark and country's flag, and how it went (a stamp, 20 Dec 2026)
  const gameBox = await page.locator('[data-daily-number]').boundingBox();
  const historyBox = await history.boundingBox();
  expect(historyBox.y).toBeGreaterThan(gameBox.y + gameBox.height - 1);
  const items = history.locator('[data-daily-history-item]');
  await expect(items).toHaveCount(2);
  await expect(items.nth(0).locator('[data-daily-history-day]')).toHaveText('Played Thu 10 Dec 2026');
  await expect(items.nth(0).locator('[data-daily-history-place]')).toHaveText('Orkhon Valley, Mongolia');
  await expect(items.nth(0).locator('[data-daily-history-place] img')).toHaveAttribute('src', '/flags/mn.svg');
  await expect(items.nth(0).locator('[data-daily-history-stamp]')).toHaveText('Won');
  await expect(items.nth(0).locator('[data-daily-history-guesses]')).toHaveText('2 of 6');
  await expect(items.nth(1).locator('[data-daily-history-place]')).toHaveText('Verla Mill, Finland');
  await expect(items.nth(1).locator('[data-daily-history-guesses]')).toHaveText('1 of 6');
  // No line counting them over the totals (21 Dec 2026, the user's wish), which say 2
  await expect(history.locator('[data-daily-history-count]')).toHaveCount(0);
  await expect(history.locator('[data-daily-history-totals] [data-totals-figure="games"]')).toHaveText('2');
  // Nothing in a row runs past its edge, on a phone too
  for (const row of await items.all()) expect(await row.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(true);
});

// Games kept in this browser before the page opens: landmark #1 (Verla Mill) won on the second
// guess, #2 (the Orkhon Valley) lost after six, #3 left after one guess, kept before the day
// played was noted. Today is #4, 12 Dec 2026.
const DAY_FOUR = new Date('2026-12-12T12:00:00Z');
const keptGames = (page) =>
  page.addInitScript(() => {
    const miss = (code, km, direction) => ({ code, correct: false, km, direction });
    const days = {
      1: { guesses: [miss('SE', 400, 'E'), { code: 'FI', correct: true, km: 0, direction: null }], result: 'won', playedAt: Date.parse('2026-12-09T12:00:00Z') },
      2: {
        guesses: [miss('BR', 15000, 'NE'), miss('IN', 3500, 'NE'), miss('CN', 2500, 'N'), miss('KZ', 1500, 'E'), miss('RU', 900, 'S'), miss('KR', 2000, 'W')],
        result: 'lost',
        playedAt: Date.parse('2026-12-10T12:00:00Z'),
      },
      3: { guesses: [miss('DE', 1800, 'NE')], result: null },
    };
    localStorage.setItem('mpv:dailyLandmark', JSON.stringify({ days }));
  });

// 20 Dec 2026, the user's wish: "These guessing game results need restyling to match the theme.
// But also its hard to tell if i won or lost and when i did this challenge and what my total score
// is. And what these squares mean"
test('the history: each game a ticket stamped won, lost or unfinished, the totals and a key to the squares', { tag: '@phone' }, async ({ page }) => {
  await keptGames(page);
  await page.clock.setFixedTime(DAY_FOUR);
  await openDaily(page);
  const history = page.locator('[data-daily-history]');
  const items = history.locator('[data-daily-history-item]');
  await expect(items).toHaveCount(3, LOADS);

  // The totals first: the games, won, lost and left unfinished
  const totals = history.locator('[data-daily-history-totals]');
  await expect(totals.locator('dt')).toHaveText(['Games', 'Won', 'Lost', 'Unfinished']);
  await expect(totals.locator('dd')).toHaveText(['3', '1', '1', '1']);
  // Drawn as a rectangular rubber stamp of results (21 Dec 2026, the user's wish), a column each,
  // inside the card on a phone too
  const totalsStamp = totals.locator('[data-totals-stamp]');
  await expect(totalsStamp).toHaveAttribute('data-totals-stamp', '4');
  await expect(totalsStamp.locator('[data-totals-figure]')).toHaveText(['3', '1', '1', '1']);
  const [stampBox, historyBox] = await Promise.all([totalsStamp.boundingBox(), history.boundingBox()]);
  expect(stampBox.x).toBeGreaterThan(historyBox.x);
  expect(stampBox.x + stampBox.width).toBeLessThan(historyBox.x + historyBox.width);

  // Then what the squares mean, each colour drawn beside its words (in the viewer's unit: miles
  // for the tests' British browser), and the arrow
  const key = history.locator('[data-daily-history-key]');
  await expect(key.getByRole('heading', { level: 3, name: 'What the squares mean' })).toBeVisible();
  await expect(key.locator('[data-daily-key-kind]')).toHaveText(['Right country', 'Under 621 miles away', 'Under 1,864 miles away', '1,864 miles or more away']);
  await expect(key.locator('[data-daily-key-arrow]')).toContainText('The arrow points the way from the country you guessed to the landmark.');

  // Each game a ticket, newest first, stamped with how it ended and the day it was played (the
  // landmark's own day for a game kept before that was noted)
  expect(await items.evaluateAll((rows) => rows.map((row) => row.getAttribute('data-result')))).toEqual(['unfinished', 'lost', 'won']);
  await expect(items.locator('[data-daily-history-stamp]')).toHaveText(['Unfinished', 'Lost', 'Won']);
  await expect(items.locator('[data-daily-history-day]')).toHaveText(['Played Fri 11 Dec 2026', 'Played Thu 10 Dec 2026', 'Played Wed 9 Dec 2026']);
  await expect(items.locator('[data-daily-history-guesses]')).toHaveText(['1 of 6', '6 of 6', '2 of 6']);
  await expect(items.nth(1).locator('[data-daily-history-result]')).toContainText('Lost: not found in 6 guesses');

  // A drawn square for each guess, never the emoji (they sat in grey boxes on a phone), each
  // guess in words for screen readers
  const lost = items.nth(1).locator('[data-daily-history-marks] [data-daily-square]');
  expect(await lost.evaluateAll((squares) => squares.map((square) => square.getAttribute('data-daily-square')))).toEqual(['far', 'far', 'near', 'near', 'close', 'near']);
  await expect(items.nth(2).locator('[data-daily-history-marks] li').last().locator('.sr-only')).toHaveText('Guess 2, Finland: right!');
  expect(await history.textContent()).not.toMatch(/[\u{1F7E5}-\u{1F7E9}\u{2B05}-\u{2B07}\u{2197}-\u{2199}\u{2196}\u{27A1}]/u);
  // Six squares on one row, and nothing in a ticket runs past its edge, on a phone too
  const rows = await lost.evaluateAll((squares) => new Set(squares.map((square) => Math.round(square.getBoundingClientRect().top))).size);
  expect(rows).toBe(1);
  for (const row of await items.all()) expect(await row.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(true);
});

// 19 Dec 2026, the user's wish: "a custom loading spinner like on our other screens like loading the
// album on the map page", for today's landmark and the game history
test('while the landmarks load, today’s and the history’s cards show the album’s loading stamp', async ({ page }) => {
  await page.clock.setFixedTime(DAY_ONE);
  await openDaily(page);
  await guess(page, 'Finland');
  await expect(page.locator('[data-daily-result]')).toBeVisible();

  // The next day, the models' list held back
  await page.clock.setFixedTime(DAY_TWO);
  await page.route(/landmarkModels\.js/, () => {});
  await page.goto('/daily-landmark-game');
  for (const [box, words] of [
    ['[data-daily-loading]', 'Opening today’s landmark…'],
    ['[data-daily-history-loading]', 'Opening your past landmarks…'],
  ]) {
    const loading = page.locator(`${box} [data-panel-busy]`);
    await expect(loading).toBeVisible(LOADS);
    await expect(loading.locator('p')).toHaveText(words);
    await expect(loading.locator('[data-busy-ring]')).toBeVisible();
  }

  // Let through, the game and the history take their places
  await page.unroute(/landmarkModels\.js/);
  await page.reload();
  await expect(page.getByAltText('Today’s landmark, a little 3D model')).toBeVisible(LOADS);
  await expect(page.locator('[data-daily-loading]')).toHaveCount(0);
  await expect(page.locator('[data-daily-history-item]')).toHaveCount(1);
});

test('the old address goes on to the new one, keeping a link’s tags', async ({ page }) => {
  await page.goto('/daily?utm_source=chat');
  await expect(page).toHaveURL(/\/daily-landmark-game\?utm_source=chat$/, LOADS);
  await expect(page.getByRole('heading', { level: 1, name: 'The daily landmark' })).toBeVisible(LOADS);
});

test('signed out it plays the same, and offers a map of your own', async ({ page }) => {
  await page.clock.setFixedTime(DAY_ONE);
  // Signed out in the page (a new page load would sign the mock's test user in again)
  await signOut(page);
  await goInApp(page, '/daily-landmark-game');
  await expect(page.getByAltText('Today’s landmark, a little 3D model')).toBeVisible(LOADS);
  await guess(page, 'Finland');
  const about = page.locator('[data-daily-about="verla"]');
  await expect(about.locator('[data-daily-mark="signed-out"]')).toBeVisible();
  await expect(about.getByRole('link', { name: 'Start your free map' })).toHaveAttribute('href', '/sign-up');
  await expect(page.locator('[data-call-to-action]').getByRole('link', { name: 'Start your map' })).toBeVisible();
});

// 21 Dec 2026, the user's wish: "a hero similar to" Vs mode's "but with 3 smaller images on each
// side of the text. with pictures of landmarks in them"; then, the same day, "make the middle
// images bigger. add 4 more stamps, and make them bigger. on small screens i think we will need
// just 5 images and arranged from the center. and the h1 needs to say the daily landmark game",
// with the Sydney Opera House, the Taj Mahal, Angkor Wat and Itsukushima Shrine in four prints
test('its top: the words in the middle, three landmark prints either side, five from the middle on a phone', { tag: '@phone' }, async ({ page }) => {
  await page.clock.setFixedTime(DAY_ONE);
  await openDaily(page);
  const hero = page.locator('[data-daily-hero]');
  await expect(hero.getByRole('heading', { level: 1, name: 'The daily landmark game', exact: true })).toBeVisible(LOADS);
  for (const [side, three] of [
    ['left', ['sydney-opera-house', 'taj-mahal', 'humayun-s-tomb']],
    ['right', ['angkor-wat', 'uluru-kata-tjuta-national-park', 'itsukushima-shrine']],
  ]) {
    const prints = hero.locator(`[data-daily-side="${side}"] [data-daily-print]`);
    expect(await prints.evaluateAll((all) => all.map((print) => print.getAttribute('data-daily-print')))).toEqual(three);
  }
  // Eight stamps, every one shown
  await expect(hero.locator('[data-daily-postmark]')).toHaveCount(4);
  await expect(hero.locator('[data-daily-stamp]')).toHaveCount(4);
  for (const stamp of await hero.locator('[data-daily-postmark], [data-daily-stamp]').all()) await expect(stamp).toBeVisible();
  // Every photo shown, drawn
  const shown = hero.locator('[data-daily-print]:visible');
  const phone = (page.viewportSize()?.width ?? 0) < 640;
  await expect(shown).toHaveCount(phone ? 5 : 6);
  await expect.poll(() => shown.locator('img').evaluateAll((imgs) => imgs.every((img) => img.complete && img.naturalWidth > 0)), LOADS).toBe(true);
  const boxOf = (key) => hero.locator(`[data-daily-print="${key}"]`).boundingBox();
  const words = await hero.locator('h1').boundingBox();
  if (phone) {
    // Under the words, Humayun's Tomb left out; the Taj Mahal the biggest, in the middle, the
    // other four round it
    await expect(hero.locator('[data-daily-print="humayun-s-tomb"]')).toBeHidden();
    const box = await hero.locator('[data-daily-prints]').boundingBox();
    expect(box.y).toBeGreaterThan(words.y + words.height);
    const middle = await boxOf('taj-mahal');
    expect(Math.abs(middle.x + middle.width / 2 - (box.x + box.width / 2))).toBeLessThan(box.width * 0.06);
    for (const [key, left, top] of [
      ['sydney-opera-house', true, true],
      ['angkor-wat', false, true],
      ['uluru-kata-tjuta-national-park', true, false],
      ['itsukushima-shrine', false, false],
    ]) {
      const corner = await boxOf(key);
      expect(corner.width, key).toBeLessThan(middle.width);
      expect(corner.x + corner.width / 2 < middle.x + middle.width / 2, key).toBe(left);
      expect(corner.y + corner.height / 2 < middle.y + middle.height / 2, key).toBe(top);
    }
  } else {
    const [left, right] = await Promise.all(['left', 'right'].map((side) => hero.locator(`[data-daily-side="${side}"]`).boundingBox()));
    if ((page.viewportSize()?.width ?? 0) >= 1024) {
      // Either side of the words, level with them
      expect(left.x + left.width).toBeLessThan(words.x);
      expect(right.x).toBeGreaterThan(words.x + words.width);
    } else {
      // Under the words, side by side
      expect(left.y).toBeGreaterThan(words.y + words.height);
      expect(Math.abs(left.y - right.y)).toBeLessThan(2);
      expect(right.x).toBeGreaterThan(left.x);
    }
    // Each side's middle print, nearest the words, the biggest
    for (const [middle, others] of [
      ['taj-mahal', ['sydney-opera-house', 'humayun-s-tomb']],
      ['uluru-kata-tjuta-national-park', ['angkor-wat', 'itsukushima-shrine']],
    ]) {
      const big = await boxOf(middle);
      for (const other of others) expect((await boxOf(other)).width, other).toBeLessThan(big.width);
    }
  }
  // Nothing wider than the screen, the tilted prints and stamps too
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  // The game under it, clear of the stamps hanging off the prints' foot
  const lowest = await hero.locator('[data-daily-print]:visible, [data-daily-postmark], [data-daily-stamp]').evaluateAll((all) => Math.max(...all.map((el) => el.getBoundingClientRect().bottom)));
  const game = await page.locator('[data-daily-content]').evaluate((el) => el.getBoundingClientRect().top);
  expect(game).toBeGreaterThan(lowest - 1);
});

test('the page is in the footer, with the rules and the squares’ key', async ({ page }) => {
  await chooseUnit(page, 'km');
  await page.goto('/pricing');
  await page.getByRole('contentinfo').getByRole('link', { name: 'Landmark game' }).click();
  await expect(page).toHaveURL(/\/daily-landmark-game$/);
  const how = page.locator('[data-daily-how]');
  await expect(how.getByRole('heading', { name: 'How to play' })).toBeVisible(LOADS);
  await expect(how.locator('[data-daily-key] li')).toHaveText(['🟩Right', '🟨Under 1,000 km away', '🟧Under 3,000 km away', '🟥Further']);
  // On the page, not in a card (21 Dec 2026, the user's wish), as far from the parts round it as
  // About's parts are from each other (the same day: "make the gaps match other pages")
  expect(await how.evaluate((el) => el.tagName === 'SECTION' && !el.closest('[data-atlas-card]'))).toBe(true);
  const gaps = async (selector) =>
    page.locator(selector).evaluate((grid) => {
      const kids = [...grid.children].filter((kid) => kid.getBoundingClientRect().height > 0);
      return kids.slice(1).map((kid, i) => Math.round(kid.getBoundingClientRect().top - kids[i].getBoundingClientRect().bottom));
    });
  const dailyGaps = await gaps('[data-daily-content]');
  await page.goto('/about');
  const aboutGaps = await gaps('[data-about-content]');
  expect(new Set(dailyGaps)).toEqual(new Set([aboutGaps[0]]));
});

// The SEO review of 26 Dec 2026, section 3: the page's own words under the rules, and the
// published guides to read up in
test('under the rules, where the landmarks come from, and the guides to read up in', async ({ page }) => {
  await page.goto('/daily-landmark-game');
  const part = page.locator('[data-daily-landmarks]');
  await expect(part.getByRole('heading', { name: 'Where they come from' })).toBeVisible(LOADS);
  await expect(part).toContainText('most of them UNESCO World Heritage Sites');
  expect(await part.evaluate((el) => el.previousElementSibling?.hasAttribute('data-daily-how'))).toBe(true);
  await part.getByRole('link', { name: 'Japan', exact: true }).click();
  await expect(page).toHaveURL(/\/travel\/asia\/japan$/);
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Japan');
});
