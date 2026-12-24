import { createRequire } from 'node:module';
import { test, expect, openMap, openTool, openTrips, watchForWords } from './fixtures.js';

// The flight log (23 Nov 2026, the user's wish: scan a boarding pass and the trip and its countries
// fill in; flights, airports and distance flown to collect, like the passport's stamps). The seed
// logs every demo trip's flights (data/demoTravels.js): 26, from 26 airports, the Italian summer's
// two among them (LHR to Rome, Pisa to Gatwick).

const require = createRequire(import.meta.url);
const { BarcodeFormat, QRCodeWriter } = require('@zxing/library');

// A boarding pass's barcode text (IATA's format): London Heathrow to New York, BA 117, on day 152
// (1 June); and Gatwick to Reykjavik on day 200 (19 July), for the picture
const PASS_TO_NEW_YORK = 'M1DOE/JANE MRS        EABC123 LHRJFKBA 0117 152Y012A0001 100';
const PASS_TO_ICELAND = 'M1DOE/JANE MRS        EXYZ789 LGWKEFU2 8073 200Y014C0002 100';

// "Add flights": the round plus on its heading, then one of its three cards
async function openAdding(dialog, card = null) {
  await dialog.getByRole('button', { name: 'Add flights' }).click();
  if (card) await dialog.getByRole('button', { name: card }).click();
}

async function openFlightLog(page) {
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Flight log' }).click();
  const dialog = page.getByRole('dialog', { name: 'Flight log' });
  await expect(dialog.locator('[data-flight-totals]')).toBeVisible();
  return dialog;
}

// The pass's text as a QR code picture (phone wallets' passes are Aztec or QR codes), drawn by the
// browser from ZXing's matrix
async function qrPicture(page, text) {
  const matrix = new QRCodeWriter().encode(text, BarcodeFormat.QR_CODE, 360, 360, new Map());
  const rows = Array.from({ length: matrix.getHeight() }, (_, y) => Array.from({ length: matrix.getWidth() }, (_, x) => (matrix.get(x, y) ? '1' : '0')).join(''));
  const dataUrl = await page.evaluate((lines) => {
    const canvas = document.createElement('canvas');
    canvas.width = lines[0].length + 40;
    canvas.height = lines.length + 40;
    const context = canvas.getContext('2d');
    context.fillStyle = 'white';
    context.fillRect(0, 0, canvas.width, canvas.height);
    context.fillStyle = 'black';
    lines.forEach((line, y) => [...line].forEach((bit, x) => bit === '1' && context.fillRect(x + 20, y + 20, 1, 1)));
    return canvas.toDataURL('image/png');
  }, rows);
  return { name: 'boarding-pass.png', mimeType: 'image/png', buffer: Buffer.from(dataUrl.split(',')[1], 'base64') };
}

test('the flight log shows the flights, the distance and the airports collected', async ({ page }) => {
  await openMap(page);
  // The log and the airports came with the map, behind its loading screen, so it never says it's
  // loading (8 Dec 2026, the user's choice)
  const logLoading = await watchForWords(page, 'Loading your flights…');
  const dialog = await openFlightLog(page);
  expect(await logLoading()).toBe(false);
  // In the map's unit alone, the demo map's miles (15 Dec 2026, the user's wish: never both)
  await expect(dialog.locator('[data-flight-totals]')).toContainText('56,654 miles');
  await expect(dialog.locator('[data-flight-totals]')).not.toContainText('km');
  // What that's like (24 Nov 2026)
  await expect(dialog.locator('[data-flight-totals]')).toContainText('About two and a half times round the world');
  await expect(dialog.locator('[data-airport-stamps] li')).toHaveCount(26);
  await expect(dialog.locator('[data-flight="LHR-FCO"]')).toContainText('LHR → FCO · BA 548');
  await expect(dialog.locator('[data-flight="PSA-LGW"]')).toContainText('Pisa (PI) to London');
});

// 22 Dec 2026, the user's wish: the country list has its own button for the log, which opens over
// the list and closes back to it
test('the country list opens the flight log, and closing it comes back to the list', async ({ page }) => {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'Flight log', exact: true }).click();
  const dialog = page.getByRole('dialog', { name: 'Flight log' });
  await expect(dialog.locator('[data-flight-totals]')).toBeVisible();
  await dialog.getByRole('button', { name: /^Close/ }).first().click();
  await expect(dialog).toHaveCount(0);
  await expect(list).toBeVisible();
});

// 22 Dec 2026, the user's pick from the design lab: the numbers as ticket stubs, then each flight a
// boarding pass under "Flights taken" (two to a row on a wide screen), then the airports' stamps
test('the flight log draws each flight as a boarding pass, two to a row, above the airports', async ({ page }) => {
  await openMap(page);
  const dialog = await openFlightLog(page);
  const rome = dialog.locator('[data-flight="LHR-FCO"]');
  await expect(rome.locator('[data-flight-stub]')).toContainText('BA 548');
  await expect(rome.locator('[data-flight-route]')).toContainText('LHR');
  await expect(rome.locator('[data-flight-route]')).toContainText('Rome');
  await expect(rome.locator('.stub-ticket-notch')).toHaveCount(2);
  const passes = dialog.locator('[data-flight-passes] > li');
  const [first, second] = await Promise.all([passes.nth(0).boundingBox(), passes.nth(1).boundingBox()]);
  expect(Math.abs(first.y - second.y)).toBeLessThan(1);
  expect(second.x).toBeGreaterThan(first.x + first.width - 1);
  // The flights above the airports
  const stamps = await dialog.locator('[data-airport-stamps]').boundingBox();
  const lastPass = await passes.last().boundingBox();
  expect(stamps.y).toBeGreaterThan(lastPass.y + lastPass.height);
  // The plus just after "Flights taken" on the left, the fold's arrow at the far right (the same
  // day, the user's wish: "put the add button next to the text on the left")
  const fold = dialog.getByRole('button', { name: 'Flights taken' });
  const [title, plus, arrow] = await Promise.all([
    fold.locator('span').first().boundingBox(),
    dialog.getByRole('button', { name: 'Add flights' }).boundingBox(),
    fold.locator('svg').boundingBox(),
  ]);
  expect(plus.x).toBeGreaterThan(title.x + title.width);
  expect(plus.x - (title.x + title.width)).toBeLessThan(24);
  expect(arrow.x).toBeGreaterThan(plus.x + plus.width + 100);
  expect(Math.abs(plus.y + plus.height / 2 - (title.y + title.height / 2))).toBeLessThan(4);
  // Pressing it opens the ways in; the flights stay open
  await dialog.getByRole('button', { name: 'Add flights' }).click();
  await expect(dialog.locator('[data-flight-sources]')).toBeVisible();
  await expect(fold).toHaveAttribute('aria-expanded', 'true');
});

// 25 Nov 2026, the user's wishes: the airports and the flights taken each fold under an arrow on
// the far right, kept for the visit; and the stamps have more style (AirportStamp). The flights
// still fold as boarding passes (22 Dec 2026, the user's wish: "collapsable like the travel stamps")
test('the airports and the flights taken fold away, and the stamps name the city and the first day flown', async ({ page }) => {
  await openMap(page);
  let dialog = await openFlightLog(page);
  const airports = dialog.getByRole('button', { name: 'Airports collected' });
  const flights = dialog.getByRole('button', { name: 'Flights taken' });
  await expect(airports).toHaveAttribute('aria-expanded', 'true');
  await expect(flights).toHaveAttribute('aria-expanded', 'true');

  // Each stamp: the city on a curve, the code, the day first flown there; Venice loses its "(VE)"
  const venice = dialog.locator('[data-airport-stamps] li', { hasText: '(VCE)' });
  await expect(venice.locator('svg[data-airport-stamp] text').first()).toHaveText('VCE');
  // …and after the day, the country's own name (16 Dec 2026), in its language for the device's type
  await expect(venice.locator('textPath')).toHaveText(['VENEZIA', '13 FEB 2026 • ITALIA']);
  await expect(venice.locator('[data-own-name]')).toHaveAttribute('lang', 'it');
  const amman = dialog.locator('[data-airport-stamps] li', { hasText: '(AMM)' });
  await expect(amman.locator('[data-own-name]')).toHaveText('الأردن');
  // The arrow sits at the far right of its heading, past the stamps' right edge
  const arrow = await airports.locator('svg').boundingBox();
  const list = await dialog.locator('[data-airport-stamps]').boundingBox();
  expect(arrow.x + arrow.width).toBeGreaterThan(list.x + list.width - 24);

  await airports.click();
  await expect(airports).toHaveAttribute('aria-expanded', 'false');
  await expect(dialog.locator('[data-airport-stamps]')).toBeHidden();
  await expect(dialog.locator('[data-flight="LHR-FCO"]')).toBeVisible();
  await flights.click();
  await expect(dialog.locator('[data-flight="LHR-FCO"]')).toBeHidden();

  // Closed and opened again (from the statistics, still open under it), it's as it was left
  await dialog.getByRole('button', { name: /^Close/ }).first().click();
  await expect(dialog).toHaveCount(0);
  await page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('button', { name: 'Flight log' }).click();
  dialog = page.getByRole('dialog', { name: 'Flight log' });
  await expect(dialog.getByRole('button', { name: 'Airports collected' })).toHaveAttribute('aria-expanded', 'false');
  await expect(dialog.getByRole('button', { name: 'Flights taken' })).toHaveAttribute('aria-expanded', 'false');
  await dialog.getByRole('button', { name: 'Flights taken' }).click();
  await expect(dialog.locator('[data-flight="LHR-FCO"]')).toBeVisible();
  await dialog.getByRole('button', { name: 'Airports collected' }).click();
  await expect(dialog.locator('[data-airport-stamps] li')).toHaveCount(26);
});

test('a pasted boarding pass makes the trip, logs the flight and marks the country', async ({ page }) => {
  await openMap(page);
  const dialog = await openFlightLog(page);
  await openAdding(dialog, 'Paste its text');
  await dialog.getByRole('textbox', { name: /The barcode’s text/ }).fill(PASS_TO_NEW_YORK);
  await dialog.getByRole('button', { name: 'Read it' }).click();

  const confirm = dialog.locator('[data-flight-confirm]');
  // The plane arrow between the airports, "to" in words (24 Dec 2026, the user's wish)
  await expect(confirm.locator('[data-flight-leg]')).toContainText('London (LHR) to New York (JFK) · BA 117');
  await expect(confirm.locator('[data-flight-leg] svg[data-plane-arrow="right"]')).toBeVisible();
  await expect(confirm.getByRole('checkbox', { name: /United States/ })).toBeChecked();
  await expect(confirm.getByRole('combobox', { name: 'The trip it was part of' })).toHaveValue('new');
  await expect(confirm.getByRole('textbox', { name: 'Its title' })).toHaveValue('Trip to New York');
  await confirm.getByRole('button', { name: 'Save to my flight log' }).click();

  await expect(dialog.getByRole('status').filter({ hasText: '1 flight added' })).toBeVisible();
  await expect(dialog.locator('[data-flight="LHR-JFK"]')).toBeVisible();
  // Heathrow and JFK were collected already (Rome in 2025, New York in 2014)
  await expect(dialog.locator('[data-airport-stamps] li')).toHaveCount(26);
  await page.keyboard.press('Escape');

  // The trip is there, done, with New York as its stop; the US is on the map
  const trips = await openTrips(page);
  await expect(trips.getByRole('link', { name: /Trip to New York/ })).toBeVisible();
  await trips.getByRole('button', { name: /^Close/ }).first().click();
  const list = await openTool(page, 'Country list', 'Countries');
  await expect(list.getByRole('button', { name: 'Status for United States: Visited' })).toBeVisible();

  // The same pass again adds nothing
  const again = await openFlightLog(page);
  await openAdding(again, 'Paste its text');
  await again.getByRole('textbox', { name: /The barcode’s text/ }).fill(PASS_TO_NEW_YORK);
  await again.getByRole('button', { name: 'Read it' }).click();
  await again.getByRole('combobox', { name: 'The trip it was part of' }).selectOption({ label: 'Not part of a trip' });
  await again.getByRole('button', { name: 'Save to my flight log' }).click();
  await expect(again.getByRole('status').filter({ hasText: 'Those flights were already in your log' })).toBeVisible();
});

test('a picture of a boarding pass’s barcode is read in the browser', async ({ page }) => {
  await openMap(page);
  const dialog = await openFlightLog(page);
  // The scan card is the file picker itself
  await openAdding(dialog);
  await dialog.locator('[data-boarding-pass-file]').setInputFiles(await qrPicture(page, PASS_TO_ICELAND));
  const confirm = dialog.locator('[data-flight-confirm]');
  await expect(confirm.locator('[data-flight-leg]')).toContainText('London (LGW) to Reykjavík (KEF) · U2 8073', { timeout: 20_000 });
  await expect(confirm.getByRole('checkbox', { name: /Iceland/ })).toBeChecked();
});

test('a typed flight needs real airports and a day', async ({ page }) => {
  await openMap(page);
  const dialog = await openFlightLog(page);
  await openAdding(dialog, 'Type a flight in');
  await dialog.getByRole('textbox', { name: 'From (airport code)' }).fill('LHR');
  await dialog.getByRole('textbox', { name: 'To (airport code)' }).fill('ZZZ');
  await dialog.getByRole('button', { name: 'Add this flight' }).click();
  await expect(dialog.getByText('Give two different airports by their three-letter codes, such as LHR and JFK.')).toBeVisible();
  await dialog.getByRole('textbox', { name: 'To (airport code)' }).fill('CDG');
  await dialog.getByLabel('Day', { exact: true }).fill('2024-05-04');
  await dialog.getByRole('button', { name: 'Add this flight' }).click();
  await expect(dialog.locator('[data-flight-leg]')).toContainText('London (LHR) to Paris');
});

// 24 Nov 2026, the user's wish: the trips panel's buttons half the panel's gap apart; since
// 21 Dec 2026 "See the trips page" is the last of them
test('the trips panel keeps its buttons close together', async ({ page }) => {
  await openMap(page);
  const trips = await openTrips(page);
  const plan = await trips.getByRole('button', { name: 'Plan a new trip' }).boundingBox();
  // Named for where it goes (15 Dec 2026, the user's wish)
  const scan = await trips.getByRole('button', { name: 'Flight log' }).boundingBox();
  const tripsPage = await trips.getByRole('link', { name: 'See the trips page' }).boundingBox();
  const firstTrip = await trips.getByRole('listitem').first().boundingBox();
  expect(scan.y - (plan.y + plan.height)).toBeCloseTo(8, 0);
  expect(tripsPage.y - (scan.y + scan.height)).toBeCloseTo(8, 0);
  expect(firstTrip.y - (tripsPage.y + tripsPage.height)).toBeCloseTo(16, 0);
});

// 15 Dec 2026, the user's wishes: each flight's delete a red bin, and adding flights three matching
// cards side by side, opened from a plus on its heading ("Flights taken"'s since 22 Dec 2026). The
// numbers are ticket stubs since then (the user's pick from the design lab): a dashed line inside a
// fine gold edge. The passes fit the dialog, one to a row on a phone
test('the flight log’s numbers are ticket stubs, its deletes red bins, and adding is three cards', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const dialog = await openFlightLog(page);
  const tiles = dialog.locator('[data-flight-totals] > div');
  await expect(tiles).toHaveCount(4);
  const edge = await tiles.first().evaluate((el) => ({ border: getComputedStyle(el).borderTopStyle, outline: getComputedStyle(el).outlineStyle }));
  expect(edge).toEqual({ border: 'solid', outline: 'dashed' });

  const passes = dialog.locator('[data-flight-passes] > li');
  const body = await dialog.locator('[data-flight-passes]').boundingBox();
  const pass = await passes.first().boundingBox();
  expect(pass.x + pass.width).toBeLessThanOrEqual(body.x + body.width + 1);
  if (page.viewportSize().width < 1024) {
    const next = await passes.nth(1).boundingBox();
    expect(next.y).toBeGreaterThan(pass.y);
  }

  const bin = dialog.getByRole('button', { name: /^Delete the flight LHR to FCO/ });
  await expect(bin).toHaveText('');
  const binBox = await bin.boundingBox();
  expect(Math.abs(binBox.width - binBox.height)).toBeLessThan(1);
  expect(binBox.height).toBeLessThan(36);

  await openAdding(dialog);
  const cards = dialog.locator('[data-flight-sources] > *');
  await expect(cards).toHaveCount(3);
  const boxes = await Promise.all([0, 1, 2].map((i) => cards.nth(i).boundingBox()));
  if (page.viewportSize().width >= 640) {
    // Side by side, one height
    expect(Math.abs(boxes[1].y - boxes[0].y)).toBeLessThan(1);
    expect(Math.abs(boxes[2].y - boxes[0].y)).toBeLessThan(1);
  } else {
    expect(boxes[1].y).toBeGreaterThan(boxes[0].y);
  }
  // One part open at a time; the red cross closes them all
  await dialog.getByRole('button', { name: 'Paste its text' }).click();
  await expect(dialog.locator('[data-flight-source-part]')).toHaveAttribute('data-flight-source-part', 'paste');
  await dialog.getByRole('button', { name: 'Type a flight in' }).click();
  await expect(dialog.locator('[data-flight-source-part]')).toHaveAttribute('data-flight-source-part', 'type');
  await dialog.getByRole('button', { name: 'Stop adding flights' }).click();
  await expect(dialog.locator('[data-flight-sources]')).toHaveCount(0);
});
