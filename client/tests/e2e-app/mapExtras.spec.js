import { test, expect, HOME_MAP, expectMapOpen, openMap, openSettings, openSwitcher, openTool, openUploader, toolbar } from './fixtures.js';
import { COUNTRY_COLOUR } from '../../src/utils/map/countryStyle.js';
import { COUNTRY_COLOUR_SETS, countryColourSetIn } from '../../scripts/countryColourSets.mjs';

// Map features no other test reaches: the keyboard hint (the map's focus indicator, shown only
// when Tab brings focus to it), the Black and white style, the country list's A–Z letters,
// its alphabet and its "Special places" stamp, choosing the main map, and the uploader's way to First Class.

const worldMap = (page) => page.getByRole('application', { name: /: world map$/ });
const viewBoxOf = (page) => worldMap(page).evaluate((svg) => svg.getAttribute('viewBox').split(/\s+/).map(Number));

/** Press Tab until the world map has the focus (as a keyboard user reaches it). */
async function tabToMap(page) {
  for (let i = 0; i < 80; i++) {
    await page.keyboard.press('Tab');
    if (await worldMap(page).evaluate((svg) => document.activeElement === svg)) return;
  }
  throw new Error('Tab never reached the map');
}

/** A point on screen where the map shows only sea (no country under it). */
const seaPoint = (page) =>
  worldMap(page).evaluate((svg) => {
    const box = svg.getBoundingClientRect();
    for (let fy = 0.3; fy < 0.8; fy += 0.05) {
      for (let fx = 0.02; fx < 0.5; fx += 0.02) {
        const x = box.left + box.width * fx;
        const y = box.top + box.height * fy;
        const hit = document.elementFromPoint(x, y);
        if (hit && svg.contains(hit) && !hit.closest('[data-code], a, button')) return { x, y };
      }
    }
    return null;
  });

// Settings' "This map" (18 Dec 2026, the user's redesign of Settings: a part of its own)
async function openThisMapSettings(page) {
  const { part } = await openSettings(page, 'This map');
  return part;
}

test('reached by Tab, the map shows how to move it from the keyboard; a click hides that', async ({ page }) => {
  await openMap(page);
  const hint = page.locator(`#${await worldMap(page).getAttribute('aria-describedby')}`);
  await expect(hint).toContainText('use the arrow keys, to move the map. Plus and minus zoom');
  await expect(hint).toHaveCSS('opacity', '0');

  await tabToMap(page);
  await expect(hint).toHaveCSS('opacity', '1');
  // No ring round the map: the hint is its focus indicator
  await expect(worldMap(page)).toHaveCSS('outline-style', 'none');

  // The keys move and zoom it
  const start = await viewBoxOf(page);
  await page.keyboard.press('ArrowRight');
  await expect.poll(async () => (await viewBoxOf(page))[0]).not.toBe(start[0]);
  await page.keyboard.press('+');
  await expect.poll(async () => (await viewBoxOf(page))[2]).toBeLessThan(start[2]);
  await page.keyboard.press('0');
  await expect.poll(() => viewBoxOf(page)).toEqual(start);

  // A press on the map marks the focus as the pointer's: keys after it show no hint
  const sea = await seaPoint(page);
  expect(sea, 'a point of open sea').not.toBeNull();
  await page.mouse.click(sea.x, sea.y);
  await expect(worldMap(page)).toHaveAttribute('data-pointer-focus', '');
  await page.keyboard.press('ArrowLeft');
  await expect(hint).toHaveCSS('opacity', '0');
});

test('Black and white turns the page grey, stays after a reload, and the World map brings the colour back', async ({ page }) => {
  await openMap(page);
  const html = page.locator('html');
  await expect(html).not.toHaveAttribute('data-mono', /.*/);
  const { settings } = await openSettings(page, 'Map style');
  await settings.getByText('Black and white', { exact: true }).click();
  await expect(settings.getByRole('radio', { name: 'Black and white' })).toBeChecked();
  await expect(page.locator('[data-map-style]:has(#main-content)')).toHaveAttribute('data-map-style', 'mono');
  // Every colour token goes grey (index.css :root[data-mono]), and what's round the map is filtered
  await expect(html).toHaveAttribute('data-mono', '');
  const toolbarFilter = () =>
    toolbar(page).evaluate((el) => {
      let box = el;
      while (box.parentElement && !box.parentElement.hasAttribute('data-mono-map')) box = box.parentElement;
      return getComputedStyle(box).filter;
    });
  await expect.poll(toolbarFilter).toBe('grayscale(1)');
  // The panels are grey through the tokens, unfiltered, so the map style picker's pictures of
  // the other styles keep their colours (25 Nov 2026, the user's wish); Black and white's own is grey
  await expect(page.locator('[data-map-panels]')).toHaveCSS('filter', 'none');
  for (const style of ['animated', 'old-map', 'starry']) {
    await expect(settings.locator(`label[data-map-style="${style}"] img`)).toHaveCSS('filter', 'none');
  }
  await expect(settings.locator('label[data-map-style="mono"] img')).toHaveCSS('filter', 'grayscale(1)');

  await settings.getByRole('button', { name: /^Close/ }).first().click();
  // Any other picture in a panel is still grey: a country's poster on its ticket
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'France', exact: true }).click();
  const poster = page.getByRole('dialog', { name: 'France' }).locator('img').first();
  await expect(poster).toHaveCSS('filter', 'grayscale(1)');
  await page.keyboard.press('Escape');
  await page.reload();
  await expect(worldMap(page)).toBeVisible();
  await expect(html).toHaveAttribute('data-mono', '');

  const { part: again } = await openSettings(page, 'Map style');
  await again.getByText('World map', { exact: true }).click();
  await expect(html).not.toHaveAttribute('data-mono', /.*/);
  await expect(page.locator('[data-map-style]:has(#main-content)')).toHaveAttribute('data-map-style', 'animated');
});

// 25 Nov 2026, the user's wish and artwork: a fifth style, the World map's countries on an
// engraving of swirling waves
test('the Engraved ocean draws the World map’s countries on its waves, and stays after a reload', async ({ page }) => {
  await openMap(page);
  const frame = page.locator('[data-map-style]:has(#main-content)');
  const { settings } = await openSettings(page, 'Map style');
  // (the year-round five: in December and January the owner is offered the Christmas map too)
  await expect(settings.locator('label[data-map-style]:not([data-map-style="christmas"])')).toHaveCount(5);
  await settings.getByText('Engraved ocean', { exact: true }).click();
  await expect(settings.getByRole('radio', { name: 'Engraved ocean' })).toBeChecked();
  await expect(frame).toHaveAttribute('data-map-style', 'engraved');
  await settings.getByRole('button', { name: /^Close/ }).first().click();

  const waves = frame.locator('picture img').first();
  await expect.poll(() => waves.evaluate((img) => img.complete && img.currentSrc)).toContain('engraved-ocean');
  // The countries keep the World map's colours (the colour set the site wears); the paperwork
  // keeps its own
  const tokens = () =>
    frame.evaluate((el) => ['--map-land', '--map-visit-1', '--map-visit-7', '--map-land-edge'].map((name) => getComputedStyle(el).getPropertyValue(name).trim()));
  const worn = COUNTRY_COLOUR_SETS[countryColourSetIn(COUNTRY_COLOUR)];
  expect(await tokens()).toEqual(['#f4f1e8', worn.visits[0], worn.visits[6], worn.edge]);
  await expect(page.locator('html')).not.toHaveAttribute('data-mono', /.*/);

  await page.reload();
  await expect(worldMap(page)).toBeVisible();
  await expect(frame).toHaveAttribute('data-map-style', 'engraved');
});

// 25 Nov 2026, the user's wish: Settings turns the map key off. Phones show no key, so no switch
test('the map key can be switched off in the map settings; phones have neither', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const key = page.getByRole('list', { name: 'Map key' });
  // In Settings' "Map details" (18 Dec 2026, the user's redesign)
  const { settings, part: details } = await openSettings(page, 'Map details');
  const keySwitch = details.getByRole('switch', { name: 'Map key' });
  if (page.viewportSize().width < 768) {
    await expect(key).toBeHidden();
    await expect(keySwitch).toBeHidden();
    return;
  }
  await expect(keySwitch).toBeChecked();
  // 16 Dec 2026, the user's wish: the key's words can't be highlighted
  await settings.getByRole('button', { name: /^Close/ }).first().click();
  await expect(key.evaluate((el) => getComputedStyle(el).userSelect)).resolves.toBe('none');
  await key.getByText('Want to go').dblclick();
  await expect.poll(() => page.evaluate(() => String(getSelection()))).toBe('');
  await openSettings(page, 'Map details');
  // The switch is drawn over its input: press its name
  await details.getByText('Map key', { exact: true }).click();
  await expect(keySwitch).not.toBeChecked();
  await settings.getByRole('button', { name: /^Close/ }).first().click();
  await expect(worldMap(page)).toBeVisible();
  await expect(key).toHaveCount(0);
  await page.reload();
  await expect(worldMap(page)).toBeVisible();
  await expect(key).toHaveCount(0);

  const { settings: again, part: againDetails } = await openSettings(page, 'Map details');
  await againDetails.getByText('Map key', { exact: true }).click();
  await again.getByRole('button', { name: /^Close/ }).first().click();
  await expect(key).toBeVisible();
});

// The sun and moon went on 14 Dec 2026 (the user's wish): none on the World map, even for a
// browser that saved their switch on, and no switch in Settings
test('the World map has no sun or moon, nor a switch for them', async ({ page }) => {
  // This browser's settings (MAP_SETTINGS_STORAGE_KEY) as saved before they went
  await page.addInitScript(() => {
    const saved = JSON.parse(localStorage.getItem('myPlanetViewMapSettings') || '{}') || {};
    localStorage.setItem('myPlanetViewMapSettings', JSON.stringify({ ...saved, style: 'animated', sunAndMoon: true }));
  });
  await openMap(page);
  await expect(worldMap(page).locator('[data-sky-body]')).toHaveCount(0);
  const { settings, part: details } = await openSettings(page, 'Map details');
  const group = details.getByRole('group', { name: 'Sea and hover' });
  await expect(group.getByRole('switch', { name: 'Animated sea' })).toBeVisible();
  await expect(group.getByRole('switch', { name: 'Country posters on hover' })).toBeVisible();
  await expect(settings.getByRole('switch', { name: 'Sun and moon' })).toHaveCount(0);
});

test('the country list runs A to Z under index letters, its alphabet jumps to a letter, and its stamp jumps to the special places', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  const headings = await list.getByRole('heading', { level: 3 }).allTextContents();
  const letters = headings.filter((text) => /^[A-Z]$/.test(text));
  expect(letters[0]).toBe('A');
  expect(letters).toContain('Z');
  expect(letters).toEqual([...letters].sort());
  // The letters, then the special places and the regions
  expect(headings.slice(letters.length)).toEqual(['Special places', 'Regions']);
  await expect(list.getByRole('region', { name: 'A', exact: true })).toContainText('Afghanistan');
  // An index letter stays at the top while its countries scroll under it
  await expect(list.getByRole('heading', { level: 3, name: 'A', exact: true })).toHaveCSS('position', 'sticky');
  // Côte d'Ivoire is a C (accents folded)
  await expect(list.getByRole('region', { name: 'C', exact: true })).toContainText("Côte d'Ivoire");

  // The alphabet under the search (13 Dec 2026, the user's wish): a letter jumps to its
  // countries and puts focus on their heading; no country starts with X
  const jump = list.getByRole('navigation', { name: 'Jump to a letter' });
  await expect(jump.getByRole('button')).toHaveCount(26);
  await expect(jump.getByRole('button', { name: 'X', exact: true })).toBeDisabled();
  const firstM = list.getByRole('region', { name: 'M', exact: true }).getByRole('listitem').first();
  await expect(firstM).not.toBeInViewport();
  await jump.getByRole('button', { name: 'M', exact: true }).click();
  await expect(list.getByRole('heading', { level: 3, name: 'M', exact: true })).toBeFocused();
  await expect(firstM).toBeInViewport();

  const special = list.getByRole('heading', { level: 3, name: 'Special places' });
  await expect(special).not.toBeInViewport();
  await list.getByRole('button', { name: 'Special places' }).click();
  await expect(special).toBeFocused();
  await expect(special).toBeInViewport();
  const places = list.getByRole('region', { name: 'Special places' });
  for (const name of ['Antarctica', 'North Pole', 'South Pole']) await expect(places).toContainText(name);

  // A search keeps only the letters with a match; with no special place shown, no stamp
  await list.getByRole('searchbox', { name: 'Search countries' }).fill('land');
  await expect(list.getByRole('region', { name: 'A', exact: true })).toHaveCount(0);
  await expect(list.getByRole('region', { name: 'F', exact: true })).toContainText('Finland');
  await expect(list.getByRole('button', { name: 'Special places' })).toHaveCount(0);
  // and turns off the letters it leaves with no country
  await expect(jump.getByRole('button', { name: 'A', exact: true })).toBeDisabled();
  await expect(jump.getByRole('button', { name: 'F', exact: true })).toBeEnabled();
  await list.getByRole('searchbox', { name: 'Search countries' }).fill('');
  await list.getByRole('combobox', { name: 'Show' }).selectOption('Visited');
  await expect(list.getByRole('button', { name: 'Special places' })).toHaveCount(0);
});

test('another map is made the main map, and /map opens it', async ({ page }) => {
  await openMap(page);
  // The main map has no such choice
  const home = await openThisMapSettings(page);
  await expect(home.getByRole('button', { name: 'Make this my main map' })).toHaveCount(0);
  await page.keyboard.press('Escape');

  const switcher = await openSwitcher(page);
  await switcher.getByRole('button', { name: 'New map' }).click();
  await switcher.getByText('Just me', { exact: true }).click();
  await switcher.getByRole('textbox', { name: 'Map name' }).fill('Road trips');
  await switcher.getByRole('button', { name: 'Create map' }).click();
  await expectMapOpen(page, 'Road trips');

  // In Settings' "Plan" (18 Dec 2026, the user's redesign of Settings)
  const { settings, part: plan } = await openSettings(page, 'Plan');
  const main = plan.getByRole('region', { name: 'Main map' });
  await expect(main).toContainText('Make “Road trips” your main map, and your current main map takes its place.');
  await main.getByRole('button', { name: 'Make this my main map' }).click();
  // Now the main map: no such choice, and it can't be deleted
  await expect(settings.getByRole('region', { name: 'Main map' })).toHaveCount(0);
  await expect(settings.getByRole('button', { name: 'Delete map' })).toHaveCount(0);

  await openMap(page, '/map');
  await expectMapOpen(page, 'Road trips');
  // The old main map can be made the main one again
  await openMap(page, '/maps/map-home');
  await expectMapOpen(page, HOME_MAP);
  const { part: old } = await openSettings(page, 'Plan');
  await expect(old.getByRole('button', { name: 'Make this my main map' })).toBeVisible();
});

// 7 Dec 2026, the user's wish: one upgrade dialog at every limit. The test user pays for
// Business, so it offers First Class alone, with no free trial (28 Dec 2026: a paying member is
// offered the upgrade alone), and its plan changes on the account page
test('the uploader’s “Add videos with First Class” opens the upgrade dialog, then the plan on the account page', async ({ page }) => {
  await openMap(page);
  const panel = await openUploader(page);
  await panel.getByRole('button', { name: 'Add videos with First Class' }).click();
  const dialog = page.getByRole('dialog', { name: 'Videos are part of First Class' });
  await expect(dialog.locator('[data-upgrade-plan]')).toHaveCount(1);
  await expect(dialog.locator('[data-upgrade-plan="PREMIUM"]')).toContainText('£7.99 a month');
  await expect(dialog.getByRole('button', { name: /^Try / })).toHaveCount(0);
  await dialog.getByRole('link', { name: 'Choose First Class' }).click();
  await expect(page).toHaveURL(/\/account#account-plan-heading$/);
  const heading = page.getByRole('heading', { name: 'Your plan', exact: true });
  await expect(heading).toBeInViewport();
  await expect(page.getByRole('region', { name: 'Your plan' }).getByRole('button', { name: 'Upgrade to First Class' })).toBeVisible();
});

// 26 Nov 2026, the audit: Settings' style and type cards loaded each style's 800 to 949 pixel
// picture for a card 64 pixels tall; they load the strips cut for them (style-previews.mjs)
test('Settings’ style and type cards load small strips, never the styles’ full pictures', { tag: '@phone' }, async ({ page }) => {
  const loaded = [];
  // Pictures only: on the dev server the image manifest's own `?url` module requests name every file
  page.on('request', (request) => {
    if (request.resourceType() === 'image' && /\/map-styles\//.test(request.url())) loaded.push(request.url().split('/').pop().split('?')[0]);
  });
  await openMap(page);
  const { settings } = await openSettings(page, 'Map style');
  for (const name of ['World map', 'Old map', 'Starry night', 'Engraved ocean', 'Regular', 'Detailed']) {
    const card = settings.locator('label:has(picture)').filter({ hasText: name }).first();
    await card.scrollIntoViewIfNeeded();
    await expect.poll(() => card.locator('img').evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
  }
  expect(loaded.length).toBeGreaterThan(0);
  for (const file of loaded) expect(file).toMatch(/^preview-[a-z-]+-(320|640)\.(avif|webp)$/);
});

// 4 Dec 2026, the user's wish: the map reads in Gelasio, as every other page (it was Poppins);
// nothing on it asks for Poppins any more. The same day its containers took the atlas look ("all
// the containers need to match the rest of the site"), so its panels' titles are the atlas's
// Gelasio too, as on every other page (TravelFont stays on the passport's book)
test('the map reads in Gelasio, its panels’ titles too, and never fetches Poppins', { tag: '@phone' }, async ({ page }) => {
  const fonts = [];
  page.on('request', (request) => {
    if (request.resourceType() === 'font') fonts.push(request.url().split('/').pop().split('?')[0]);
  });
  await openMap(page);
  const familyOf = (locator) => locator.evaluate((el) => getComputedStyle(el).fontFamily);
  expect(await familyOf(page.locator('body'))).toMatch(/^"?Gelasio"?, Georgia/);
  const list = await openTool(page, 'Country list', 'Countries');
  expect(await familyOf(list.getByRole('heading', { name: 'Countries', exact: true }))).toMatch(/^"?Gelasio"?, Georgia/);
  expect(await familyOf(list.getByText('Afghanistan', { exact: true }).first())).toMatch(/^"?Gelasio"?, Georgia/);
  await expect
    .poll(() => page.evaluate(() => [...document.fonts].some((face) => face.family.replace(/"/g, '') === 'Gelasio' && face.status === 'loaded')))
    .toBe(true);
  expect(fonts.some((file) => file.startsWith('Gelasio'))).toBe(true);
  expect(fonts.filter((file) => /poppins/i.test(file))).toEqual([]);
});

// 27 Nov 2026, the user's wish: Settings says who the map is for, the choices behind a button
test('Settings keeps who the map is for behind “Change map type”', async ({ page }) => {
  await openMap(page);
  const thisMap = await openThisMapSettings(page);
  await expect(thisMap.locator('[data-map-type] p')).toContainText('A couple');
  await expect(thisMap.getByRole('group', { name: 'Who is this map for?' })).toHaveCount(0);
  const change = thisMap.getByRole('button', { name: 'Change map type' });
  await expect(change).toHaveAttribute('aria-expanded', 'false');
  await change.click();
  await expect(change).toHaveAttribute('aria-expanded', 'true');
  const choices = thisMap.getByRole('group', { name: 'Who is this map for?' });
  await expect(choices).toBeVisible();
  await expect(choices.getByRole('radio', { name: /^A couple/ })).toBeChecked();
  await choices.getByText('A family', { exact: true }).click();
  await expect(thisMap.locator('[data-map-type] p')).toContainText('A family');
  await thisMap.getByRole('button', { name: 'Save map' }).click();
  await expect(thisMap.getByRole('status').filter({ hasText: 'Saved' })).toBeVisible();
  // Saved, the form starts afresh with the choices put away again
  await expect(thisMap.getByRole('group', { name: 'Who is this map for?' })).toHaveCount(0);
  await expect(thisMap.locator('[data-map-type] p')).toContainText('A family');
});
