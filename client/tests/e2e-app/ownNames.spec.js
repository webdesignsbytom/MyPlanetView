import { test, expect, openMap, openSettings, pressCountry } from './fixtures.js';

// Country names in their own language and script (13 Dec 2026, the user's wish: "Option for country
// names in their own name and character set"): a switch in Settings' Map details, each viewer's
// own, off to start with. It changes the names drawn on the map, the hover card and a country
// ticket's title, each tagged with its language (Россия, Deutschland, 日本); a place with several
// shows the first (Schweiz). Lists and pickers keep the English. Desktop only: phones have no
// hover card.

/** A point on the screen where the map shows the country itself (hoverCard.spec.js' way). */
async function pointOn(page, code) {
  return page.evaluate((code) => {
    const pieces = [...document.querySelectorAll(`[data-code="${code}"]`)].flatMap((el) => [...el.querySelectorAll('path'), el]);
    for (const el of pieces) {
      const box = el.getBoundingClientRect();
      for (let fy = 0.1; fy < 1; fy += 0.1) {
        for (let fx = 0.1; fx < 1; fx += 0.1) {
          const x = box.left + box.width * fx;
          const y = box.top + box.height * fy;
          if (document.elementFromPoint(x, y)?.closest('[data-code]')?.getAttribute('data-code') === code) return { x, y };
        }
      }
    }
    return null;
  }, code);
}

const mapNames = (page) => page.locator('[data-map-page] svg text');

test('the countries can be named in their own language and script, on the map, its hover card and a ticket', async ({ page }) => {
  await openMap(page);
  // In Settings' "Map details" (18 Dec 2026, the user's redesign)
  const { settings, part: details } = await openSettings(page, 'Map details');
  const own = details.getByRole('switch', { name: 'Country names in their own language' });
  await expect(own).not.toBeChecked();
  // The switches are drawn over their inputs: press their names
  await details.locator('label[for="setting-showCountryNames"]', { hasText: 'Country names' }).click();
  await details.getByText('Country names in their own language', { exact: true }).click();
  await expect(own).toBeChecked();
  await settings.getByRole('button', { name: /^Close/ }).first().click();

  // On the map, each in its own script, tagged with its language
  const russia = mapNames(page).filter({ hasText: /^Россия$/ });
  await expect(russia).toHaveCount(1);
  await expect(russia).toHaveAttribute('lang', 'ru');
  await expect(mapNames(page).filter({ hasText: /^Russia$/ })).toHaveCount(0);
  await expect(mapNames(page).filter({ hasText: /^Brasil$/ })).toHaveAttribute('lang', 'pt');

  // The hover card
  const at = await pointOn(page, 'RU');
  expect(at).not.toBeNull();
  const card = page.locator('[data-hover-card="RU"]');
  let nudge = 0;
  await expect(async () => {
    nudge += 1;
    await page.mouse.move(at.x - 3 + (nudge % 2) * 2, at.y);
    await page.mouse.move(at.x, at.y);
    await expect(card).toBeVisible({ timeout: 1000 });
  }).toPass({ timeout: 15000 });
  await expect(card.locator('[lang="ru"]')).toHaveText('Россия');
  await page.mouse.move(5, 5);

  // A country's ticket: its title in its own name, its close stamp in English
  await pressCountry(page, 'DE');
  const title = page.getByRole('heading', { level: 2, name: 'Deutschland', exact: true });
  await expect(title).toBeVisible();
  await expect(title).toHaveAttribute('lang', 'de');
  await page.getByRole('button', { name: 'Close Germany' }).click();
  await expect(title).toHaveCount(0);

  // Kept as the viewer's setting
  await page.reload();
  await expect(mapNames(page).filter({ hasText: /^Россия$/ })).toHaveCount(1);

  // Off again, the English names come back
  const { settings: again, part: againDetails } = await openSettings(page, 'Map details');
  await againDetails.getByText('Country names in their own language', { exact: true }).click();
  await again.getByRole('button', { name: /^Close/ }).first().click();
  await expect(mapNames(page).filter({ hasText: /^Russia$/ })).toHaveCount(1);
  await expect(mapNames(page).filter({ hasText: /^Россия$/ })).toHaveCount(0);
});
