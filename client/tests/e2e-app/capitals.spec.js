import { test, expect, openMap, mapReady, openTool, pressTool, goInApp, toolbar, HOME_MAP, HOME_SHARE_CODE, sharedMapReady } from './fixtures.js';

// The capital cities checklist (docs/API.md "Capital cities"; 10 Dec 2026, docs/history/HISTORY.md job 19):
// a place's capital on its ticket with a "Been here" tick, the statistics' count of the UN's 193,
// the checklist with what the photos suggest, and a share link that sees the ticks but no boxes.
// The seed's demo map has London, Dublin and Lisbon ticked (3 of 193) and Cape Town (1 more).

const PARIS = 'Q90';
const ROME = 'Q220';
const DUBLIN = 'Q1761';

async function openCountry(page, name) {
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name, exact: true }).click();
  return page.getByRole('dialog', { name });
}

async function openStats(page) {
  return openTool(page, 'Travel statistics', 'Travel statistics');
}

const capitalCount = async (stats) => Number(await stats.locator('[data-capital-count]').getAttribute('data-capital-count'));

test('a capital ticked on its country’s ticket counts, and the checklist takes it back', async ({ page }) => {
  await openMap(page);
  let stats = await openStats(page);
  await expect(stats.locator('[data-capital-count]')).toContainText('Capital cities');
  const before = await capitalCount(stats);
  await expect(stats.locator('[data-capital-count]')).toContainText(`${before} of 193`);
  // Every capital ticked: the UN's and the rest
  const everyOne = before + Number(await stats.locator('[data-capitals-more]').getAttribute('data-capitals-more'));
  await stats.getByRole('button', { name: 'Close Travel statistics' }).click();

  const france = await openCountry(page, 'France');
  const paris = france.locator(`[data-capital="${PARIS}"]`);
  await expect(paris).toContainText('Capital: Paris');
  // "Been here" level with its box's middle (26 Dec 2026, the user's wish)
  const boxAt = await paris.getByRole('checkbox', { name: 'Been to Paris, the capital' }).boundingBox();
  const wordsAt = await paris.locator('label', { hasText: 'Been here' }).boundingBox();
  expect(Math.abs(boxAt.y + boxAt.height / 2 - (wordsAt.y + wordsAt.height / 2))).toBeLessThanOrEqual(0.5);
  const lineHeight = (await paris.boundingBox()).height;
  await paris.getByRole('checkbox', { name: 'Been to Paris, the capital' }).check();
  await expect(paris.getByRole('checkbox', { name: 'Been to Paris, the capital' })).toBeChecked();
  // The count of capitals rolls up by one beside the box (25 Dec 2026), then goes
  const pill = paris.locator('[data-count-up]');
  await expect(pill).toHaveAttribute('data-count-up', String(everyOne + 1));
  await expect(pill).toContainText('Capitals');
  // Floating beside the box: the line keeps its height while it plays (26 Dec 2026)
  expect((await paris.boundingBox()).height).toBe(lineHeight);
  const pillAt = await pill.boundingBox();
  expect(pillAt.x + pillAt.width).toBeLessThanOrEqual(boxAt.x);
  await expect(pill).toHaveCount(0, { timeout: 5000 });
  await france.getByRole('button', { name: /^Close/ }).first().click();

  stats = await openStats(page);
  await expect.poll(() => capitalCount(stats)).toBe(before + 1);
  await expect(stats.locator('[data-capital-count]')).toContainText(`${before + 1} of 193`);

  // The checklist, from the statistics' count
  await stats.locator('[data-open-capitals]').click();
  const checklist = page.getByRole('dialog', { name: 'Capital cities', exact: true });
  await expect(checklist).toBeVisible();
  await expect(checklist.locator('[data-capitals-count]')).toHaveAttribute('data-capitals-count', String(before + 1));
  const row = checklist.locator(`[data-capital-row="${PARIS}"]`);
  await expect(row.getByRole('checkbox', { name: 'Been to Paris' })).toBeChecked();
  await row.getByRole('checkbox', { name: 'Been to Paris' }).uncheck();
  await expect(checklist.locator('[data-capitals-count]')).toHaveAttribute('data-capitals-count', String(before));

  // Its place opens its ticket
  await row.getByRole('button', { name: 'France' }).click();
  await expect(page.getByRole('dialog', { name: 'France' })).toBeVisible();
});

test('the checklist suggests the capitals the photos were taken near, ticked only when asked', async ({ page }) => {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'Capital cities' }).click();
  const checklist = page.getByRole('dialog', { name: 'Capital cities', exact: true });
  // The Colosseum's photo is in Rome
  const rome = checklist.locator(`[data-capital-suggestion="${ROME}"]`);
  await expect(rome).toContainText('Your photos say you’ve been to Rome');
  await expect(checklist.locator(`[data-capital-row="${ROME}"]`).getByRole('checkbox', { name: 'Been to Rome' })).not.toBeChecked();
  await rome.getByRole('button', { name: 'Tick it: Rome' }).click();
  await expect(checklist.locator(`[data-capital-row="${ROME}"]`).getByRole('checkbox', { name: 'Been to Rome' })).toBeChecked();
  await expect(rome).toHaveCount(0);

  // The search finds it by its country, without accents
  await checklist.getByRole('searchbox', { name: 'Search capitals and their countries' }).fill('reykjavik');
  await expect(checklist.locator('[data-capital-row]')).toHaveCount(1);
  await expect(checklist.locator('[data-capital-row]')).toContainText('Reykjavík');
});

test('a share link sees the capitals ticked, with nothing to change', async ({ page }) => {
  await openMap(page);
  await pressTool(page, 'Share this map');
  const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
  await dialog.getByRole('combobox', { name: 'Who can open it' }).selectOption('Anyone with the link');
  await expect(dialog.getByRole('combobox', { name: 'Who can open it' })).toHaveValue('ANYONE_WITH_LINK');
  await dialog.getByRole('button', { name: 'Close', exact: true }).click();
  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  await expect(page).toHaveURL(new RegExp(`/shared/${HOME_SHARE_CODE}$`));
  // The map's own page stays on screen while the share page loads: wait for the share page (no
  // sharing from a share link), or Ireland's ticket opened on the old page, then went with it
  await expect(toolbar(page).getByRole('button', { name: 'Share this map', exact: true })).toHaveCount(0);
  await mapReady(page);

  const ireland = await openCountry(page, 'Ireland');
  const dublin = ireland.locator(`[data-capital="${DUBLIN}"]`);
  await expect(dublin).toContainText('Capital: Dublin');
  await expect(dublin.locator('[data-capital-mark]')).toHaveText('Been here');
  await expect(dublin.getByRole('checkbox')).toHaveCount(0);
  await ireland.getByRole('button', { name: /^Close/ }).first().click();

  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'Capital cities' }).click();
  const checklist = page.getByRole('dialog', { name: 'Capital cities', exact: true });
  await expect(checklist.locator(`[data-capital-row="${DUBLIN}"] [data-capital-mark]`)).toHaveCount(1);
  await expect(checklist.getByRole('checkbox')).toHaveCount(0);
  await expect(checklist.locator('[data-capital-suggestions]')).toHaveCount(0);
});

// 20 Dec 2026, the user's wish: "String and capitals buttons can be on the same row on phones and tablets"
test('the country list has Strings and Capital cities side by side, on a phone too', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  const strings = await list.getByRole('button', { name: 'Strings', exact: true }).boundingBox();
  const capitals = await list.getByRole('button', { name: 'Capital cities' }).boundingBox();
  expect(Math.abs(strings.y - capitals.y)).toBeLessThanOrEqual(1);
  expect(capitals.x).toBeGreaterThan(strings.x + strings.width - 1);
  // Each about half the row, the same width
  expect(Math.abs(strings.width - capitals.width)).toBeLessThanOrEqual(2);
  // The others keep the whole row on a phone
  if (page.viewportSize().width < 640) {
    const tick = await list.getByRole('button', { name: 'Tick several countries' }).boundingBox();
    expect(tick.width).toBeGreaterThan(strings.width * 1.8);
  }
});
