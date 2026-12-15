import { test, expect, openMap, openTool } from './fixtures.js';

// The landmark pins setting (17 Nov 2026, the user's wish: finer control of the dots) and the
// traveller dropdowns in Settings, which stay the same height whatever country is chosen.
// The seeded map has 13 passport stamps (src/dev/mock/seed.js).

const pins = (page) => page.locator('[data-landmark-pins]');

async function choosePins(page, label) {
  const settings = await openTool(page, 'Map settings', 'Settings');
  await settings.getByRole('radio', { name: label, exact: true }).check();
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

// 14 Dec 2026, the user's wish: two to a row on large screens, one under another on phones
test('the landmark pins’ choices are two to a row on a large screen, each on one line', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const settings = await openTool(page, 'Map settings', 'Settings');
  const choices = settings.locator('[data-landmark-pins-picker] label');
  await expect(choices).toHaveCount(4);
  const boxes = await choices.evaluateAll((labels) => labels.map((label) => label.getBoundingClientRect().toJSON()));
  const tops = boxes.map((box) => Math.round(box.top));
  const wide = (page.viewportSize()?.width ?? 0) >= 1024;
  if (wide) {
    // When zoomed in | Always, at every zoom; Only the landmarks in your passport | Off
    expect(tops[0]).toBe(tops[1]);
    expect(tops[2]).toBe(tops[3]);
    expect(tops[2]).toBeGreaterThan(tops[0]);
    // The long one on one line, as tall as the others
    expect(Math.round(boxes[2].height)).toBe(Math.round(boxes[3].height));
  } else {
    expect(new Set(tops).size).toBe(4);
  }
});

// 14 Dec 2026, the user's report: a press on Settings' empty space, then a key (a screenshot's),
// drew a gold box round everything: the tab panel's focus ring
test('a press on Settings’ text, then a key, rings nothing', async ({ page }) => {
  await openMap(page);
  const settings = await openTool(page, 'Map settings', 'Settings');
  await settings.getByText('Everyone who opens this map sees it in this style', { exact: false }).click();
  await page.keyboard.press('Shift');
  const focused = await page.evaluate(() => {
    const el = document.activeElement;
    return { role: el.getAttribute('role'), ringed: el.matches(':focus-visible'), outline: getComputedStyle(el).outlineStyle };
  });
  expect(focused).toEqual({ role: 'tabpanel', ringed: true, outline: 'none' });
});

test('a traveller’s two country dropdowns are the same height, even with a long name chosen', async ({ page }) => {
  await openMap(page);
  const settings = await openTool(page, 'Map settings', 'Settings');
  await settings.getByRole('tab', { name: 'This map' }).click();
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
  const settings = await openTool(page, 'Map settings', 'Settings');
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

// 15 Dec 2026, the user's wishes: a dashed line between all of Settings' sections, and more room
// between Help's buttons and the switches above them
test('a dashed line parts every section of Settings, and Help’s buttons sit apart from its switches', async ({ page }) => {
  await openMap(page);
  const settings = await openTool(page, 'Map settings', 'Settings');

  // Each section's foot (each group of switches too): dashed but the last, which ends the panel
  const feet = (selector) =>
    settings.locator(selector).evaluate((box) =>
      [...box.children].map((section) => {
        const style = getComputedStyle(section);
        return { style: style.borderBottomStyle, width: style.borderBottomWidth };
      }),
    );
  const sections = await feet('[data-settings-view]');
  expect(sections.length).toBeGreaterThan(6);
  expect(sections.slice(0, -1).every((foot) => foot.style === 'dashed' && foot.width === '2px')).toBe(true);
  // No line under the last (its style is the reset's solid, at no width)
  expect(sections.at(-1).width).toBe('0px');
  const groups = await feet('[data-setting-groups]');
  expect(groups.length).toBe(5);
  expect(groups.slice(0, -1).every((foot) => foot.style === 'dashed')).toBe(true);
  expect(groups.at(-1).width).toBe('0px');

  // Help's buttons: further below the last switch than the switches are from each other
  const room = await settings.locator('[data-help-buttons]').evaluate((buttons) => {
    const help = buttons.closest('fieldset');
    // Each switch's row (its track and its words)
    const switches = [...help.querySelectorAll('[data-switch]')].map((track) => track.parentElement);
    const last = switches.at(-1).getBoundingClientRect();
    const before = switches.at(-2).getBoundingClientRect();
    return { above: buttons.querySelector('button').getBoundingClientRect().top - last.bottom, between: last.top - before.bottom };
  });
  expect(room.above).toBeGreaterThanOrEqual(room.between + 10);

  // This map's last section, the free month, has its line above it as the rest do
  await settings.getByRole('tab', { name: 'This map' }).click();
  const top = await settings.locator('[data-free-month-section]').evaluate((section) => getComputedStyle(section).borderTopStyle);
  expect(top).toBe('dashed');
});
