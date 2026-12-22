import { test, expect, openMap, openSettings, settingsPart } from './fixtures.js';

// The landmark pins setting (17 Nov 2026, the user's wish: finer control of the dots) and the
// traveller dropdowns in Settings, which stay the same height whatever country is chosen.
// The seeded map has 13 passport stamps (src/dev/mock/seed.js).

const pins = (page) => page.locator('[data-landmark-pins]');

// In Settings' "Map overlays" (18 Dec 2026, the user's redesign of Settings)
async function choosePins(page, label) {
  const { settings, part } = await openSettings(page, 'Map overlays');
  await part.getByRole('radio', { name: label, exact: true }).check();
  await settings.getByRole('button', { name: 'Close Settings' }).click();
  await expect(settings).toBeHidden();
}

test('the landmark pins show only the passport’s, when zoomed in, always, or not at all', async ({ page }) => {
  await openMap(page);
  // The default (18 Nov 2026): only the passport's, whatever the zoom
  await expect(pins(page)).toHaveAttribute('data-landmark-pins', '0');
  // The passport's 25: 13 photos' and the 12 heritage sites ticked (data/demoTravels.js)
  await expect(pins(page)).toHaveAttribute('data-stamped-pins', '25');

  // When zoomed in: the whole world is too far out for them
  await choosePins(page, 'When zoomed in');
  await expect(pins(page)).toHaveCount(0);

  await choosePins(page, 'Always, at every zoom');
  await expect(pins(page)).toHaveCount(1);
  await expect.poll(async () => Number(await pins(page).getAttribute('data-landmark-pins'))).toBeGreaterThan(0);

  await choosePins(page, 'Off');
  await expect(pins(page)).toHaveCount(0);
});

// 18 Dec 2026, the user's design: one choice to a row, under its heading, beside the switches
// (two to a row on large screens from 14 Dec 2026 until then)
test('the landmark pins’ choices are one to a row, each on one line', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const { part } = await openSettings(page, 'Map overlays');
  const choices = part.locator('[data-landmark-pins-picker] label');
  await expect(choices).toHaveCount(4);
  const boxes = await choices.evaluateAll((labels) => labels.map((label) => label.getBoundingClientRect().toJSON()));
  const tops = boxes.map((box) => Math.round(box.top));
  expect(new Set(tops).size).toBe(4);
  for (let i = 1; i < 4; i++) expect(tops[i]).toBeGreaterThan(tops[i - 1]);
  // Each on one line, all one height, the long one too
  expect(new Set(boxes.map((box) => Math.round(box.height))).size).toBe(1);
});

// 14 Dec 2026, the user's report: a press on Settings' empty space, then a key (a screenshot's),
// drew a gold box round everything: the part's focus ring (the tab panel's until 18 Dec 2026)
test('a press on Settings’ text, then a key, rings nothing', async ({ page }) => {
  await openMap(page);
  const { part } = await openSettings(page, 'Map style');
  await part.getByText('Visible to everyone you share this map with.', { exact: true }).click();
  await page.keyboard.press('Shift');
  const focused = await page.evaluate(() => {
    const el = document.activeElement;
    return { part: el.getAttribute('data-settings-section'), outline: getComputedStyle(el).outlineStyle };
  });
  expect(focused).toEqual({ part: 'style', outline: 'none' });
});

test('a traveller’s two country dropdowns are the same height, even with a long name chosen', async ({ page }) => {
  await openMap(page);
  await openSettings(page, 'This map');
  const born = page.locator('#traveller-0-birth');
  const favourite = page.locator('#traveller-0-favourite');
  await favourite.selectOption('VC');
  // The full name is there to read on hover
  await expect(favourite).toHaveAttribute('title', 'Saint Vincent and the Grenadines');
  const [a, b] = await Promise.all([born.boundingBox(), favourite.boundingBox()]);
  expect(Math.round(a.height)).toBe(Math.round(b.height));
});

// 22 Nov 2026 (the user's report): choosing a style or a map type low down in Settings moved
// the whole map page up, leaving a blank strip at the bottom. Each card's radio is hidden
// (sr-only, absolutely placed), and without a positioned card it was placed against the page,
// far below the scrolled panel, so focusing it scrolled the page to show it.
test('choosing a style or a map type low in Settings leaves the map page where it is', async ({ page }) => {
  await openMap(page);
  const { part: settings } = await openSettings(page, 'Map style');
  const frame = page.locator('[data-map-style]:has(#main-content)');
  const pageMoved = () =>
    frame.evaluate((el) => Math.round(el.scrollTop + document.scrollingElement.scrollTop + el.getBoundingClientRect().top));

  for (const name of ['Detailed', 'Starry night', 'Regular', 'World map']) {
    const named = { name: new RegExp(`^${name}`) };
    const radio = settings.getByRole('radio', named);
    const card = settings.locator('label').filter({ has: page.getByRole('radio', named) });
    await card.scrollIntoViewIfNeeded();
    await card.click();
    await expect(radio).toBeChecked();
    expect(await pageMoved()).toBe(0);
  }
});

// 18 Dec 2026, the user's design: dashed lines between Settings' parts' sections, down between its
// two columns, and between each two switches; Help's buttons apart from its switches (15 Dec 2026)
test('dashed lines part Settings’ sections, its columns and its switches, and Help’s buttons sit apart', async ({ page }) => {
  await openMap(page);
  const { settings, part: style } = await openSettings(page, 'Map style');
  const borders = (locator, side) =>
    locator.evaluate((box, edge) => {
      const s = getComputedStyle(box);
      return { style: s[`border${edge}Style`], width: s[`border${edge}Width`] };
    }, side);

  // Map style: a line under the styles, none under the map type, which ends the part
  expect(await borders(style.locator('[data-map-style-picker]'), 'Bottom')).toEqual({ style: 'dashed', width: '2px' });
  expect((await borders(style.locator('[data-map-type-picker]'), 'Bottom')).width).toBe('0px');

  // Map details: two columns, a line down between them, and one between each two switches
  const details = await settingsPart(settings, 'Map details');
  expect(await borders(details.locator('[data-settings-column="right"]'), 'Left')).toEqual({ style: 'dashed', width: '2px' });
  const rows = details.locator('[data-setting-group="map"] [data-setting-row]');
  expect((await borders(rows.first(), 'Top')).width).toBe('0px');
  expect((await borders(rows.nth(1), 'Top')).style).toBe('dashed');

  // Help's buttons: further below the last switch than the switches are from each other
  const preferences = await settingsPart(settings, 'Preferences');
  const room = await preferences.locator('[data-help-buttons]').evaluate((buttons) => {
    const help = buttons.closest('fieldset');
    const switches = [...help.querySelectorAll('[data-setting-row]')].filter((row) => row.offsetParent);
    const last = switches.at(-1).getBoundingClientRect();
    const before = switches.at(-2).getBoundingClientRect();
    return { above: buttons.querySelector('button').getBoundingClientRect().top - last.bottom, between: last.top - before.bottom };
  });
  expect(room.above).toBeGreaterThanOrEqual(room.between + 10);
});

// 19 Dec 2026, the user's reports: "Bronze" ran past the part's edge and gave it a sideways
// scrollbar, and Gold's ring was cut off at its edge; and on a smaller screen the 68rem panel ran
// off it. On a laptop's screen and a big one: the panel on the screen, every part as wide as its
// box, and choosing a metal moving nothing
for (const size of [
  { width: 1024, height: 768 },
  { width: 1536, height: 864 },
]) {
  test(`Settings fits a ${size.width}px screen, no part scrolls sideways, and a metal’s ring moves nothing`, async ({ page }) => {
    await page.setViewportSize(size);
    await openMap(page);
    const { settings, part: style } = await openSettings(page, 'Map style');
    await expect(style).toBeVisible();
    const box = await settings.boundingBox();
    expect(box.x).toBeGreaterThanOrEqual(0);
    expect(box.x + box.width).toBeLessThanOrEqual(size.width);
    // Beside the toolbar, never under it
    const tools = await page.locator('nav[aria-label="Map tools"]').boundingBox();
    expect(box.x + box.width).toBeLessThanOrEqual(tools.x + 1);

    const sideways = () =>
      settings.locator('[data-settings-part]').evaluate((part) => ({ content: part.scrollWidth, box: part.clientWidth, scroll: getComputedStyle(part).overflowX }));
    for (const name of ['Map style', 'Visited places', 'Custom design', 'Map overlays', 'Map details', 'Preferences', 'This map', 'Plan', 'Import and download']) {
      await settingsPart(settings, name);
      const shown = await sideways();
      expect(shown.content, name).toBeLessThanOrEqual(shown.box);
      expect(shown.scroll).toBe('hidden');
    }

    // The metals: each name over its controls, all three on one line, nothing moving for Gold's ring
    const visited = await settingsPart(settings, 'Visited places');
    await visited.locator('[data-visited-look-card="BOTH"]').click();
    const metals = visited.locator('[data-finish]');
    await expect(metals).toHaveCount(3);
    const places = () => metals.evaluateAll((buttons) => buttons.map((b) => { const r = b.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width)]; }));
    const before = await places();
    expect(new Set(before.map(([, top]) => top)).size).toBe(1);
    await visited.getByRole('button', { name: 'Gold' }).click();
    await expect(visited.getByRole('button', { name: 'Gold' })).toHaveAttribute('aria-pressed', 'true');
    expect(await places()).toEqual(before);
    // Its ring inside the part
    const part = await visited.locator('xpath=ancestor::*[@data-settings-part]').boundingBox();
    const frame = await visited.locator('[data-finish="GOLD"] [data-finish-frame]').boundingBox();
    expect(frame.x).toBeGreaterThanOrEqual(part.x);
    const shown = await sideways();
    expect(shown.content).toBeLessThanOrEqual(shown.box);
  });
}

// 19 Dec 2026, the user's wish: "a stamp for your plan level. a cool stamp like we have in the
// stats panel". The test user's main map, on their Business plan
test('Settings’ Plan shows the map’s class as a stamp, and why it travels in it', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const { part } = await openSettings(page, 'Plan');
  const stamp = part.locator('[data-plan-stamp]');
  await expect(stamp).toBeVisible();
  await expect(stamp).toHaveAttribute('data-plan-stamp', 'REGULAR');
  await expect(part.getByRole('img', { name: 'Travel class: Business Class' })).toBeVisible();
  await expect(stamp.locator('[data-plan-word]')).toHaveText('BUSINESS');
  await expect(stamp.locator('[data-plan-stars] polygon')).toHaveCount(2);
  await expect(part.getByRole('heading', { name: 'This map travels Business Class' })).toBeVisible();
  await expect(part.getByText('Your main map, so it travels on your Business plan.')).toBeVisible();
  await expect(part.getByRole('link', { name: /Your plan and billing/ })).toHaveAttribute('href', '/account#account-plan-heading');
  // Its words in the part, never past its edge
  const box = await part.boundingBox();
  const drawn = await stamp.boundingBox();
  expect(drawn.x).toBeGreaterThanOrEqual(box.x - 1);
  expect(drawn.x + drawn.width).toBeLessThanOrEqual(box.x + box.width + 1);
});

// 22 Dec 2026, the user's wish: "a similar tab design on the settings panel on the map page as we
// did for the one shots", then "the semi circles are a little too big and the icons are a little
// too small"
test('Settings’ list is slim tickets: an icon on each stub, small punched notches, the one showing burgundy', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const phone = (page.viewportSize()?.width ?? 0) < 768;
  const { settings } = await openSettings(page);
  const rows = settings.locator('[data-settings-item]');
  await expect(rows.first()).toBeVisible();
  const look = await rows.first().evaluate((button) => {
    const ticket = button.closest('li');
    const stub = button.querySelector('[data-settings-stub]').getBoundingClientRect();
    const notches = [...ticket.querySelectorAll('.stub-ticket-notch')].map((n) => n.getBoundingClientRect());
    const icon = button.querySelector('[data-settings-stub] svg').getBoundingClientRect();
    return {
      classes: [...ticket.classList],
      overflow: getComputedStyle(ticket).overflow,
      notches: notches.length,
      size: notches[0].width,
      middle: notches[0].left + notches[0].width / 2,
      line: stub.right - 1,
      top: notches[0].top + notches[0].height / 2,
      edge: ticket.getBoundingClientRect().top,
      icon: icon.height,
    };
  });
  expect(look.classes).toEqual(expect.arrayContaining(['stub-ticket', 'stub-ticket-slim']));
  // Each notch a small half circle, its middle on the stub's dashed line and on the ticket's top
  expect(look.overflow).toBe('hidden');
  expect(look.notches).toBe(2);
  expect(look.size).toBe(14);
  expect(Math.abs(look.middle - look.line)).toBeLessThan(1.5);
  expect(Math.abs(look.top - look.edge)).toBeLessThan(2);
  expect(look.icon).toBe(24);
  // Its name is still just its words
  await expect(rows.first()).toHaveAccessibleName('Map style');
  if (phone) {
    // The list alone, none marked
    await expect(settings.locator('[data-settings-ticket="chosen"]')).toHaveCount(0);
    return;
  }
  // The one showing burgundy with the brighter gold edge
  const chosen = settings.locator('[data-settings-ticket="chosen"]');
  await expect(chosen).toHaveCount(1);
  await expect(chosen.locator('[data-settings-item]')).toHaveAttribute('data-settings-item', 'style');
  await expect(chosen).toHaveCSS('border-top-color', 'rgb(237, 189, 100)');
  const other = settings.locator('[data-settings-item="details"]').locator('xpath=..');
  expect(await chosen.evaluate((el) => getComputedStyle(el).backgroundImage)).not.toBe(await other.evaluate((el) => getComputedStyle(el).backgroundImage));
  // All nine fit the panel with no scrollbar
  const list = settings.locator('[data-settings-list]');
  expect(await list.evaluate((el) => el.scrollHeight <= el.clientHeight + 1)).toBe(true);
});
