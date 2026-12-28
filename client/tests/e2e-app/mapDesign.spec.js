import { test, expect, HOME_MAP, HOME_SHARE_CODE, MOCK_STORE_KEY, goInApp, makeJpeg, sharedMapReady, openMap, openSettings, openTool, pressTool, settingsPart } from './fixtures.js';

// A map's own design (docs/API.md "Map designs"; 21 Nov 2026, the user's wish): the owner
// colours countries, the names and the grid, and puts a picture of theirs on the sea, in
// Settings; the map wears it at once, keeps it, and shows it to everyone who opens the map.
// It's drawn on the map's own style, which the owner chooses for everyone too (docs/API.md
// "Map styles"; 22 Nov 2026, the user's wish).

const designed = (page) => page.locator('[data-map-design]');
const mapFrame = (page) => page.locator('[data-map-style]:has(#main-content)');
// The sea's picture on the map (MapBackground); Settings' field is data-design-picture-field
const seaPicture = (page) => page.locator('[data-design-picture] img');
// A country's colour as saved (the mock's store), for the World map's design
const savedCountry = (page, code) =>
  page.evaluate(
    ([key, place]) => JSON.parse(localStorage.getItem(key)).maps.find((m) => m.id === 'map-home')?.designs?.animated?.countries?.[place] ?? null,
    [MOCK_STORE_KEY, code],
  );
// The visited look's cards: the radio is hidden under its card, so the card is what's pressed
async function chooseLook(look, value) {
  await look.locator(`[data-visited-look-card="${value}"]`).click();
  await expect(look.locator(`[data-visited-look-card="${value}"] input`)).toBeChecked();
}
const fillOf = (page, code) =>
  page.locator(`[data-map-design] svg g[data-code="${code}"]`).first().evaluate((el) => getComputedStyle(el).fill);
const tokenOnMap = (page, name) => designed(page).evaluate((el, token) => getComputedStyle(el).getPropertyValue(token).trim(), name);

// Settings' "Custom design" (18 Dec 2026, the user's redesign of Settings: a part of its own)
async function openDesign(page) {
  const { settings, part } = await openSettings(page, 'Custom design');
  const editor = part.locator('[data-map-design-editor]');
  await expect(editor.getByRole('heading', { name: 'This map’s design' })).toBeVisible();
  return { settings, editor };
}

// How the places been to show: the map's own, in every style (docs/API.md "The visited look"),
// Settings' "Visited places"
async function openVisitedLook(page) {
  const { settings, part } = await openSettings(page, 'Visited places');
  const look = part.locator('[data-visited-look-editor]');
  await expect(look.getByRole('heading', { name: 'Places you’ve been' })).toBeVisible();
  return { settings, look };
}

// The style cards, in Settings' "Map style"
async function chooseStyle(settings, name) {
  const style = await settingsPart(settings, 'Map style');
  await style.getByText(name, { exact: true }).click();
  return style;
}

// Every place's colour, in a dialog over Settings (18 Dec 2026, the user's choice)
async function openCountryColours(page, editor) {
  await editor.getByRole('button', { name: 'Choose colours' }).click();
  const dialog = page.getByRole('dialog', { name: 'Country colours', exact: true });
  await expect(dialog).toBeVisible();
  return dialog;
}
async function closeCountryColours(dialog) {
  await dialog.getByRole('button', { name: 'Close', exact: true }).click();
  await expect(dialog).toBeHidden();
}
// A place's fill on the map page, whatever its style and whether or not it has a design
const placeFill = (page, code) =>
  page.locator(`[data-map-page] svg g[data-code="${code}"]`).first().evaluate((el) => getComputedStyle(el).fill);

async function closeSettings(settings) {
  await settings.getByRole('button', { name: 'Close Settings' }).click();
  await expect(settings).toBeHidden();
}

test('the owner colours a country, the names and the grid; the map keeps them', async ({ page }) => {
  await openMap(page);
  await expect(designed(page)).toHaveCount(0);

  const { settings, editor } = await openDesign(page);
  // A part of its own, beside the map style's (18 Dec 2026, the user's redesign)
  await expect(settings.getByRole('region', { name: 'Map style', exact: true })).toBeHidden();
  await expect(editor.getByText('Customise the World map style. Each style keeps its own design.')).toBeVisible();
  await editor.getByLabel('Country names', { exact: true }).fill('#ffffff');
  // The first change switches the design on, on the map's own style
  await expect(designed(page)).toHaveCount(1);
  await expect(mapFrame(page)).toHaveAttribute('data-map-style', 'animated');
  await editor.getByLabel('Grid lines', { exact: true }).fill('#ffcc00');

  const colours = await openCountryColours(page, editor);
  await colours.getByRole('searchbox', { name: 'Find a country' }).fill('fran');
  await colours.getByLabel('Colour of France', { exact: true }).fill('#aa0000');
  await expect(editor.getByText('1 of')).toBeVisible();
  await expect(editor).toHaveAttribute('data-design-status', 'saved');
  await closeCountryColours(colours);
  // Saved: no spinner left by any line, and no "Saved." line on the panel (14 Dec 2026)
  await expect(editor.locator('[data-saving]')).toHaveCount(0);
  await expect(editor.locator('p:not(.sr-only)', { hasText: 'Saved.' })).toHaveCount(0);
  await closeSettings(settings);

  await expect.poll(() => fillOf(page, 'FR')).toBe('rgb(170, 0, 0)');
  await expect.poll(() => tokenOnMap(page, '--map-names')).toBe('#ffffff');
  await expect.poll(() => tokenOnMap(page, '--map-grid')).toBe('#ffcc00');
  // A coloured grid is drawn stronger
  await expect(page.locator('g.stroke-map-grid')).toHaveCSS('opacity', '0.7');
  // A region wears its country's colour (New Caledonia is France's)
  await expect.poll(() => fillOf(page, 'NC')).toBe('rgb(170, 0, 0)');

  // Kept (saved before the reload, as closing Settings sends what's waiting), and back to the
  // usual colour on request
  await expect.poll(() => savedCountry(page, 'FR')).toBe('#aa0000');
  await page.reload();
  await expect.poll(() => fillOf(page, 'FR')).toBe('rgb(170, 0, 0)');
  const again = await openDesign(page);
  const list = await openCountryColours(page, again.editor);
  await list.getByRole('button', { name: 'France: reset to the default colour' }).click();
  await expect(again.editor.getByText('The map style’s own colours')).toBeAttached();
  await closeCountryColours(list);
  await expect(again.editor.getByText('The map style’s own colours')).toBeVisible();

  // Switched off, the map is in the viewer's own style again, the design kept
  // A switch, its words beside it what's pressed (18 Dec 2026, the user's redesign)
  const shown = again.editor.getByRole('switch', { name: 'Show this map in its own design' });
  await again.editor.getByText('Show this map in its own design', { exact: true }).click();
  await expect(shown).not.toBeChecked();
  await expect(designed(page)).toHaveCount(0);
  await expect(again.editor).toHaveAttribute('data-design-status', 'saved');
  await again.editor.getByText('Show this map in its own design', { exact: true }).click();
  await expect(shown).toBeChecked();
  await expect(designed(page)).toHaveCount(1);
  await expect.poll(() => tokenOnMap(page, '--map-names')).toBe('#ffffff');
});

// "Randomise colours" (28 Dec 2026, the user's wish): the style's own colours handed round again
test('the owner randomises the country colours; countries that share a colour still do', async ({ page }) => {
  await openMap(page);
  const codes = ['FR', 'FI', 'ES', 'US', 'SO', 'MX', 'CA'];
  const fills = async () => Object.fromEntries(await Promise.all(codes.map(async (code) => [code, await placeFill(page, code)])));
  const before = await fills();
  // France and Finland share a colour, as do the US and Somalia; Spain is France's neighbour
  expect(before.FR).toBe(before.FI);
  expect(before.US).toBe(before.SO);

  const { settings, editor } = await openDesign(page);
  await editor.getByRole('button', { name: 'Randomise colours' }).click();
  // Switched on, every country coloured, and saved
  await expect(designed(page)).toHaveCount(1);
  await expect(editor.getByText(/^\d+ of \d+ coloured your way$/)).toBeVisible();
  await expect(editor).toHaveAttribute('data-design-status', 'saved');
  await expect.poll(() => savedCountry(page, 'RU')).toMatch(/^#[0-9a-f]{6}$/);

  const first = await fills();
  expect(codes.some((code) => first[code] !== before[code])).toBe(true);
  expect(first.FR).toBe(first.FI);
  expect(first.US).toBe(first.SO);
  expect(first.FR).not.toBe(first.ES);
  expect(first.MX).not.toBe(first.CA);

  // Again: another mix
  await editor.getByRole('button', { name: 'Randomise colours' }).click();
  await expect(editor).toHaveAttribute('data-design-status', 'saved');
  await expect.poll(async () => {
    const second = await fills();
    return codes.some((code) => second[code] !== first[code]);
  }).toBe(true);
  await closeSettings(settings);
});

test('a picture of the owner’s fills the sea, replaced or removed; a share link shows the design', async ({ page }) => {
  await openMap(page);
  const { settings, editor } = await openDesign(page);
  const input = editor.locator('[data-design-picture-input]');

  await input.setInputFiles(await makeJpeg(page, { name: 'beach.jpg' }));
  await expect(seaPicture(page)).toBeVisible();
  await expect(editor.getByRole('img', { name: 'The picture on this map’s sea' })).toBeVisible();
  const first = await seaPicture(page).getAttribute('src');

  // A new one replaces it
  await input.setInputFiles(await makeJpeg(page, { name: 'mountains.jpg' }));
  await expect.poll(() => seaPicture(page).getAttribute('src')).not.toBe(first);
  await editor.getByLabel('Country names', { exact: true }).fill('#ffffff');
  await expect(editor).toHaveAttribute('data-design-status', 'saved');
  await closeSettings(settings);

  // Everyone who opens the map sees it: here, through its share link
  await pressTool(page, 'Share this map');
  const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
  await dialog.getByRole('combobox', { name: 'Who can open it' }).selectOption('Anyone with the link');
  await expect(dialog.getByRole('combobox', { name: 'Who can open it' })).toHaveValue('ANYONE_WITH_LINK');
  await dialog.getByRole('button', { name: 'Close', exact: true }).click();
  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  await expect(page).toHaveURL(new RegExp(`/shared/${HOME_SHARE_CODE}$`));
  await expect(seaPicture(page)).toBeVisible();
  await expect.poll(() => tokenOnMap(page, '--map-names')).toBe('#ffffff');
  // A visitor can't change it, nor the map's style: no Custom design in their list
  const { settings: shared } = await openSettings(page);
  await expect(shared.locator('[data-settings-item="design"]')).toHaveCount(0);
  await expect(shared.locator('[data-map-design-editor]')).toHaveCount(0);
  await expect(shared.getByText('Visible to everyone you share this map with.')).toHaveCount(0);
  await closeSettings(shared);

  // Removed, the sea is the usual one again
  await goInApp(page, '/map');
  const back = await openDesign(page);
  await back.editor.getByRole('button', { name: 'Remove the picture' }).click();
  await expect(seaPicture(page)).toHaveCount(0);
  await expect(back.editor.getByText('No picture selected')).toBeVisible();
});

test('the owner’s map style is everyone’s, and the design’s colours start from it', async ({ page }) => {
  await openMap(page);
  const { settings } = await openSettings(page);
  // The radios are hidden inside picture cards: press the card's name
  const style = await chooseStyle(settings, 'Starry night');
  await expect(style.getByText('Visible to everyone you share this map with.')).toBeVisible();
  await expect(mapFrame(page)).toHaveAttribute('data-map-style', 'starry');

  // The pickers start from the starry night's own colours: every country its pale blue
  const editor = (await settingsPart(settings, 'Custom design')).locator('[data-map-design-editor]');
  await expect(editor.getByText('Customise the Starry night style. Each style keeps its own design.')).toBeVisible();
  await expect(editor.getByLabel('Country names', { exact: true })).toHaveValue('#0b2240');
  const colours = await openCountryColours(page, editor);
  await colours.getByRole('searchbox', { name: 'Find a country' }).fill('fran');
  const france = colours.getByLabel('Colour of France', { exact: true });
  await expect(france).toHaveValue('#8ec3e6');

  // Colouring a country keeps the map in its style
  await france.fill('#aa0000');
  await expect(designed(page)).toHaveCount(1);
  await expect(mapFrame(page)).toHaveAttribute('data-map-style', 'starry');
  await expect(editor).toHaveAttribute('data-design-status', 'saved');
  await expect.poll(() => fillOf(page, 'FR')).toBe('rgb(170, 0, 0)');
  await closeCountryColours(colours);
  await closeSettings(settings);

  // Everyone who opens the map sees it so: here through its share link, where a visitor's own
  // style is for their own maps
  await pressTool(page, 'Share this map');
  const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
  await dialog.getByRole('combobox', { name: 'Who can open it' }).selectOption('Anyone with the link');
  await expect(dialog.getByRole('combobox', { name: 'Who can open it' })).toHaveValue('ANYONE_WITH_LINK');
  await dialog.getByRole('button', { name: 'Close', exact: true }).click();
  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  await expect(page).toHaveURL(new RegExp(`/shared/${HOME_SHARE_CODE}$`));
  await expect(mapFrame(page)).toHaveAttribute('data-map-style', 'starry');
  await expect.poll(() => fillOf(page, 'FR')).toBe('rgb(170, 0, 0)');
  const { settings: shared } = await openSettings(page);
  const sharedStyle = await chooseStyle(shared, 'Old map');
  await expect(sharedStyle.getByRole('radio', { name: 'Old map' })).toBeChecked();
  await expect(sharedStyle.getByText('This map is shown in the style its owner chose')).toBeVisible();
  await expect(mapFrame(page)).toHaveAttribute('data-map-style', 'starry');
});

// 22 Nov 2026 (the user's report): colours chosen on Black and white turned grey, so seemed to
// do nothing, and showed on the World map instead. Each style keeps its own design now, and
// Black and white shows the colours chosen for it.
test('each map style keeps its own design, and Black and white shows its colours', async ({ page }) => {
  await openMap(page);
  const { settings } = await openSettings(page);
  await chooseStyle(settings, 'Black and white');
  await expect(mapFrame(page)).toHaveAttribute('data-map-style', 'mono');
  // The section is Black and white's own (a new one for each style)
  const design = await settingsPart(settings, 'Custom design');
  const editor = design.locator('[data-map-design-editor]');
  await expect(editor.getByText('Customise the Black and white style. Each style keeps its own design.')).toBeVisible();

  await editor.getByLabel('Country names', { exact: true }).fill('#e92525');
  await editor.getByLabel('Grid lines', { exact: true }).fill('#2563eb');
  await expect(editor).toHaveAttribute('data-design-status', 'saved');
  await expect.poll(() => tokenOnMap(page, '--map-names')).toBe('#e92525');
  // Shown in colour: the map's drawing takes no greyscale filter (only what's around it, and
  // the pictures in it)
  for (const box of [mapFrame(page), page.locator('[data-mono-map]'), page.locator('#main-content'), page.locator('#main-content svg').first()]) {
    await expect(box).toHaveCSS('filter', 'none');
  }
  // The toolbar, beside the map, is still greyed
  const toolbarFilter = () =>
    page.getByRole('navigation', { name: 'Map tools' }).evaluate((el) => {
      let box = el;
      while (box.parentElement && !box.parentElement.hasAttribute('data-mono-map')) box = box.parentElement;
      return getComputedStyle(box).filter;
    });
  await expect.poll(toolbarFilter).toBe('grayscale(1)');

  // The World map keeps its own (none here): the usual colours, on the map and in the pickers
  await chooseStyle(settings, 'World map');
  await expect(mapFrame(page)).toHaveAttribute('data-map-style', 'animated');
  await expect(designed(page)).toHaveCount(0);
  await settingsPart(settings, 'Custom design');
  await expect(editor.getByText('Customise the World map style. Each style keeps its own design.')).toBeVisible();
  await expect(editor.getByLabel('Country names', { exact: true })).toHaveValue('#000000');

  // Back on Black and white, its colours are there, and stay after a reload
  await chooseStyle(settings, 'Black and white');
  await expect.poll(() => tokenOnMap(page, '--map-names')).toBe('#e92525');
  await settingsPart(settings, 'Custom design');
  await expect(editor.getByLabel('Grid lines', { exact: true })).toHaveValue('#2563eb');
  await closeSettings(settings);
  await page.reload();
  await expect(mapFrame(page)).toHaveAttribute('data-map-style', 'mono');
  await expect.poll(() => tokenOnMap(page, '--map-grid')).toBe('#2563eb');
});

// 23 Nov 2026 (the user's wish): the country under the pointer takes a colour of the design's own
test('the design sets the colour a country turns under the pointer', async ({ page }) => {
  await openMap(page);
  const { settings, editor } = await openDesign(page);
  const hover = editor.getByLabel('Country highlight when hovered', { exact: true });
  // It starts from the style's own highlight, the World map's bright green
  await expect(hover).toHaveValue('#66ff66');
  await hover.fill('#ff00aa');
  await expect(editor).toHaveAttribute('data-design-status', 'saved');
  await expect.poll(() => tokenOnMap(page, '--map-hover')).toBe('#ff00aa');
  await closeSettings(settings);

  // Australia under the pointer wears it: the middle of its mainland, its largest shape (the
  // whole shape's middle is at sea, as it takes in far islands)
  const australia = page.locator('[data-map-design] svg g[data-code="AU"]').first();
  const shapes = australia.locator('path');
  const sizes = await shapes.evaluateAll((paths) => paths.map((path) => path.getBBox().width * path.getBBox().height));
  await shapes.nth(sizes.indexOf(Math.max(...sizes))).hover();
  await expect.poll(() => australia.evaluate((el) => getComputedStyle(el).fill)).toBe('rgb(255, 0, 170)');

  // Kept after a reload, and back to the usual green on request
  await page.reload();
  await expect.poll(() => tokenOnMap(page, '--map-hover')).toBe('#ff00aa');
  const again = await openDesign(page);
  await again.editor.getByRole('button', { name: 'Country highlight when hovered: reset to the default colour' }).click();
  await expect(again.editor).toHaveAttribute('data-design-status', 'saved');
  await expect(again.editor.getByLabel('Country highlight when hovered', { exact: true })).toHaveValue('#66ff66');
});

// 25 Nov 2026 (the user's wish: "all the countries I have visited or lived in turn the colour I
// selected"): the places been to filled with one colour, over a colour of their own; the badges,
// the hover colour and the outlines as they were
test('the owner shows the places been to in one colour, over their own, in every style, everyone seeing it', async ({ page }) => {
  await openMap(page);
  const { settings, editor } = await openDesign(page);
  // Portugal (been to) and Germany (not yet) red by hand
  const colours = await openCountryColours(page, editor);
  const find = colours.getByRole('searchbox', { name: 'Find a country' });
  await find.fill('portugal');
  await colours.getByLabel('Colour of Portugal', { exact: true }).fill('#ff0000');
  await find.fill('germany');
  await colours.getByLabel('Colour of Germany', { exact: true }).fill('#ff0000');
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgb(255, 0, 0)');
  await closeCountryColours(colours);
  // The style's design says nothing of the places been to: the map's own part, Visited places
  await expect(editor.locator('[data-visited-look]')).toHaveCount(0);
  const look = (await settingsPart(settings, 'Visited places')).locator('[data-visited-look-editor]');

  // Badges to start with; then a colour, the map style's own purple until one is chosen
  const looks = look.getByRole('group', { name: 'Places you’ve been show as' });
  await expect(looks.getByLabel('A badge', { exact: true })).toBeChecked();
  await expect(look.getByLabel('Visited country colour', { exact: true })).toHaveCount(0);
  await chooseLook(look, 'COLOUR');
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgb(124, 58, 237)');
  await expect.poll(() => placeFill(page, 'DE')).toBe('rgb(255, 0, 0)');
  // The badges of the places it fills go
  await expect(page.locator('[data-visit-badge="fill"]').first()).toBeHidden();
  await look.getByLabel('Visited country colour', { exact: true }).fill('#aa00aa');
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgb(170, 0, 170)');
  await expect.poll(() => placeFill(page, 'NZ')).toBe('rgb(170, 0, 170)');
  // No "Saved.": only a failure is said
  await expect(look.getByText('Saved.')).toHaveCount(0);
  await closeSettings(settings);
  // The map key says so
  await expect(page.getByRole('list', { name: 'Map key' }).getByText('Visited or lived there')).toBeVisible();

  // The hover colour as it was, on a place been to too: the middle of India's mainland (clear of
  // the tags at the top left)
  const india = page.locator('[data-map-page] svg g[data-code="IN"]').first();
  const shapes = india.locator('path');
  const sizes = await shapes.evaluateAll((paths) => paths.map((path) => path.getBBox().width * path.getBBox().height));
  await shapes.nth(sizes.indexOf(Math.max(...sizes))).hover();
  await expect.poll(() => india.evaluate((el) => getComputedStyle(el).fill)).toBe('rgb(102, 255, 102)');
  await page.mouse.move(5, 5);
  await expect.poll(() => india.evaluate((el) => getComputedStyle(el).fill)).toBe('rgb(170, 0, 170)');

  // In every style (25 Nov 2026, the user's wish): the starry night, with no design of its own
  const again = await openVisitedLook(page);
  await chooseStyle(again.settings, 'Starry night');
  await expect(mapFrame(page)).toHaveAttribute('data-map-style', 'starry');
  await expect(designed(page)).toHaveCount(0);
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgb(170, 0, 170)');
  // A colour and a badge: the badges back, the colour kept
  await settingsPart(again.settings, 'Visited places');
  await chooseLook(again.look, 'BOTH');
  await expect(page.locator('[data-visit-badge="fill"]').first()).toBeVisible();
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgb(170, 0, 170)');
  await closeSettings(again.settings);

  // Kept, and the same through a share link
  await page.reload();
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgb(170, 0, 170)');
  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgb(170, 0, 170)');
  await expect.poll(() => placeFill(page, 'NZ')).toBe('rgb(170, 0, 170)');
});

// 14 Dec 2026, the user's report: "Colours of map dont change when visited country region": on a
// country's own map the states visited kept their pastel, and with the colour alone lost their
// star too. The seeded map has New York, Massachusetts and California visited
test('a country’s own map shows its states visited in the visited colour too', async ({ page }) => {
  await openMap(page);
  const { settings, look } = await openVisitedLook(page);
  await chooseLook(look, 'COLOUR');
  await look.getByLabel('Visited country colour', { exact: true }).fill('#aa00aa');
  await expect.poll(() => placeFill(page, 'US')).toBe('rgb(170, 0, 170)');
  await closeSettings(settings);

  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'United States', exact: true }).click();
  await page.getByRole('dialog', { name: 'United States' }).getByRole('button', { name: 'Open United States on its own map' }).click();
  const map = page.locator('[data-country-map]');
  await expect(map.locator('[data-state]').first()).toBeVisible({ timeout: 15000 });
  const stateFill = (code) => map.locator(`[data-state="${code}"]`).evaluate((el) => getComputedStyle(el).fill);
  await expect.poll(() => stateFill('US-NY')).toBe('rgb(170, 0, 170)');
  await expect.poll(() => stateFill('US-CA')).toBe('rgb(170, 0, 170)');
  expect(await stateFill('US-TX')).not.toBe('rgb(170, 0, 170)');
  // The colour alone: the visited states' stars hidden, as the world map's
  const stars = map.locator('[data-visit-badge="fill"]');
  await expect(stars).toHaveCount(3);
  await expect(stars.first()).toBeHidden();
});

// A metallic finish (25 Nov 2026, the user's wish: "shiny colours like gold and silver", "a few
// options next to the colour selector for visited country, like gold silver bronze")
test('the places been to can wear gold, silver or bronze foil, in every style, kept, and a colour again', async ({ page }) => {
  await openMap(page);
  const { settings, look } = await openVisitedLook(page);
  await chooseLook(look, 'COLOUR');
  const finishes = look.getByRole('group', { name: 'Metallic finish' });
  // Each named as shown (a hidden bold copy under each name keeps its room: 19 Dec 2026)
  await expect(finishes.locator('[data-finish-name] > span:not([aria-hidden])')).toHaveText(['Gold', 'Silver', 'Bronze']);
  for (const name of ['Gold', 'Silver', 'Bronze']) await expect(finishes.getByRole('button', { name, exact: true })).toHaveCount(1);

  // Gold: a sheet of polished gold under the map, showing through the places been to (their own
  // fill see-through), its edges lit while the map is still
  const foil = page.locator('[data-map-page] svg [data-visited-foil]');
  await finishes.getByRole('button', { name: 'Gold' }).click();
  await expect(finishes.getByRole('button', { name: 'Gold' })).toHaveAttribute('aria-pressed', 'true');
  await expect(foil).toHaveAttribute('data-visited-foil', 'GOLD');
  await expect(foil.locator('image')).toHaveAttribute('href', /foil-gold/);
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgba(0, 0, 0, 0)');
  await expect.poll(() => foil.evaluate((el) => getComputedStyle(el).filter)).toContain('mpv-foil-edge');
  // Silver in its place
  await finishes.getByRole('button', { name: 'Silver' }).click();
  await expect(foil).toHaveAttribute('data-visited-foil', 'SILVER');
  await expect(foil.locator('image')).toHaveAttribute('href', /foil-silver/);
  await expect(finishes.getByRole('button', { name: 'Gold' })).toHaveAttribute('aria-pressed', 'false');
  // In another style too: the old map
  await chooseStyle(settings, 'Old map');
  await expect(mapFrame(page)).toHaveAttribute('data-map-style', 'old-map');
  await expect(foil).toHaveAttribute('data-visited-foil', 'SILVER');
  await closeSettings(settings);
  // The map key's swatch is the metal too
  await expect
    .poll(() => page.locator('[data-key-visited-colour] [aria-hidden]').evaluate((el) => getComputedStyle(el).backgroundImage))
    .toContain('foil-silver');

  // While the map is dragged, the lit edge waits for it to be still (it doubled each frame's
  // cost), and so does the sheet of metal: the places wear the metal's flat colour meanwhile (27
  // Nov 2026, the user's report: on a phone the foil vanished while the map moved)
  const map = page.getByRole('application', { name: /: world map$/ });
  const box = await map.boundingBox();
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width / 2 - 60, box.y + box.height / 2, { steps: 4 });
  await expect(map).toHaveAttribute('data-moving', '');
  const silver = await page.evaluate(() => {
    const probe = document.createElement('span');
    probe.style.color = 'var(--medal-silver)';
    document.body.append(probe);
    const colour = getComputedStyle(probe).color;
    probe.remove();
    return colour;
  });
  // Read while it still moves: each read nudges the map a pixel first
  let nudge = 0;
  const whileMoving = async (read) => {
    nudge += 1;
    await page.mouse.move(box.x + box.width / 2 - 60 - nudge, box.y + box.height / 2);
    return read();
  };
  await expect.poll(() => whileMoving(() => foil.evaluate((el) => getComputedStyle(el).filter))).toBe('none');
  await expect.poll(() => whileMoving(() => foil.evaluate((el) => getComputedStyle(el).visibility))).toBe('hidden');
  await expect.poll(() => whileMoving(() => placeFill(page, 'PT'))).toBe(silver);
  await page.mouse.up();
  await expect(map).not.toHaveAttribute('data-moving');
  await expect.poll(() => foil.evaluate((el) => getComputedStyle(el).filter)).toContain('mpv-foil-edge');
  await expect.poll(() => foil.evaluate((el) => getComputedStyle(el).visibility)).toBe('visible');
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgba(0, 0, 0, 0)');

  // Kept after a reload, and for anyone with the link
  await page.reload();
  await expect(foil).toHaveAttribute('data-visited-foil', 'SILVER');
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgba(0, 0, 0, 0)');
  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  await expect(foil).toHaveAttribute('data-visited-foil', 'SILVER');

  // Back on the map, a colour chosen leaves the metal
  await openMap(page);
  const again = await openVisitedLook(page);
  await again.look.getByLabel('Visited country colour', { exact: true }).fill('#aa00aa');
  await expect.poll(() => placeFill(page, 'PT')).toBe('rgb(170, 0, 170)');
  await expect(again.look.getByRole('group', { name: 'Metallic finish' }).getByRole('button', { name: 'Silver' })).toHaveAttribute('aria-pressed', 'false');
  await expect(foil).toHaveCount(0);
});
