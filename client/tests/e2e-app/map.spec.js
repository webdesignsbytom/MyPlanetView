import { test, expect, HOME_MAP, MOCK_STORE_KEY, REGION_COUNT, expectStats, openMap, openSettings, openStats, openTool, pressCountry, showsBanner, settingsPart, showTools, toolbar } from './fixtures.js';

test.describe('The map page', () => {
  test('opens the default map with its stats', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    await expect(page).toHaveTitle(new RegExp(HOME_MAP.replace(/[&']/g, '.')));
    await expect(page.getByRole('heading', { level: 1, name: HOME_MAP })).toBeAttached();
    // Wide screens show the map's name on the banner, top centre; there's no title tag on any
    // screen ("Your maps" opens from the toolbar)
    if (showsBanner(page)) {
      const banner = page.getByRole('region', { name: 'Map banner' });
      await expect(banner).toContainText(HOME_MAP);
      // Its words can't be highlighted (4 Dec 2026, the user's wish): a triple-click selects nothing
      await banner.locator('[data-banner-band] p').click({ clickCount: 3 });
      expect(await page.evaluate(() => window.getSelection().toString())).toBe('');
    } else await expect(page.getByRole('region', { name: 'Map banner' })).toHaveCount(0);
    await expect(page.getByRole('button', { name: /\. Switch map$/ })).toHaveCount(0);
    await expectStats(page, '20 countries, 5 continents, 16 photos');

    // The owner's tools, every one on every screen: a column of stamps on wide screens; on a
    // phone a "Menu" button at the top right that drops them all, with their names
    // (MapToolbar, 16 Nov 2026: the bottom row went, and with it the three it had no room for)
    const wide = page.viewportSize().width >= 768;
    const tools = [
      'Home page',
      'Your maps',
      'Travel statistics',
      'Country list',
      'Where to go next',
      'Timeline',
      'Badges and goals',
      'Photo album',
      'Share this map',
      'Map settings',
    ];
    const menu = toolbar(page).getByRole('button', { name: 'Menu', exact: true });
    if (!wide) {
      await expect(menu).toHaveAttribute('aria-expanded', 'false');
      // Top right, and nothing along the bottom
      const box = await menu.boundingBox();
      expect(box.x + box.width).toBeGreaterThan(page.viewportSize().width - 40);
      expect(box.y).toBeLessThan(40);
      await expect(toolbar(page).getByRole('button', { name: 'Country list', exact: true })).toBeHidden();
    } else await expect(menu).toBeHidden();
    await showTools(page);
    for (const label of tools) await expect(toolbar(page).getByRole('button', { name: label, exact: true })).toBeVisible();
    // The phone's menu writes the counts under the statistics, and shuts with Escape, focus
    // back on its button
    if (!wide) {
      await expect(toolbar(page).getByRole('button', { name: /^Travel statistics/ })).toContainText('20 countries, 5 continents, 16 photos');
      await page.keyboard.press('Escape');
      await expect(menu).toHaveAttribute('aria-expanded', 'false');
      await expect(menu).toBeFocused();
    }

    // The stats panel opens from its stamp, or the menu
    await openStats(page);
    const stats = page.getByRole('dialog', { name: 'Travel statistics' });
    await expect(stats).toBeVisible();
    // In the order the user drew them (18 Dec 2026): the share of the world in its postmark, then
    // countries, continents (of 7), regions (of every region), special places (of 5), photos,
    // landmarks (stamped: confirmed matches, the owner counting the one on a hidden photo too),
    // World Heritage Sites, trips, then how far (docs/API.md "Stats"): the days away on the demo
    // couple's 11 completed trips, the longest trip (23 Nov 2026), the furthest place from the
    // UK, the distance home and back
    await expect(stats.getByRole('definition')).toHaveText([
      '8.8%',
      '20 of 226 countries',
      '20',
      '5 of 7',
      `0 of ${REGION_COUNT}`,
      '0 of 5',
      '16',
      '25 of 1,366',
      '22 of 1,273',
      '15',
      '282', '(completed trips)', '190 days', 'A year off: around the world', 'New Zealand', 'About 11,700 miles from the United Kingdom',
      // Distance travelled last, in the map's unit alone (15 Dec 2026, the user's wishes)
      '62,900 miles',
    ]);
    // Charlie went to Lisbon alone, Alex to Vienna
    await expect(stats.getByRole('region', { name: 'Each traveller, from completed trips' }).getByRole('listitem')).toHaveText([
      /Charlie\s*17 countries · 278 days/,
      /Alex\s*17 countries · 277 days/,
    ]);
  });

  test('a country pressed on the map is marked visited, then wanted, then cleared', { tag: '@phone' }, async ({ page, hasTouch }) => {
    await openMap(page);
    const germany = page.locator('[data-code="DE"]');
    await expect(germany).toHaveAttribute('data-been', 'false');
    // The goal tag comes with the badges, under the title (on a phone, folded behind its flag,
    // still over the map): press once it's there, or the press can land on it. On a phone the
    // flag steps aside while a note shows in its place (19 Dec 2026), so it's only in the page
    const wide = page.viewportSize().width >= 768;
    if (wide) await expect(page.getByRole('button', { name: /^Next goal:/ })).toBeVisible();
    else await expect(page.getByRole('button', { name: 'Next goal', exact: true, includeHidden: true })).toBeAttached();

    await pressCountry(page, 'DE', { touch: hasTouch });
    const panel = page.getByRole('dialog', { name: 'Germany' });
    await expect(panel).toBeVisible();
    await expect(panel.getByText('Europe', { exact: true })).toBeVisible();
    await expect(panel.getByText('No photos from Germany yet.')).toBeVisible();
    const status = panel.getByRole('combobox', { name: 'Been there?' });
    await expect(status).toHaveValue('');

    await status.selectOption('Visited');
    await expectStats(page, '21 countries, 5 continents, 16 photos');
    await expect(germany).toHaveAttribute('data-been', 'true');
    await expect(panel.getByLabel('First went')).toBeVisible();

    // The country list agrees
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('germ');
    await expect(list.getByRole('button', { name: 'Status for Germany: Visited' })).toBeVisible();

    // Its name in the list opens it again: want to go
    await list.getByRole('button', { name: 'Germany', exact: true }).click();
    const again = page.getByRole('dialog', { name: 'Germany' });
    await again.getByRole('combobox', { name: 'Been there?' }).selectOption('Want to go');
    await expectStats(page, '20 countries, 5 continents, 16 photos');
    await expect(germany).toHaveAttribute('data-been', 'false');
    await expect(again.getByLabel('First went')).toHaveCount(0);

    // Cleared
    await again.getByRole('combobox', { name: 'Been there?' }).selectOption('Not yet');
    await expect(again.getByRole('combobox', { name: 'Been there?' })).toHaveValue('');
    const listAgain = await openTool(page, 'Country list', 'Countries');
    await listAgain.getByRole('searchbox', { name: 'Search countries' }).fill('germ');
    await expect(listAgain.getByRole('button', { name: 'Status for Germany: Not yet' })).toBeVisible();
    await expectStats(page, '20 countries, 5 continents, 16 photos');

    // Kept: a reload shows the same
    await page.reload();
    await expectStats(page, '20 countries, 5 continents, 16 photos');
  });

  test('the ticket’s dropdown and date are a step slimmer than the same fields elsewhere, on every screen', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('spain');
    await list.getByRole('button', { name: 'Spain', exact: true }).click();
    const panel = page.getByRole('dialog', { name: 'Spain' });
    const status = panel.getByRole('combobox', { name: 'Been there?' });
    const date = panel.getByLabel('First went');
    await expect(date).toBeVisible();
    const padding = (field) => field.evaluate((el) => [getComputedStyle(el).paddingTop, getComputedStyle(el).paddingBottom]);
    // In the stub from md up, at the head of the content on a phone: py-1 on both (27 Nov 2026,
    // the user's wish: on a phone "Been there?" was taller, py-2 as other fields are)
    const inStub = (await panel.locator('aside [data-status-controls]').count()) > 0;
    expect(await padding(status)).toEqual(['4px', '4px']);
    expect(await padding(date)).toEqual(['4px', '4px']);
    expect(inStub).toBe(page.viewportSize().width >= 768);
    // ...so the dropdown is as tall on a phone as on a wide screen
    const height = await status.evaluate((el) => el.getBoundingClientRect().height);
    expect(height).toBeLessThan(40);
  });

  // 15 Dec 2026, the user's wishes: "dividing lines between the buttons, the capital and the
  // landmarks", "get rid of the clear date button", and "a border above Life's One Shots"
  test('the ticket has thin lines between its buttons, the capital, the landmarks and Life’s One Shots, and no “Clear date”', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    const ticket = page.getByRole('dialog', { name: 'France' });
    const date = ticket.getByLabel('First went');
    await expect(date).not.toHaveValue('');
    await expect(ticket.getByText('Clear date')).toHaveCount(0);

    const rules = ticket.locator('[data-ticket-rule]');
    await expect(rules).toHaveCount(3);
    const capital = ticket.locator('[data-country-capitals]');
    const landmarks = ticket.locator('#landmarks-FR');
    const oneShots = ticket.locator('[data-one-shots-here="FR"]');
    await expect(capital).toContainText('Capital: Paris');
    await expect(landmarks).toBeVisible();
    await expect(oneShots).toBeAttached();
    // Every place in one reading: one by one, the ticket's lists still filling in moved what
    // came after a line between two readings (19 Dec 2026, a phone: the capital read 87px lower)
    const at = await ticket.evaluate((el) => {
      // Plain numbers: a DOMRect's are getters, which don't cross back to the test
      const box = (node) => {
        const { y, width, height } = node.getBoundingClientRect();
        return { y, width, height };
      };
      const [first, second, third] = [...el.querySelectorAll('[data-ticket-rule]')].map(box);
      return {
        first,
        second,
        third,
        capital: box(el.querySelector('[data-country-capitals]')).y,
        landmarks: box(el.querySelector('#landmarks-FR')).y,
        oneShots: box(el.querySelector('[data-one-shots-here="FR"]')).y,
      };
    });
    const { first, second, third } = at;
    // A line you can see, across the content
    expect(first.height).toBeGreaterThan(0);
    expect(first.width).toBeGreaterThan(200);
    expect(first.y).toBeLessThan(at.capital);
    expect(second.y).toBeGreaterThan(at.capital);
    expect(second.y).toBeLessThan(at.landmarks);
    // The last above Life's One Shots, below the landmarks, as wide as the others
    expect(third.y).toBeGreaterThan(at.landmarks);
    expect(third.y).toBeLessThan(at.oneShots);
    expect(Math.round(third.width)).toBe(Math.round(first.width));
  });

  // 15 Dec 2026, the user's report: the jump scrolled the whole ticket, its header and close
  // stamp out of reach, leaving a gap at its foot
  test('“Go to the landmarks” scrolls only the ticket’s content, its header and close stamp staying put', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    const ticket = page.getByRole('dialog', { name: 'France' });
    const close = ticket.getByRole('button', { name: 'Close France' });
    const heading = ticket.getByRole('heading', { level: 2, name: 'France' });
    const [closeBefore, headingBefore] = [await close.boundingBox(), await heading.boundingBox()];
    await ticket.getByRole('button', { name: 'Go to the landmarks' }).click();
    const landmarks = ticket.locator('#landmarks-FR');
    await expect(landmarks).toBeFocused();
    const scroll = ticket.locator('[data-ticket-scroll]');
    await expect.poll(() => scroll.evaluate((box) => box.scrollTop)).toBeGreaterThan(0);
    // Settled at the landmarks' heading, at the top of the content
    await expect
      .poll(async () => {
        const [box, top] = [await scroll.boundingBox(), await landmarks.boundingBox()];
        return Math.abs(top.y - box.y) < 40;
      })
      .toBe(true);
    // Nothing round the content moved
    expect(await ticket.evaluate((el) => el.scrollTop)).toBe(0);
    const [closeAfter, headingAfter] = [await close.boundingBox(), await heading.boundingBox()];
    expect(Math.abs(closeAfter.y - closeBefore.y)).toBeLessThan(1);
    expect(Math.abs(headingAfter.y - headingBefore.y)).toBeLessThan(1);
    await expect(close).toBeInViewport();
    await close.click();
    await expect(ticket).toHaveCount(0);
  });

  // 27 Nov 2026, the user's wish: a place not been to waited on a spinner for photos it can't have
  test('a place not been to opens with no photos to wait for', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    // Watch for the photos' spinner from before the ticket opens
    await page.evaluate(() => {
      window.__photosSpinner = false;
      new MutationObserver(() => {
        if ([...document.querySelectorAll('[role="status"]')].some((el) => el.textContent.includes('Loading photos'))) window.__photosSpinner = true;
      }).observe(document.body, { childList: true, subtree: true, characterData: true });
    });
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('germany');
    await list.getByRole('button', { name: 'Germany', exact: true }).click();
    const ticket = page.getByRole('dialog', { name: 'Germany' });
    await expect(ticket.getByText('No photos from Germany yet.')).toBeVisible();
    expect(await page.evaluate(() => window.__photosSpinner)).toBe(false);
  });

  test('the country list filters, searches and sets statuses', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    // Every country, special place and region showing
    await expect(list.getByText(/^(\d+) of \1 countries, (\d+) of \2 special places, (\d+) of \3 regions$/)).toBeVisible();

    const show = list.getByRole('combobox', { name: 'Show' });
    await show.selectOption('Visited');
    // The demo couple's 18 visited (and 2 lived in)
    await expect(list.getByText(/^18 of \d+ countries, 0 of \d+ special places, 0 of \d+ regions$/)).toBeVisible();
    for (const name of ['France', 'Spain', 'Italy', 'Portugal', 'Netherlands']) {
      await expect(list.getByRole('button', { name: `Status for ${name}: Visited` })).toBeVisible();
    }
    await show.selectOption('Want to go');
    await expect(list.getByText(/^3 of \d+ countries, 0 of \d+ special places, 0 of \d+ regions$/)).toBeVisible();
    await expect(list.getByRole('button', { name: 'Status for Japan: Want to go' })).toBeVisible();

    await show.selectOption('All places');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('braz');
    await expect(list.getByText(/^1 of \d+ countries, 0 of \d+ special places, 0 of \d+ regions$/)).toBeVisible();

    // The row's button turns into the real dropdown, focused and opened (a customizable
    // select: focus is then on its chosen option, inside it)
    await list.getByRole('button', { name: 'Status for Brazil: Not yet' }).click();
    const select = list.getByRole('combobox', { name: 'Status for Brazil' });
    await expect.poll(() => select.evaluate((el) => el.contains(document.activeElement))).toBe(true);
    await select.selectOption('Lived there');
    await expectStats(page, '21 countries, 6 continents, 16 photos');
    // Leaving it turns it back into a button showing the new status
    await list.getByRole('heading', { name: 'Countries' }).click();
    await expect(list.getByRole('button', { name: 'Status for Brazil: Lived there' })).toBeVisible();

    await list.getByRole('searchbox', { name: 'Search countries' }).fill('');
    await show.selectOption('Lived there');
    await expect(list.getByText(/^3 of \d+ countries, 0 of \d+ special places, 0 of \d+ regions$/)).toBeVisible();
    await expect(list.getByRole('button', { name: /^Status for (United Kingdom|Ireland|Brazil): Lived there$/ })).toHaveCount(3);
  });
});

test.describe('Map settings', () => {
  test('the style and a switch are saved to the profile and kept after a reload', async ({ page }) => {
    await openMap(page);
    const mapFrame = page.locator('[data-map-style]:has(#main-content)');
    await expect(mapFrame).toHaveAttribute('data-map-style', 'animated');

    // Settings opens on its first part, Map style (18 Dec 2026, the user's redesign)
    const { settings } = await openSettings(page);
    await expect(settings.locator('[data-settings-nav]').getByRole('button', { name: 'Map style', exact: true })).toHaveAttribute('aria-current', 'true');
    const style = settings.getByRole('region', { name: 'Map style', exact: true });
    // The radios are hidden inside picture cards: press the card's name
    await style.getByText('Old map', { exact: true }).click();
    await expect(style.getByRole('radio', { name: 'Old map' })).toBeChecked();
    await expect(mapFrame).toHaveAttribute('data-map-style', 'old-map');

    const details = await settingsPart(settings, 'Map details');
    const grid = details.getByRole('switch', { name: 'Latitude and longitude lines' });
    await expect(grid).toBeChecked();
    await details.getByText('Latitude and longitude lines', { exact: true }).click();
    await expect(grid).not.toBeChecked();
    // Its labels need the lines
    await expect(details.getByRole('switch', { name: 'Label the lines' })).toBeDisabled();

    // Saved to the profile a moment later (the mock's store), then this browser's own copy
    // is dropped, so the reload can only get them from the profile
    await expect
      .poll(() => page.evaluate((key) => JSON.parse(localStorage.getItem(key) || 'null')?.mapSettings, MOCK_STORE_KEY))
      .toMatchObject({ style: 'old-map', showGrid: false });
    await page.evaluate(() => localStorage.removeItem('myPlanetViewMapSettings'));
    await page.reload();

    await expect(mapFrame).toHaveAttribute('data-map-style', 'old-map');
    const { settings: reopened } = await openSettings(page);
    await expect((await settingsPart(reopened, 'Map style')).getByRole('radio', { name: 'Old map' })).toBeChecked();
    await expect((await settingsPart(reopened, 'Map details')).getByRole('switch', { name: 'Latitude and longitude lines' })).not.toBeChecked();
  });
});

test.describe('Keyboard', () => {
  test('a panel opens from its stamp, closes with Escape and gives focus back', async ({ page }) => {
    await openMap(page);
    const stamp = toolbar(page).getByRole('button', { name: 'Travel statistics', exact: true });
    await stamp.focus();
    await page.keyboard.press('Enter');

    const panel = page.getByRole('dialog', { name: 'Travel statistics' });
    await expect(panel.getByRole('heading', { name: 'Travel statistics' })).toBeFocused();
    await expect(stamp).toHaveAttribute('aria-pressed', 'true');

    await page.keyboard.press('Escape');
    await expect(panel).toBeHidden();
    await expect(stamp).toBeFocused();
    await expect(stamp).toHaveAttribute('aria-pressed', 'false');
  });

  test('a country opened from the list hands focus back to the list’s stamp', async ({ page }) => {
    await openMap(page);
    const stamp = toolbar(page).getByRole('button', { name: 'Country list', exact: true });
    await stamp.focus();
    await page.keyboard.press('Enter');
    const list = page.getByRole('dialog', { name: 'Countries' });
    await expect(list.getByRole('heading', { name: 'Countries' })).toBeFocused();

    await list.getByRole('searchbox', { name: 'Search countries' }).fill('iceland');
    await list.getByRole('button', { name: 'Iceland', exact: true }).focus();
    await page.keyboard.press('Enter');
    const country = page.getByRole('dialog', { name: 'Iceland' });
    await expect(country.getByRole('heading', { name: 'Iceland' })).toBeFocused();
    await expect(country.getByRole('combobox', { name: 'Been there?' })).toHaveValue('WANT_TO_GO');

    await page.keyboard.press('Escape');
    await expect(country).toBeHidden();
    await expect(stamp).toBeFocused();
  });

  test('Escape in an open status dropdown closes only the dropdown', async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('chile');
    await list.getByRole('button', { name: 'Status for Chile: Not yet' }).focus();
    await page.keyboard.press('Enter');
    const select = list.getByRole('combobox', { name: 'Status for Chile' });
    await expect.poll(() => select.evaluate((el) => el.matches(':open'))).toBe(true);

    await page.keyboard.press('Escape');
    await expect.poll(() => select.evaluate((el) => el.matches(':open'))).toBe(false);
    await expect(list).toBeVisible();

    // Leaving the dropdown, a second Escape closes the panel
    await list.getByRole('heading', { name: 'Countries' }).focus();
    await page.keyboard.press('Escape');
    await expect(list).toBeHidden();
  });

  // Settings' list down its side (18 Dec 2026, the user's redesign; two tabs before)
  test('Settings’ list shows each part from the keyboard, focus staying on its row', async ({ page }) => {
    await openMap(page);
    const { settings } = await openSettings(page);
    const nav = settings.locator('[data-settings-nav]');
    const thisMap = nav.getByRole('button', { name: 'This map', exact: true });
    await thisMap.focus();
    await page.keyboard.press('Enter');
    await expect(thisMap).toBeFocused();
    await expect(thisMap).toHaveAttribute('aria-current', 'true');
    await expect(settings.getByRole('region', { name: 'This map', exact: true }).getByRole('textbox', { name: 'Map name' })).toHaveValue(HOME_MAP);
    await expect(settings.getByRole('region', { name: 'Map style', exact: true })).toBeHidden();
    const style = nav.getByRole('button', { name: 'Map style', exact: true });
    await style.focus();
    await page.keyboard.press('Space');
    await expect(style).toHaveAttribute('aria-current', 'true');
    await expect(settings.getByRole('region', { name: 'Map style', exact: true })).toBeVisible();
  });
});
