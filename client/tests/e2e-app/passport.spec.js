import { test, expect, HOME_MAP, HOME_SHARE_CODE, MOCK_STORE_KEY, SAM_MAP, SAM_SHARE_CODE, goInApp, makeJpeg, openMap, openSettings, openStats, openTool, signOut } from './fixtures.js';
import { COUNTRIES } from '../../src/utils/map/countries.js';
import { LOCAL_NAMES } from '../../src/utils/map/countryLocalNames.js';

// The passport (docs/API.md "Passport"). The seeded stamps (src/dev/mock/seed.js), on the
// test user's map: the Eiffel Tower, Paris's banks of the Seine (two photos: the Eiffel
// Tower's and the Louvre's) and Mont-Saint-Michel; the Colosseum, Florence, Cinque Terre
// and Venice; Gaudí's works; Amsterdam's canals; the Tower of London and Edinburgh; the
// Cliffs of Moher; and Belém, on a hidden photo only. The Alhambra is still a suggestion.
// Pages, in the order visited (24 Nov 2026, the user's wish: each page dated by the earlier of
// its first visit and its first photo): 1 cover, 2 travellers (Charlie and Alex, a page each: one
// spread on a wide screen, two pages on a phone; 29 Nov 2026), 3 United Kingdom (lived in since
// 1990), 4 Ireland, 5 United States, 6 Netherlands, 7 Spain, 8 France, 9 Portugal, 10 Italy,
// 11 totals.

const book = (page) => page.getByRole('region', { name: 'Passport book' });

// The page a traveller is on (29 Nov 2026: a page each, two a spread on a wide screen, one a page
// on a phone), from the page list. -> their part of the page
async function turnToTraveller(page, name, id) {
  const list = page.getByRole('combobox', { name: 'Go to a page' });
  const labels = await list.locator('option').allTextContents();
  const index = labels.findIndex((label) => label.replace(/^\d+\.\s*/, '').split(' and ').includes(name));
  await list.selectOption(String(index));
  return book(page).locator(`[data-passport-traveller="${id}"]`);
}
const pageStatus = (page) => page.getByRole('status').filter({ hasText: /^Page \d+ of \d+/ });
const pageList = (page) => page.getByRole('combobox', { name: 'Go to a page' });
const stampButton = (page, name) => page.getByRole('button', { name: `Open the photo of ${name}`, exact: true });

async function openPassport(page, path = '/maps/map-home/passport') {
  await page.goto(path);
  // A page load: the map's 20 s (fixtures.js MAP_READY_MS), as a busy machine still showed
  // "Opening the passport…" after the suite's 10
  await expect(pageStatus(page)).toHaveText(/^Page 1 of \d+: Cover$/, { timeout: 20_000 });
}

test.describe('The passport', () => {
  // 19 Dec 2026, the user's wish: "a hero like the bucket list page but with the drop down menu in the hero"
  test('opens with the bucket list’s top: the map’s name, “Switch passport” and the links in it, three prints beside them', { tag: '@phone' }, async ({ page }) => {
    await openPassport(page, '/passport');
    const hero = page.locator('[data-passport-hero]');
    const title = hero.getByRole('heading', { level: 1, name: HOME_MAP });
    await expect(title).toBeVisible();
    await expect(hero).toContainText('A page for every country, in the order it was first visited, with a stamp for every landmark in the photos.');
    const picker = hero.getByRole('combobox', { name: 'Switch passport' });
    await expect(picker).toBeVisible();
    await expect(hero.getByRole('link', { name: 'Back to the map' })).toBeVisible();
    await expect(hero.getByRole('link', { name: 'Scrapbook: every landmark seen' })).toBeVisible();
    const prints = hero.locator('[data-passport-print]');
    await expect(prints).toHaveCount(3);
    // Four of the map's loading screen's country stamps (19 Dec 2026, the user's wishes: "add more
    // stamps", "country stamps from the loading map page", then "some more at the top") and three
    // postmarks (22 Dec 2026, the user's wish: "a combination of these country stamps and the
    // little stamps"), every one inside the top
    await expect(hero.locator('[data-passport-stamp]')).toHaveCount(4);
    // Paris an oval, beside Seville's hexagon (23 Dec 2026)
    await expect(hero.locator('[data-passport-stamp="FR"] ellipse').first()).toBeVisible();
    await expect(hero.locator('[data-passport-postmark]')).toHaveCount(3);
    const stamps = hero.locator('[data-passport-stamp], [data-passport-postmark]');
    const heroBox = await hero.boundingBox();
    for (const stamp of await stamps.all()) {
      await expect(stamp).toBeVisible();
      const markBox = await stamp.boundingBox();
      expect(markBox.y).toBeGreaterThanOrEqual(heroBox.y);
      expect(markBox.x + markBox.width).toBeLessThanOrEqual(heroBox.x + heroBox.width + 1);
      expect(markBox.y + markBox.height).toBeLessThanOrEqual(heroBox.y + heroBox.height + 1);
    }
    // The prints beside the words on a wide screen, under them on a phone; the book under the top
    const [titleBox, pickerBox, printBox, bookBox] = await Promise.all([title.boundingBox(), picker.boundingBox(), prints.first().boundingBox(), book(page).boundingBox()]);
    if (test.info().project.name === 'phone') expect(printBox.y).toBeGreaterThan(pickerBox.y + pickerBox.height);
    // (a pixel's room: the print is tilted, and CI's fonts left it 0.25 px into the title's box)
    else expect(printBox.x).toBeGreaterThan(titleBox.x + titleBox.width - 1);
    expect(bookBox.y).toBeGreaterThan(pickerBox.y + pickerBox.height);
    // The two links one over the other from lg, where the words' column is narrower than the pair
    // (25 Dec 2026: side by side, "Scrapbook: every landmark seen" pushed the title's box over the
    // prints), side by side again from 2xl
    if (test.info().project.name !== 'phone') {
      const links = hero.locator('[data-passport-links] a');
      for (const width of [1024, 1536]) {
        await page.setViewportSize({ width, height: 900 });
        const [titleAt, printAt, first, second] = await Promise.all([title.boundingBox(), prints.first().boundingBox(), links.first().boundingBox(), links.nth(1).boundingBox()]);
        expect(printAt.x, `${width}px`).toBeGreaterThan(titleAt.x + titleAt.width - 1);
        expect(second.y > first.y + first.height / 2, `${width}px`).toBe(width < 1536);
      }
    }
    // Switching from the top: the h1 follows
    await picker.selectOption('map-sam');
    await expect(hero.getByRole('heading', { level: 1, name: SAM_MAP })).toBeVisible();
  });

  // 14 Dec 2026, the user's wish: "i have a solo account and a couples account and need to be
  // able to switch between them. also if i have a map selected from the map page, that should
  // be the passport that shows up first"
  test('the site bar’s passport opens the map last open first, and switches to any map’s passport', { tag: '@phone' }, async ({ page }) => {
    const passportFor = () => page.getByRole('combobox', { name: 'Switch passport' });
    // With no map opened yet: your own map's
    await page.goto('/passport');
    await expect(page.getByRole('heading', { level: 1, name: HOME_MAP })).toBeVisible();
    await expect(pageStatus(page)).toHaveText(/^Page 1 of \d+: Cover$/);
    await expect(passportFor()).toHaveValue('map-home');
    await expect(passportFor().locator('optgroup[label="Your maps"] option')).toHaveText([HOME_MAP]);
    await expect(passportFor().locator('optgroup[label="Shared with you"] option')).toHaveText([
      "Sam's gap year (Sam Rivers’s)",
      'The Morgans (Alex Morgan’s)',
      "Fran's views from orbit (Fran Okafor’s)",
    ]);

    // Switched in place: another map's passport, and its way back to its map
    await passportFor().selectOption('map-sam');
    await expect(page.getByRole('heading', { level: 1, name: SAM_MAP })).toBeVisible();
    await expect(page).toHaveURL(/\/passport$/);
    await expect(page.getByRole('link', { name: 'Back to the map' })).toHaveAttribute('href', '/maps/map-sam');

    // A map opened on the map page is the one the passport opens first
    await goInApp(page, '/maps/map-morgans');
    await expect(page.getByRole('heading', { level: 1, name: 'The Morgans', exact: true })).toBeAttached();
    await goInApp(page, '/passport');
    await expect(page.getByRole('heading', { level: 1, name: 'The Morgans' })).toBeVisible();
    await expect(passportFor()).toHaveValue('map-morgans');
    await expect(page.getByRole('link', { name: 'Back to the map' })).toHaveAttribute('href', '/maps/map-morgans');
  });

  // 16 Dec 2026, the user's report: on their third map, the passport was the third map's, but
  // the site bar's "My map" opened the first. "Once a map is selected we need to make sure its
  // the one used site wide"
  test('a map chosen on the map page or the passport is the one the site bar’s “My map” opens', async ({ page }) => {
    const siteBar = page.locator('#site-nav');
    const passportFor = () => page.getByRole('combobox', { name: 'Switch passport' });

    // Chosen on the map page: the passport and "My map" open it
    await openMap(page, '/maps/map-morgans');
    await goInApp(page, '/passport');
    await expect(page.getByRole('heading', { level: 1, name: 'The Morgans' })).toBeVisible();
    await siteBar.getByRole('link', { name: 'My Map', exact: true }).click();
    await expect(page).toHaveURL(/\/map$/);
    await expect(page.getByRole('heading', { level: 1, name: 'The Morgans', exact: true })).toBeAttached();
    await expect(page.getByRole('heading', { level: 1, name: HOME_MAP, exact: true })).toHaveCount(0);

    // Chosen in the passport: "My map" opens that one
    await goInApp(page, '/passport');
    await passportFor().selectOption('map-sam');
    await expect(page.getByRole('heading', { level: 1, name: SAM_MAP })).toBeVisible();
    await siteBar.getByRole('link', { name: 'My Map', exact: true }).click();
    await expect(page).toHaveURL(/\/map$/);
    await expect(page.getByRole('heading', { level: 1, name: SAM_MAP, exact: true })).toBeAttached();

    // And a fresh visit to /map too
    await openMap(page);
    await expect(page.getByRole('heading', { level: 1, name: SAM_MAP, exact: true })).toBeAttached();
  });

  test('opens from the stats, and its pages turn with the buttons, the arrow keys and the page list', async ({ page }) => {
    await openMap(page);
    await openStats(page);
    await page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('link', { name: 'Passport', exact: true }).click();
    await expect(page).toHaveURL(/\/maps\/map-home\/passport$/);
    await expect(page.getByRole('heading', { level: 1, name: HOME_MAP })).toBeVisible();
    await expect(pageStatus(page)).toHaveText('Page 1 of 23: Cover');
    await expect(book(page).getByRole('heading', { level: 2, name: 'Passport' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Previous page' })).toBeDisabled();

    // The photo page: each traveller with where they were born and their favourite country
    await page.getByRole('button', { name: 'Next page' }).click();
    await expect(book(page).getByRole('heading', { level: 2, name: 'Travellers' })).toBeVisible();
    await expect(book(page).getByRole('listitem')).toHaveText([/Charlie.*United Kingdom.*Japan/, /Alex.*Ireland.*Italy/]);
    // Its heading is for screen readers alone (27 Nov 2026, the user's wish)
    const travellersBox = await book(page).getByRole('heading', { level: 2, name: 'Travellers' }).boundingBox();
    expect(travellersBox.width).toBeLessThanOrEqual(1);
    // Each photo box as tall as the details beside it, down to their last line (24 Nov 2026),
    // 10rem wide, a real passport photo's shape, the details moved over (27 Nov 2026)
    for (const card of await book(page).getByRole('listitem').all()) {
      const [photo, details] = [await card.locator('[data-passport-photo]').boundingBox(), await card.locator('[data-beside-photo]').boundingBox()];
      expect(Math.abs(photo.y - details.y)).toBeLessThan(1);
      expect(Math.abs(photo.y + photo.height - (details.y + details.height))).toBeLessThan(1);
      expect(photo.width).toBeCloseTo(160, 0);
      expect(photo.width / photo.height).toBeGreaterThan(0.7);
      expect(details.x).toBeGreaterThan(photo.x + photo.width);
    }

    // The arrow keys: the first visa page (the United Kingdom, lived in since 1990) and back
    await page.keyboard.press('ArrowRight');
    await expect(pageStatus(page)).toHaveText('Page 3 of 23: United Kingdom');
    await expect(book(page).getByRole('heading', { level: 2, name: 'United Kingdom' })).toBeVisible();
    await expect(book(page).getByText('Lived there, from 14 Jan 1990')).toBeVisible();
    await page.keyboard.press('ArrowLeft');
    await expect(pageStatus(page)).toHaveText('Page 2 of 23: Charlie and Alex');

    // The Netherlands: first visited the day before its first photo, which dates its stamp
    await pageList(page).selectOption({ label: '6. Netherlands' });
    await expect(book(page).getByText('Visited, first on 11 Mar 2016')).toBeVisible();
    await expect(stampButton(page, 'Amsterdam Canal Ring')).toHaveAccessibleDescription(
      'Amsterdam Canal Ring, stamped 12 Mar 2016, UNESCO World Heritage Site, 1 photo.',
    );

    // Italy, from the page list: four stamps in the order they were stamped (Venice on the
    // Carnival trip, 2026), and the rest to collect
    await pageList(page).selectOption({ label: '21. Italy' });
    await expect(book(page).getByRole('heading', { level: 2, name: 'Italy' })).toBeVisible();
    const stamps = book(page).getByRole('region', { name: 'Landmark stamps (4)' });
    const opens = stamps.getByRole('button', { name: /^Open the photo of / });
    await expect(opens).toHaveCount(4);
    const order = ['Colosseum', 'Historic Centre of Florence', 'Portovenere and Cinque Terre', 'Venice and its Lagoon'];
    for (const [i, name] of order.entries()) await expect(opens.nth(i)).toHaveAccessibleName(`Open the photo of ${name}`);
    await expect(stampButton(page, 'Colosseum')).toHaveAccessibleDescription('Colosseum, stamped 3 Jul 2025, 1 photo.');
    const toStamp = book(page).getByRole('region', { name: 'Still to stamp (54)' });
    await expect(toStamp.getByRole('listitem')).toHaveCount(12);
    await toStamp.getByRole('button', { name: 'Show all 54' }).click();
    await expect(toStamp.getByRole('listitem')).toHaveCount(54);
    await expect(toStamp.getByRole('listitem').filter({ hasText: 'Pompeii and Herculaneum' })).toHaveText(
      'Pompeii and Herculaneum (UNESCO World Heritage Site)',
    );

    // A stamp opens its photo; the arrow keys leave the page alone while the photo is open
    await stampButton(page, 'Colosseum').click();
    const viewer = page.getByRole('dialog', { name: 'First morning in Rome' });
    await expect(viewer).toBeVisible();
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Escape');
    await expect(viewer).toBeHidden();
    await expect(pageStatus(page)).toHaveText('Page 21 of 23: Italy');

    // Austria (Alex's conference, March 2026), then the back page: the totals (the owner counts
    // the stamp on the hidden photo)
    await page.getByRole('button', { name: 'Next page' }).click();
    await expect(book(page).getByRole('heading', { level: 2, name: 'Austria' })).toBeVisible();
    await page.getByRole('button', { name: 'Next page' }).click();
    await expect(book(page).getByRole('heading', { level: 2, name: 'Totals' })).toBeVisible();
    // 20 places, 25 stamps (13 from photos, 12 heritage sites ticked), 22 of them World Heritage
    // Sites; then the travel stats (16 Dec 2026): all 20 places UN members, London, Dublin, Lisbon
    // and Cape Town ticked, the demo trips' 26 flights, and the completed trips' days away and
    // distance, in miles as the map's home is the UK
    await expect(book(page).getByRole('definition')).toHaveText(['20', '5 of 7', '0 of 5', '25', '22', '20 of 193', '4', '26', '282', '62,900']);
    await expect(book(page).getByText('Miles travelled')).toBeVisible();
    // The passport office's own stamp, under how stamps work
    await expect(book(page).locator('[data-passport-office-stamp]')).toBeVisible();
    // All of it on the page, nothing to scroll, on a laptop's screen
    const totals = book(page).locator('[data-passport-totals]');
    await expect.poll(() => totals.evaluate((el) => el.closest('.overflow-y-auto').scrollHeight - el.closest('.overflow-y-auto').clientHeight)).toBeLessThanOrEqual(1);
    await expect(page.getByRole('button', { name: 'Next page' })).toBeDisabled();
  });

  // 24 Nov 2026, the user's wish: nobody picks a stamp's photo in the passport
  test('a stamp shows its earliest photo, with nothing to choose', async ({ page }) => {
    await openPassport(page);
    await pageList(page).selectOption({ label: '8. France' });
    await expect(book(page).getByRole('heading', { level: 2, name: 'France' })).toBeVisible();
    const seine = stampButton(page, 'Paris, Banks of the Seine');
    await expect(seine.locator('image')).toHaveAttribute('href', /\/eiffel-tower\//);
    await expect(seine).toHaveAccessibleDescription(/2 photos\.$/);
    await expect(page.getByRole('button', { name: /^Choose the photo for / })).toHaveCount(0);
    await expect(page.getByText('Choose photo', { exact: true })).toHaveCount(0);
  });

  test('the map marks the stamped landmarks’ pins in gold, and its key says so', async ({ page }) => {
    await openMap(page);
    const key = page.getByRole('list', { name: 'Map key' });
    await expect(key.getByText('Stamped landmark')).toBeVisible();
    // Opening France zooms the map in on it; once more brings the pins (the zoom is a screen
    // scale: the test's 1280-pixel screen shows France smaller than a 1920 one does)
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    await expect(page.getByRole('dialog', { name: 'France' })).toBeVisible();
    await page.keyboard.press('Escape');
    await page.getByRole('group', { name: 'Zoom' }).getByRole('button', { name: 'Zoom in' }).click();
    const pins = page.locator('[data-landmark-pins]');
    // Every stamp on the map (the owner sees Belém's hidden one too), whatever the zoom
    await expect(pins).toHaveAttribute('data-stamped-pins', '25');
    await expect(pins.locator('[data-stamped] title').filter({ hasText: 'Eiffel Tower, stamped in the passport' })).toHaveCount(1);
    // The Alhambra is only a suggestion: a plain pin, when it shows
    await expect(pins.locator('[data-stamped] title').filter({ hasText: 'Alhambra' })).toHaveCount(0);
  });

  test('a viewer sees no hidden photo’s stamp and no picker', async ({ page }) => {
    // Make the test user a viewer of the map (Alex owns it here)
    await openPassport(page);
    await page.evaluate((key) => {
      const db = JSON.parse(localStorage.getItem(key));
      db.maps.find((m) => m.id === 'map-home').ownerId = 'mock-alex';
      db.mapMembers = db.mapMembers.filter((m) => !(m.mapId === 'map-home' && m.userId === 'mock-alex'));
      db.mapMembers.push({ mapId: 'map-home', userId: 'mock-user', role: 'VIEWER', createdAt: new Date().toISOString() });
      localStorage.setItem(key, JSON.stringify(db));
    }, MOCK_STORE_KEY);
    await page.reload();
    await expect(pageStatus(page)).toHaveText('Page 1 of 23: Cover');

    await pageList(page).selectOption({ label: '8. France' });
    await expect(stampButton(page, 'Paris, Banks of the Seine')).toBeVisible();
    await expect(page.getByRole('button', { name: /^Choose the photo for / })).toHaveCount(0);

    // Belém's only photo is hidden: no stamp for a viewer, and it's still to collect
    await pageList(page).selectOption({ label: '9. Portugal' });
    await expect(book(page).getByText('No landmark stamped in Portugal yet.', { exact: false })).toBeVisible();
    const toStamp = book(page).getByRole('region', { name: 'Still to stamp (17)' });
    await toStamp.getByRole('button', { name: 'Show all 17' }).click();
    await expect(toStamp.getByRole('listitem').filter({ hasText: 'Tower of Belém' })).toBeVisible();

    await pageList(page).selectOption({ label: '23. Totals' });
    // The travel stats (16 Dec 2026) are the same for a viewer
    await expect(book(page).getByRole('definition')).toHaveText(['20', '5 of 7', '0 of 5', '24', '21', '20 of 193', '4', '26', '282', '62,900']);
  });

  // 25 Nov 2026, the user's wish: "improve passport page for user avatars and info"
  // 27 Nov 2026, the user's wishes: "Passport needs first name last name", "Passport also needs nationality"
  test('a traveller’s last name and nationality, set in Settings, are their surname and nationality in the passport', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const { part: thisMap } = await openSettings(page, 'This map');
    const charlieForm = thisMap.getByRole('group', { name: 'Traveller 1' });
    await expect(charlieForm.getByRole('textbox', { name: 'First name' })).toHaveValue('Charlie');
    await charlieForm.getByRole('textbox', { name: 'Last name (optional)' }).fill('Reid');
    await charlieForm.getByRole('combobox', { name: 'Nationality (optional)' }).selectOption('Ireland');
    await thisMap.getByRole('button', { name: 'Save map' }).click();
    await expect(thisMap.getByRole('status').filter({ hasText: 'Saved' })).toBeVisible();

    await openPassport(page);
    await page.getByRole('button', { name: 'Next page' }).click();
    const charlie = book(page).locator('[data-passport-traveller="trav-test"]');
    await expect(charlie.locator('[data-passport-surname]')).toHaveText('Reid');
    await expect(charlie.locator('[data-passport-given-names]')).toHaveText('Charlie');
    await expect(charlie.locator('[data-passport-nationality]')).toHaveText('Ireland');
    // No signature drawn: the whole name, in handwriting
    await expect(charlie.locator('[data-signature="name"]')).toHaveText('Charlie Reid');
    // Alex has given none
    const alex = await turnToTraveller(page, 'Alex', 'trav-alex');
    await expect(alex.locator('[data-passport-surname]')).toHaveText('Not given');
    await expect(alex.locator('[data-passport-nationality]')).toHaveText('Not given');
  });

  // 27 Nov 2026, the user's wish: "below the passport we should have a edit data container for
  // the peoples info"
  test('the travellers’ details are changed under the book, and the book shows them', { tag: '@phone' }, async ({ page }) => {
    await openPassport(page);
    // Folded away behind "Edit details" (27 Nov 2026, the user's wish)
    const details = page.getByRole('form', { name: 'Travellers’ details' });
    await expect(page.getByRole('heading', { level: 2, name: 'Travellers’ details' })).toBeVisible();
    await expect(details).toBeHidden();
    const edit = page.getByRole('button', { name: 'Edit details' });
    await expect(edit).toHaveAttribute('aria-expanded', 'false');
    await edit.click();
    await expect(details).toBeVisible();
    await expect(page.getByRole('button', { name: 'Close the travellers’ details' })).toHaveAttribute('aria-expanded', 'true');
    const alexForm = details.getByRole('group', { name: 'Alex' });
    await expect(alexForm.getByRole('textbox', { name: 'First name' })).toHaveValue('Alex');
    await alexForm.getByRole('textbox', { name: 'Last name (optional)' }).fill('Byrne');
    await alexForm.getByRole('combobox', { name: 'Nationality (optional)' }).selectOption('Ireland');
    await details.getByRole('button', { name: 'Save details' }).click();
    await expect(details.getByRole('status').filter({ hasText: 'Saved' })).toBeVisible();

    const alex = await turnToTraveller(page, 'Alex', 'trav-alex');
    await expect(alex.locator('[data-passport-surname]')).toHaveText('Byrne');
    await expect(alex.locator('[data-passport-given-names]')).toHaveText('Alex');
    await expect(alex.locator('[data-passport-nationality]')).toHaveText('Ireland');
    // Kept: still there after a reload
    await page.reload();
    await page.getByRole('button', { name: 'Edit details' }).click();
    await expect(page.getByRole('form', { name: 'Travellers’ details' }).getByRole('group', { name: 'Alex' }).getByRole('textbox', { name: 'Last name (optional)' })).toHaveValue('Byrne');
  });

  test('an editor gives a traveller a passport photo and a signature, which the share link shows', { tag: '@phone' }, async ({ page }) => {
    // The passport, its share link, the account page to sign out and the link again: past 60 s
    // on a busy machine (19 Dec 2026, both tries ran out signing out)
    test.slow();
    await openPassport(page);
    // The map's link open to anyone, for the end (the seed's is for the people on it)
    await page.evaluate((key) => {
      const db = JSON.parse(localStorage.getItem(key));
      db.maps.find((m) => m.id === 'map-home').linkAccess = 'ANYONE_WITH_LINK';
      localStorage.setItem(key, JSON.stringify(db));
    }, MOCK_STORE_KEY);
    await page.reload();
    await expect(pageStatus(page)).toHaveText(/^Page 1 of \d+: Cover$/);
    await page.getByRole('button', { name: 'Next page' }).click();
    const charlie = book(page).locator('[data-passport-traveller="trav-test"]');
    // The details: home, when they started travelling, the day of issue, a passport number
    await expect(charlie).toContainText('Date of birth14 Jan 1990');
    await expect(charlie).toContainText('HomeUnited Kingdom');
    await expect(charlie).toContainText(/Travelling since\d{4}/);
    await expect(charlie).toContainText(/Passport no\.MP\d{7}/);
    // No signature drawn yet: the name in handwriting
    await expect(charlie.locator('[data-signature="name"]')).toHaveText('Charlie');

    // A photo from the map's own, placed in the box
    await charlie.getByRole('button', { name: 'Choose a photo of Charlie' }).click();
    const dialog = page.getByRole('dialog', { name: 'Charlie’s passport photo' });
    // It opens on the two choices, not the photos (25 Dec 2026, the user's wish)
    await expect(dialog.getByRole('button', { name: 'Upload a photo of Charlie' })).toBeVisible();
    await expect(dialog.getByRole('button', { name: 'First morning in Rome' })).toHaveCount(0);
    await dialog.getByRole('button', { name: 'Pick from the album' }).click();
    await dialog.getByRole('button', { name: 'First morning in Rome' }).click();
    await dialog.getByLabel('Zoom').fill('2');
    await dialog.getByRole('group', { name: /passport photo: drag it/ }).press('ArrowLeft');
    await dialog.getByRole('button', { name: 'Save the photo' }).click();
    await expect(dialog).toBeHidden();
    const photo = charlie.locator('[data-passport-photo="MAP"] img');
    await expect(photo).toBeVisible();
    await expect(photo).toHaveAttribute('style', /scale\(2\)/);
    // Done: the photo's button and its camera are gone for good (11 Dec 2026, the user's wish)
    await expect(charlie.getByRole('button', { name: 'Choose a photo of Charlie' })).toHaveCount(0);
    await expect(charlie.locator('[data-portrait-camera]')).toHaveCount(0);

    // A signature drawn with the mouse (or a finger)
    await charlie.getByRole('button', { name: 'Sign as Charlie' }).click();
    const sign = page.getByRole('dialog', { name: 'Charlie’s signature' });
    const pad = await sign.locator('[data-signature-pad]').boundingBox();
    await page.mouse.move(pad.x + pad.width * 0.1, pad.y + pad.height * 0.7);
    await page.mouse.down();
    for (const [x, y] of [[0.2, 0.3], [0.3, 0.7], [0.45, 0.35], [0.6, 0.6], [0.85, 0.4]]) {
      await page.mouse.move(pad.x + pad.width * x, pad.y + pad.height * y, { steps: 4 });
    }
    await page.mouse.up();
    await sign.getByRole('button', { name: 'Save the signature' }).click();
    await expect(sign).toBeHidden();
    await expect(charlie.getByRole('img', { name: 'Charlie’s signature' })).toBeVisible();
    // Both done: the passport looks like a real one, with nothing to press; the details under it change them
    await expect(charlie.getByRole('button')).toHaveCount(0);
    await page.getByRole('button', { name: 'Edit details' }).click();
    await expect(page.locator('[data-details-signature="trav-test"]').getByRole('button', { name: 'Sign again as Charlie' })).toBeVisible();
    await expect(page.locator('[data-details-photo="trav-test"]').getByRole('button', { name: 'Change Charlie’s passport photo' })).toBeVisible();

    // Through the map's share link: the photo and the signature, nothing to change (the owner
    // keeps their role there, so still sees the date of birth)
    const sharedTraveller = async (inApp = false) => {
      if (inApp) {
        await goInApp(page, `/shared/${HOME_SHARE_CODE}/passport`);
        await expect(pageStatus(page)).toHaveText(/^Page 1 of \d+: Cover$/);
      } else await openPassport(page, `/shared/${HOME_SHARE_CODE}/passport`);
      await page.getByRole('button', { name: 'Next page' }).click();
      return book(page).locator('[data-passport-traveller="trav-test"]');
    };
    let shared = await sharedTraveller();
    await expect(shared.locator('[data-passport-photo="MAP"] img')).toBeVisible();
    await expect(shared.getByRole('img', { name: 'Charlie’s signature' })).toBeVisible();
    await expect(shared.getByRole('button')).toHaveCount(0);
    // Anyone else with the link: the same, never the date of birth (a page load would sign the
    // mock in again: move within the app)
    await signOut(page);
    shared = await sharedTraveller(true);
    await expect(shared.locator('[data-passport-photo="MAP"] img')).toBeVisible();
    await expect(shared.getByRole('img', { name: 'Charlie’s signature' })).toBeVisible();
    await expect(shared).not.toContainText('Date of birth');
    await expect(shared.getByRole('button')).toHaveCount(0);
  });

  // 11 Dec 2026, the user's wishes: "a little upload photo button to each of these, which opens a
  // modal ... where you can find a image that will fit nicely in the frame", "an image container
  // and change image option in the travellers details section", "i should also be allowed to
  // upload one"; and their report: "born in option and home option are set together ... and it
  // set the home for both people at once"
  test('a photo uploaded from the camera button, changed from the details, and each traveller’s own home', { tag: '@phone' }, async ({ page }) => {
    await openPassport(page);
    await page.getByRole('button', { name: 'Next page' }).click();
    const charlie = book(page).locator('[data-passport-traveller="trav-test"]');
    await charlie.getByRole('button', { name: 'Add Charlie’s passport photo' }).click();
    const dialog = page.getByRole('dialog', { name: 'Charlie’s passport photo' });
    await expect(dialog.getByText('An uploaded photo is kept for the passport alone, never added to the map’s photos.')).toBeVisible();
    await dialog.locator('[data-portrait-file]').setInputFiles(await makeJpeg(page, { name: 'me.jpg' }));
    // Fitted to the passport's frame before anything is sent
    await expect(dialog.locator('[data-portrait-cropper] img')).toHaveAttribute('src', /^blob:/);
    await dialog.getByLabel('Zoom').fill('1.5');
    await dialog.getByRole('button', { name: 'Save the photo' }).click();
    await expect(dialog).toBeHidden();
    const photo = charlie.locator('[data-passport-photo="UPLOAD"] img');
    await expect(photo).toBeVisible();
    await expect(photo).toHaveAttribute('style', /scale\(1\.5\)/);
    // The camera and "Choose a photo" are gone once it has one (11 Dec 2026, the user's wish)
    await expect(charlie.locator('[data-portrait-camera]')).toHaveCount(0);
    await expect(charlie.getByRole('button', { name: 'Choose a photo of Charlie' })).toHaveCount(0);
    await expect(charlie.getByRole('button', { name: 'Sign as Charlie' })).toBeVisible();
    // Never one of the map's photos
    const photos = await page.evaluate((key) => JSON.parse(localStorage.getItem(key)).photos.length, MOCK_STORE_KEY);

    // Under the book: the same photo, and "Change the photo" opens the same dialog, where it's moved
    await page.getByRole('button', { name: 'Edit details' }).click();
    const details = page.locator('[data-details-photo="trav-test"]');
    await expect(details.locator('[data-passport-photo="UPLOAD"] img')).toBeVisible();
    await details.getByRole('button', { name: 'Change Charlie’s passport photo' }).click();
    await expect(dialog.locator('[data-portrait-current="UPLOAD"]')).toBeVisible();
    await dialog.getByRole('button', { name: 'Move or zoom this photo' }).click();
    await dialog.getByLabel('Zoom').fill('3');
    await dialog.getByRole('button', { name: 'Save the photo' }).click();
    await expect(dialog).toBeHidden();
    await expect(photo).toHaveAttribute('style', /scale\(3\)/);
    expect(await page.evaluate((key) => JSON.parse(localStorage.getItem(key)).photos.length, MOCK_STORE_KEY)).toBe(photos);

    // Each traveller's own home: Charlie moves to France, born in Afghanistan; Alex stays in the UK
    await page.locator('#traveller-0-home').selectOption('FR');
    await page.locator('#traveller-0-birth').selectOption('AF');
    await page.getByRole('button', { name: 'Save details' }).click();
    await expect(page.locator('[data-passport-details]').getByText('Saved')).toBeVisible();
    // A new birthplace brings a page and reads the passport again
    const charlieNow = await turnToTraveller(page, 'Charlie', 'trav-test');
    await expect(charlieNow).toContainText('HomeFrance');
    await expect(charlieNow).toContainText('Born inAfghanistan');
    await expect(await turnToTraveller(page, 'Alex', 'trav-alex')).toContainText('HomeUnited Kingdom');
  });

  // 26 Nov 2026, the user's wish: "add choosing passport colour, just the cover colour"; and its
  // lettering, 27 Nov 2026: "we need an option for silver or gold lettering"
  test('the owner chooses the cover’s colour and lettering, kept for the map and shown through its link', { tag: '@phone' }, async ({ page }) => {
    // Three page loads of the passport: each can take most of 20 s on a busy machine
    test.slow();
    await openPassport(page);
    const picker = page.getByRole('group', { name: 'Cover colour' });
    const lettering = page.getByRole('group', { name: 'Lettering' });
    // The test user's plan is Business: navy, with silver lettering
    await expect(picker.getByRole('radio', { name: /Navy/ })).toBeChecked();
    await expect(lettering.getByRole('radio', { name: /Silver/ })).toBeChecked();
    const style = (name) => () => book(page).locator('.poster-look').first().evaluate((el, prop) => el.style.getPropertyValue(prop), name);
    const board = style('--board');
    const foil = style('--foil');
    expect(await board()).toBe('');
    expect(await foil()).toBe('');
    await picker.getByText('Green', { exact: true }).click();
    await expect(picker.getByRole('radio', { name: /Green/ })).toBeChecked();
    await expect.poll(board).toBe('var(--cover-green)');
    await lettering.getByText('Gold', { exact: true }).click();
    await expect(lettering.getByRole('radio', { name: /Gold/ })).toBeChecked();
    await expect.poll(foil).toBe('var(--foil-gold)');
    // The cover's foil is gold now: its crest's brightest shade is the gold token's
    const coverFoil = () => book(page).locator('[data-cover]').evaluate((el) => getComputedStyle(el).getPropertyValue('--foil').trim());
    expect(await coverFoil()).toBe(await page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--foil-gold').trim()));

    // Kept: after a reload, and through the map's link (which offers no choice)
    await page.reload();
    await expect(pageStatus(page)).toHaveText(/^Page 1 of \d+: Cover$/, { timeout: 20_000 });
    await expect(page.getByRole('group', { name: 'Cover colour' }).getByRole('radio', { name: /Green/ })).toBeChecked();
    await expect(page.getByRole('group', { name: 'Lettering' }).getByRole('radio', { name: /Gold/ })).toBeChecked();
    await expect.poll(board).toBe('var(--cover-green)');
    await expect.poll(foil).toBe('var(--foil-gold)');
    await openPassport(page, `/shared/${HOME_SHARE_CODE}/passport`);
    await expect.poll(board).toBe('var(--cover-green)');
    await expect.poll(foil).toBe('var(--foil-gold)');
    await expect(page.getByRole('group', { name: 'Cover colour' })).toHaveCount(0);
    await expect(page.getByRole('group', { name: 'Lettering' })).toHaveCount(0);
  });

  // 19 Dec 2026, the user's wishes: "add a pink passport option", "dont start a new row for 1
  // passport option", "remove this line under the text", "call it passport design"
  test('the cover can be pink, the colours in even rows, under “Passport design” with no extra line', { tag: '@phone' }, async ({ page }) => {
    await openPassport(page);
    const card = page.locator('section[data-passport-cover-card]');
    await expect(card.getByRole('heading', { level: 2, name: 'Passport design' })).toBeVisible();
    await expect(card.locator('.atlas-rule')).toHaveCount(0);
    const picker = page.getByRole('group', { name: 'Cover colour' });
    const choices = picker.locator('[data-cover-colour]');
    // Eight since purple (21 Dec 2026): one row from md, two rows of four below it
    await expect(choices).toHaveCount(8);
    const tops = await choices.evaluateAll((els) => [...new Set(els.map((el) => Math.round(el.getBoundingClientRect().top)))]);
    expect(tops).toHaveLength(page.viewportSize().width >= 768 ? 1 : 2);
    await picker.getByText('Pink', { exact: true }).click();
    await expect(picker.getByRole('radio', { name: /Pink/ })).toBeChecked();
    const board = () => book(page).locator('.poster-look').first().evaluate((el) => el.style.getPropertyValue('--board'));
    await expect.poll(board).toBe('var(--cover-pink)');
    const leather = await book(page).locator('[data-cover]').evaluate((el) => getComputedStyle(el).getPropertyValue('--board').trim());
    expect(leather).toBe('#b3456f');
    await page.reload();
    await expect(pageStatus(page)).toHaveText(/^Page 1 of \d+: Cover$/, { timeout: 20_000 });
    await expect(page.getByRole('group', { name: 'Cover colour' }).getByRole('radio', { name: /Pink/ })).toBeChecked();
  });

  // 21 Dec 2026, the user's wishes: "need 1 more colour for passports and i need bronze lettering option"
  test('the cover can be purple with bronze lettering, the three letterings in one row, kept after a reload', { tag: '@phone' }, async ({ page }) => {
    await openPassport(page);
    const picker = page.getByRole('group', { name: 'Cover colour' });
    const lettering = page.getByRole('group', { name: 'Lettering' });
    const letterings = lettering.locator('[data-cover-lettering]');
    await expect(letterings).toHaveCount(3);
    const tops = await letterings.evaluateAll((els) => [...new Set(els.map((el) => Math.round(el.getBoundingClientRect().top)))]);
    expect(tops).toHaveLength(1);
    // Every choice whole on the screen, a phone's too
    const width = page.viewportSize().width;
    for (const box of await page.locator('[data-cover-colour], [data-cover-lettering]').evaluateAll((els) => els.map((el) => el.getBoundingClientRect()))) {
      expect(box.left).toBeGreaterThanOrEqual(0);
      expect(box.right).toBeLessThanOrEqual(width);
    }
    await picker.getByText('Purple', { exact: true }).click();
    await expect(picker.getByRole('radio', { name: /Purple/ })).toBeChecked();
    await lettering.getByText('Bronze', { exact: true }).click();
    await expect(lettering.getByRole('radio', { name: /Bronze/ })).toBeChecked();
    const style = (name) => () => book(page).locator('.poster-look').first().evaluate((el, prop) => el.style.getPropertyValue(prop), name);
    await expect.poll(style('--board')).toBe('var(--cover-purple)');
    await expect.poll(style('--foil')).toBe('var(--foil-bronze)');
    const cover = (prop) => book(page).locator('[data-cover]').evaluate((el, p) => getComputedStyle(el).getPropertyValue(p).trim(), prop);
    expect(await cover('--board')).toBe('#522a72');
    expect(await cover('--foil')).toBe('#c8874f');
    // The little passports under "Lettering" wear the purple too
    await expect(lettering.locator('[data-cover-lettering="BRONZE"] [data-little-passport]')).toHaveAttribute('style', /--cover-purple/);
    await page.reload();
    await expect(pageStatus(page)).toHaveText(/^Page 1 of \d+: Cover$/, { timeout: 20_000 });
    await expect(page.getByRole('group', { name: 'Cover colour' }).getByRole('radio', { name: /Purple/ })).toBeChecked();
    await expect(page.getByRole('group', { name: 'Lettering' }).getByRole('radio', { name: /Bronze/ })).toBeChecked();
  });

  test('a share link opens the passport read only; a trip’s link has none', async ({ page }) => {
    // The owner, through their own map's link: still no picker (that's on the map's own address)
    await openPassport(page, `/shared/${HOME_SHARE_CODE}/passport`);
    await expect(page.getByRole('heading', { level: 1, name: HOME_MAP })).toBeVisible();
    await pageList(page).selectOption({ label: '8. France' });
    await expect(stampButton(page, 'Paris, Banks of the Seine')).toBeVisible();
    await expect(page.getByRole('button', { name: /^Choose the photo for / })).toHaveCount(0);
    await expect(page.getByRole('link', { name: 'Back to the map' })).toHaveAttribute('href', `/shared/${HOME_SHARE_CODE}`);

    // Sam's map, shared with anyone who has the link: its stamp opens through the link
    await openPassport(page, `/shared/${SAM_SHARE_CODE}/passport`);
    await expect(page.getByRole('heading', { level: 1, name: SAM_MAP })).toBeVisible();
    // Australia (lived in since 2001) comes first, then Thailand
    await pageList(page).selectOption({ label: '4. Thailand' });
    await stampButton(page, 'Historic City of Ayutthaya').click();
    await expect(page.getByRole('dialog', { name: 'Temple roofs' })).toBeVisible();
    await page.keyboard.press('Escape');

    // A trip's link
    await page.goto('/shared/TRPT-AK7S-MR42/passport');
    await expect(page.getByRole('alert')).toHaveText(/This link doesn’t work/);
    await expect(page.getByRole('heading', { level: 1, name: 'Passport' })).toBeVisible();
  });

  // 26 Nov 2026, the audit: on a 720-pixel screen the book and bar never both fitted. 27 Nov
  // 2026, the user's wishes: the book 10% taller than the room left above the bar on the first
  // view (it looked short on a laptop), and the bar under it, never floating over its foot
  // 11 Dec 2026, the user's wishes: taller where the travellers' pages need it (below), never
  // shorter than this
  test('the book is at least 10% taller than the first view’s room, its page bar under it, and book and bar fit together once scrolled to', async ({ page }) => {
    const bar = page.getByRole('navigation', { name: 'Passport pages' });
    const leaves = page.locator('[data-book-height]');
    await page.setViewportSize({ width: 1440, height: 900 });
    await openPassport(page);
    await expect(book(page).locator('[data-cover]')).toBeVisible();
    await expect(bar).toHaveCSS('position', 'static');
    let bookBox = await leaves.boundingBox();
    let barBox = await bar.boundingBox();
    // 16 between the book and the bar, 8 under the bar
    const room = 900 - barBox.height - 16 - 8 - bookBox.y;
    expect(bookBox.height).toBeGreaterThanOrEqual(Math.round(room * 1.1) - 1);
    expect(barBox.y).toBeGreaterThanOrEqual(bookBox.y + bookBox.height);
    await leaves.evaluate((el) => el.scrollIntoView({ block: 'start' }));
    bookBox = await leaves.boundingBox();
    barBox = await bar.boundingBox();
    // Within a pixel: the page's top (the bucket list's, 19 Dec 2026) is a fractional height, so
    // scrolled to whole pixels the book can start half a pixel above the screen
    expect(bookBox.y).toBeGreaterThanOrEqual(-1);
    expect(barBox.y + barBox.height).toBeLessThanOrEqual(900);

    await page.evaluate(() => window.scrollTo(0, 0));
    await page.setViewportSize({ width: 1280, height: 720 });
    // The travellers' pages need 648: as much of it as fits with the bar once scrolled to
    const barHeight = (await bar.boundingBox()).height;
    await expect.poll(async () => Number(await leaves.getAttribute('data-book-height'))).toBe(Math.round(720 - barHeight - 16 - 8 - 8));
    await leaves.evaluate((el) => el.scrollIntoView({ block: 'start' }));
    bookBox = await leaves.boundingBox();
    barBox = await bar.boundingBox();
    expect(bookBox.y).toBeGreaterThanOrEqual(-1);
    expect(bookBox.y + bookBox.height).toBeLessThanOrEqual(barBox.y);
    expect(barBox.y + barBox.height).toBeLessThanOrEqual(720);
  });

  // 11 Dec 2026, the user's wishes: "make the passport a little taller so the person pages dont
  // need to scroll", then "its too tall now with loads of blank space" at a fixed 42rem; and
  // "we dont need these two stray << on thier own line"
  test('a travellers’ page shows whole with no blank room under it, its machine line on one line', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    // Charlie and Alex with every detail; Sam's map with no date of birth
    for (const [path, height] of [
      ['/maps/map-home/passport', 648],
      ['/maps/map-sam/passport', 613],
    ]) {
      await openPassport(page, path);
      await pageList(page).selectOption('1');
      const traveller = book(page).locator('[data-passport-traveller]').first();
      await expect(traveller).toBeVisible();
      const leaves = page.locator('[data-book-height]');
      await expect.poll(async () => Math.abs(Number(await leaves.getAttribute('data-book-height')) - height)).toBeLessThanOrEqual(3);
      const room = await traveller.evaluate((el) => {
        const scroller = el.closest('.overflow-y-auto');
        const style = getComputedStyle(scroller);
        const content = scroller.firstElementChild.offsetHeight + parseFloat(style.paddingTop) + parseFloat(style.paddingBottom);
        return { scrolls: scroller.scrollHeight - scroller.clientHeight, spare: scroller.clientHeight - content };
      });
      expect(room.scrolls).toBe(0);
      expect(room.spare).toBeLessThanOrEqual(2);
      // The hidden copy the book measured is gone
      await expect(page.locator('[data-measuring-leaves]')).toHaveCount(0);
      const line = book(page).locator('p.font-mono');
      expect(await line.evaluate((el) => el.offsetHeight <= parseFloat(getComputedStyle(el).lineHeight) + 1)).toBe(true);
    }
  });

  // 17 Dec 2026, the user's pick for the empty right-hand page beside a lone traveller
  test('the bearer’s request fills the right-hand page beside a lone traveller, naming everyone on the map', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    const request = book(page).locator('[data-bearer-request]');
    // Sam's solo map: on the right-hand page, clear of the fold, with the printed crest
    await openPassport(page, '/maps/map-sam/passport');
    await pageList(page).selectOption('1');
    await expect(request).toBeVisible();
    await expect(request.locator('[data-bearer-words]')).toHaveText(
      'My Planet View requests all those whom it may concern to let Sam wander freely, take far too many photos and come home with stories.',
    );
    await expect(request.locator('svg[data-crest="printed"]')).toBeVisible();
    const bookBox = await book(page).locator('[data-book-height]').boundingBox();
    const requestBox = await request.boundingBox();
    expect(requestBox.x).toBeGreaterThan(bookBox.x + bookBox.width / 2);
    const travellerBox = await book(page).locator('[data-passport-traveller]').boundingBox();
    expect(travellerBox.x + travellerBox.width).toBeLessThan(bookBox.x + bookBox.width / 2);
    // As tall as the traveller's box, never below it, its wavy security print along the foot
    expect(Math.abs(requestBox.y - travellerBox.y)).toBeLessThanOrEqual(1);
    expect(Math.abs(requestBox.y + requestBox.height - (travellerBox.y + travellerBox.height))).toBeLessThanOrEqual(1);
    await expect(request.locator('[data-security-waves]')).toBeVisible();
    await expect(book(page).locator('[data-book-serial]')).toHaveText(/^\d{9}$/);

    // The couple's spread is full: none
    await openPassport(page);
    await pageList(page).selectOption('1');
    await expect(book(page).locator('[data-passport-traveller]')).toHaveCount(2);
    await expect(request).toHaveCount(0);

    // The Morgans, three of them: Alex, then the oldest first, Nora (1962), then Charlie (1990),
    // so Charlie's spread has it, naming all three
    await openPassport(page, '/maps/map-morgans/passport');
    await pageList(page).selectOption('1');
    await expect(request).toHaveCount(0);
    await pageList(page).selectOption('2');
    await expect(pageStatus(page)).toHaveText(/^Page 3 of \d+: Charlie$/);
    await expect(request).toContainText('to let Alex, Nora and Charlie wander freely');
  });

  test('a phone has no empty page, so no bearer’s request', { tag: '@phone' }, async ({ page }) => {
    // A phone's width in the desktop project too
    await page.setViewportSize({ width: 412, height: 915 });
    await openPassport(page, '/maps/map-sam/passport');
    await pageList(page).selectOption('1');
    await expect(book(page).locator('[data-passport-traveller]')).toBeVisible();
    await expect(book(page).locator('[data-bearer-request]')).toBeHidden();
  });

  // 11 Dec 2026, the user's wish: the page list's words centred
  test('the page list’s words are centred, in the box and the open list', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await openPassport(page);
    const list = pageList(page);
    await list.selectOption('3');
    const [box, words] = await list.evaluate((select) => {
      const range = document.createRange();
      range.selectNodeContents(select.querySelector('selectedcontent'));
      const [s, t] = [select.getBoundingClientRect(), range.getBoundingClientRect()];
      return [s.left + s.width / 2, t.left + t.width / 2];
    });
    expect(Math.abs(box - words)).toBeLessThanOrEqual(2);
    await expect(list.locator('option').first()).toHaveCSS('text-align', 'center');
  });

  // 19 Dec 2026, the user's wish: "the passports first page needs to fit in the screen on the
  // phones, this could be taller and still fit on the screen and not have a scrollbar. if we need
  // to make stuff smaller on very small phones we can do that also. other pages can scroll but
  // the cover and this first page need to fit on screen"
  test('on a phone the cover and the first page fit on the screen, the page drawn smaller only on a small phone', { tag: '@phone' }, async ({ page }) => {
    const bar = page.getByRole('navigation', { name: 'Passport pages' });
    const leaves = page.locator('[data-book-height]');
    // The user's phone (a Samsung's screen with both of its browser's bars), then a small one
    for (const { width, height, small } of [
      { width: 411, height: 711, small: false },
      { width: 360, height: 560, small: true },
    ]) {
      await page.setViewportSize({ width, height });
      await openPassport(page);
      const cover = book(page).locator('[data-cover]');
      await expect(cover).toBeVisible();
      await leaves.evaluate((el) => el.scrollIntoView({ block: 'start' }));
      const bookBox = await leaves.boundingBox();
      const coverBox = await cover.boundingBox();
      // Taller than a passport's shape at the screen's width (the first page needs more)
      expect(bookBox.height).toBeGreaterThan(bookBox.width * (125 / 88) + 20);
      // The whole book on the screen, the cover filling it, nothing past its foot (a pixel for
      // the scroll's rounding)
      expect(bookBox.y).toBeGreaterThanOrEqual(-1);
      expect(bookBox.y + bookBox.height).toBeLessThanOrEqual(height + 1);
      expect(Math.abs(coverBox.height - bookBox.height)).toBeLessThanOrEqual(1);
      expect(coverBox.width).toBeLessThanOrEqual(bookBox.width + 1);
      expect(await cover.evaluate((el) => el.scrollHeight - el.clientHeight)).toBeLessThanOrEqual(1);
      // The user's phone: the page bar on the screen too. A small one: a scroll below
      const barBox = await bar.boundingBox();
      if (small) expect(barBox.y + barBox.height).toBeGreaterThan(height);
      else expect(barBox.y + barBox.height).toBeLessThanOrEqual(height);

      await pageList(page).selectOption('1');
      const traveller = book(page).locator('[data-passport-traveller]').first();
      await expect(traveller).toBeVisible();
      const shown = await traveller.evaluate((el) => {
        const scroller = el.closest('.overflow-y-auto');
        return { scrolls: scroller.scrollHeight - scroller.clientHeight, zoom: el.closest('[data-leaf-content]').getAttribute('data-page-zoom') };
      });
      expect(shown.scrolls).toBe(0);
      // At full size (or as near as makes no difference) on the user's phone; smaller on a small one
      if (small) {
        expect(Number(shown.zoom)).toBeGreaterThanOrEqual(0.6);
        expect(Number(shown.zoom)).toBeLessThan(0.95);
      } else {
        expect(shown.zoom === null || Number(shown.zoom) >= 0.95).toBe(true);
      }
      await expect(page.locator('[data-measuring-leaves]')).toHaveCount(0);
    }
  });

  // 20 Dec 2026, the user's wish: "The passport on phones and tablets should have the scrollbar
  // hidden": a page still scrolls by finger, with no bar drawn down its edge; a computer keeps it
  test('a page scrolls with no scrollbar on a touch screen, and keeps it on a computer', { tag: '@phone' }, async ({ page }) => {
    await openPassport(page);
    await pageList(page).selectOption('1');
    const scroll = book(page).locator('[data-leaf-scroll]').first();
    await expect(scroll).toBeVisible();
    const touch = await page.evaluate(() => matchMedia('(pointer: coarse)').matches);
    const shown = await scroll.evaluate((el) => ({ width: getComputedStyle(el).scrollbarWidth, room: el.offsetWidth - el.clientWidth, overflow: getComputedStyle(el).overflowY }));
    expect(shown.overflow).toBe('auto');
    if (touch) expect(shown).toEqual({ width: 'none', room: 0, overflow: 'auto' });
    else expect(shown.width).toBe('auto');
  });

  test('the page bar sits under the book, never over its foot, on a phone too', { tag: '@phone' }, async ({ page }) => {
    await openPassport(page);
    const bar = page.getByRole('navigation', { name: 'Passport pages' });
    await expect(bar).toHaveCSS('position', 'static');
    const bookBox = await page.locator('[data-book-height]').boundingBox();
    const barBox = await bar.boundingBox();
    expect(bookBox.y + bookBox.height).toBeLessThanOrEqual(barBox.y);
  });

  // 8 Dec 2026, the user's report: on a phone held sideways the book was squeezed to fit the
  // screen with its bar, and its closed cover ran down over the bar and the cards under it
  test.describe('on a phone held sideways', () => {
    test.use({ viewport: { width: 915, height: 412 }, isMobile: true, hasTouch: true });

    test('the book keeps 28rem, its cover inside it, and the page scrolls on to the bar under it', async ({ page }) => {
      await openPassport(page);
      const leaves = page.locator('[data-book-height]');
      await expect.poll(async () => Number(await leaves.getAttribute('data-book-height'))).toBe(448);
      const cover = book(page).locator('[data-cover]').first();
      await expect(cover).toBeVisible();
      // Nothing of the cover past its own foot, nor the cover past the book's
      expect(await cover.evaluate((el) => el.scrollHeight - el.clientHeight)).toBeLessThanOrEqual(1);
      const [bookBox, coverBox] = [await leaves.boundingBox(), await cover.boundingBox()];
      expect(coverBox.y + coverBox.height).toBeLessThanOrEqual(bookBox.y + bookBox.height + 1);
      const bar = page.getByRole('navigation', { name: 'Passport pages' });
      expect((await bar.boundingBox()).y).toBeGreaterThanOrEqual(bookBox.y + bookBox.height);
      // Taller than the screen: a scroll away
      expect(await page.evaluate(() => document.documentElement.scrollHeight)).toBeGreaterThan(412);
      await bar.scrollIntoViewIfNeeded();
      await expect(bar).toBeInViewport();
    });
  });

  // 8 Dec 2026, the user's wishes: the stamps a little smaller on a phone (only the stamps); and
  // the links the bucket list's navy pills (19 Dec 2026, the user's wish: "replace these buttons
  // with buttons like on the bucketlist page"), the whole width on a phone, side by side wider up
  test('the links are navy pills, and the stamps are smaller on a phone', { tag: '@phone' }, async ({ page }) => {
    await openPassport(page);
    const back = page.getByRole('link', { name: 'Back to the map' });
    const scrapbook = page.getByRole('link', { name: 'Scrapbook: every landmark seen' });
    // A pill: rounded-full's radius, which Chrome gives as 3.35544e+07px
    expect(parseFloat(await back.evaluate((el) => getComputedStyle(el).borderTopLeftRadius))).toBeGreaterThan(100);
    await expect(back.locator('svg')).toHaveCount(1);
    await expect(scrapbook.locator('svg')).toHaveCount(1);
    const [backBox, scrapbookBox, rowBox] = await Promise.all([back.boundingBox(), scrapbook.boundingBox(), page.locator('[data-passport-links]').boundingBox()]);
    const width = page.viewportSize().width;
    if (width < 640) {
      // One under the other, each the row's whole width
      expect(Math.abs(backBox.width - rowBox.width)).toBeLessThanOrEqual(1);
      expect(scrapbookBox.y).toBeGreaterThan(backBox.y + backBox.height - 1);
    } else if ((width >= 704 && width < 1024) || width >= 1536) {
      expect(Math.abs(backBox.y - scrapbookBox.y)).toBeLessThanOrEqual(1);
      expect(scrapbookBox.x).toBeGreaterThan(backBox.x + backBox.width - 1);
    } else {
      // One over the other, as wide as each other: below 44rem, and beside the prints from lg until
      // 2xl, where the words' column is narrower than the pair (25 Dec 2026)
      expect(Math.abs(backBox.width - scrapbookBox.width)).toBeLessThanOrEqual(1);
      expect(scrapbookBox.y).toBeGreaterThan(backBox.y + backBox.height - 1);
    }

    const labels = await pageList(page).locator('option').allTextContents();
    await pageList(page).selectOption(String(labels.findIndex((label) => label.endsWith('. France'))));
    await expect(book(page).getByRole('heading', { level: 2, name: 'France' })).toBeVisible();
    const phone = page.viewportSize().width < 768;
    // Landmark stamps 8rem across on a phone (11rem wider up), the entry stamp 14rem (20rem)
    const stamps = book(page).locator('[data-stamp] > :is(button, [role="img"])');
    expect(await stamps.count()).toBeGreaterThan(0);
    for (const stamp of await stamps.all()) {
      expect((await stamp.boundingBox()).width).toBeLessThanOrEqual(phone ? 128.5 : 176.5);
    }
    const entry = book(page).locator('[data-entry-stamp-frame]').first();
    expect((await entry.boundingBox()).width).toBeLessThanOrEqual(phone ? 224.5 : 320.5);
  });

  // 16 Dec 2026, the user's wish: "adding a little of the countries alphabet characters to the
  // passport stamps … to make them look a bit more authentic"
  test('a page’s stamps carry its country’s own name, in its own letters', { tag: '@phone' }, async ({ page }) => {
    await openPassport(page);
    const turnTo = async (name) => {
      const labels = await pageList(page).locator('option').allTextContents();
      await pageList(page).selectOption(String(labels.findIndex((label) => label.endsWith(`. ${name}`))));
      await expect(book(page).getByRole('heading', { level: 2, name })).toBeVisible();
    };

    // Greece: under the name on the entry stamp, and after the day on the Acropolis's
    await turnTo('Greece');
    const entry = book(page).locator('[data-entry-stamp-frame]').first();
    const own = entry.locator('[data-own-name]');
    await expect(own).toHaveText('ΕΛΛΑΔΑ');
    await expect(own).toHaveAttribute('lang', 'el');
    // Inside the stamp's frame
    const [frame, ownBox] = [await entry.boundingBox(), await own.boundingBox()];
    expect(ownBox.x).toBeGreaterThanOrEqual(frame.x);
    expect(ownBox.x + ownBox.width).toBeLessThanOrEqual(frame.x + frame.width);
    expect(ownBox.y + ownBox.height).toBeLessThanOrEqual(frame.y + frame.height);
    const acropolis = book(page).locator('[data-stamp]').filter({ hasText: /acropolis of athens/i });
    await expect(acropolis.locator('textPath').last()).toHaveText(/ • ΕΛΛΑΔΑ$/);

    // Jordan's in Arabic, its letters joined, so never spaced apart
    await turnTo('Jordan');
    const arabic = book(page).locator('[data-entry-stamp-frame] [data-own-name]').first();
    await expect(arabic).toHaveText('الأردن');
    await expect(arabic).toHaveAttribute('letter-spacing', '0');

    // None where it's the English name with accents, as France's
    await turnTo('France');
    await expect(book(page).locator('[data-entry-stamp-frame]').first()).toBeVisible();
    await expect(book(page).locator('[data-entry-stamp-frame] [data-own-name]')).toHaveCount(0);
  });

  // 17 Dec 2026, the user's wish: the diamond, hexagon and octagon joined the four shapes. Italy's
  // page: Florence's stamp took the octagon, its photo framed in one; the others keep theirs
  test('a landmark stamp comes in one of seven shapes, a new one framing its photo in its own shape', async ({ page }) => {
    await openPassport(page);
    await pageList(page).selectOption({ label: '21. Italy' });
    await expect(book(page).getByRole('heading', { level: 2, name: 'Italy' })).toBeVisible();
    const stamp = (id) => book(page).locator(`[data-stamp="${id}"]`).first();
    // Each stamp's outer border, as its tag and its number of corners
    const outline = (id) =>
      stamp(id)
        .locator('svg g[fill="none"] > :first-child')
        .evaluate((el) => [el.tagName, el.getAttribute('points')?.trim().split(/\s+/).length ?? 0]);
    expect(await outline('lm-historic-centre-of-florence')).toEqual(['polygon', 8]);
    const photoFrame = stamp('lm-historic-centre-of-florence').locator('clipPath polygon');
    expect(await photoFrame.evaluate((el) => el.getAttribute('points').trim().split(/\s+/).length)).toBe(8);
    expect(await outline('lm-colosseum')).toEqual(['polygon', 3]);
    expect(await outline('lm-portovenere-and-cinque-terre')).toEqual(['ellipse', 0]);
    expect(await outline('lm-venice-and-its-lagoon')).toEqual(['rect', 0]);
  });

  test('on a phone the pages swipe', { tag: '@phone' }, async ({ page }) => {
    await openPassport(page);
    const swipe = async (dx) => {
      const leaf = book(page).getByRole('region').first();
      const box = await leaf.boundingBox();
      const y = box.y + Math.min(box.height / 2, 200);
      const x = box.x + box.width / 2;
      await leaf.dispatchEvent('pointerdown', { pointerType: 'touch', pointerId: 7, isPrimary: true, clientX: x, clientY: y, bubbles: true });
      await leaf.dispatchEvent('pointerup', { pointerType: 'touch', pointerId: 7, isPrimary: true, clientX: x + dx, clientY: y + 6, bubbles: true });
    };
    // The travellers: one spread on a wide screen, a page each on a phone (29 Nov 2026)
    const [second, third] = page.viewportSize().width >= 768 ? ['Page 2 of 23: Charlie and Alex', 'Page 3 of 23: United Kingdom'] : ['Page 2 of 24: Charlie', 'Page 3 of 24: Alex'];
    await swipe(-160);
    await expect(pageStatus(page)).toHaveText(second);
    await swipe(-160);
    await expect(pageStatus(page)).toHaveText(third);
    await swipe(160);
    await expect(pageStatus(page)).toHaveText(second);
    // A short or mostly vertical drag is a scroll, not a turn
    await swipe(-30);
    await expect(pageStatus(page)).toHaveText(second);
  });

  test('the cover follows the map owner’s plan: Economy, Business or First Class', async ({ page }) => {
    // The test user's map is on Business; Sam's on Economy; Fran's on First Class
    for (const [path, cover, label] of [
      ['/maps/map-home/passport', 'REGULAR', 'Business Class'],
      ['/maps/map-sam/passport', 'FREE', 'Economy'],
      ['/maps/map-fran/passport', 'PREMIUM', 'First Class'],
    ]) {
      await openPassport(page, path);
      const front = book(page).locator('[data-cover]');
      await expect(front, path).toHaveAttribute('data-cover', cover);
      await expect(front.getByText(label, { exact: true })).toBeVisible();
    }
  });

  test('a visa page gives the country’s own name beside the English one, where it differs', async ({ page }) => {
    await openPassport(page);
    await pageList(page).selectOption({ label: '6. Netherlands' });
    await expect(book(page).getByRole('heading', { level: 2, name: 'Netherlands' })).toBeVisible();
    const own = book(page).locator('bdi[lang="nl"]');
    await expect(own).toHaveText('Nederland');
    // Portugal calls itself Portugal: nothing beside it
    await pageList(page).selectOption({ label: '9. Portugal' });
    await expect(book(page).getByRole('heading', { level: 2, name: 'Portugal' })).toBeVisible();
    await expect(book(page).locator('bdi[lang]')).toHaveCount(0);
  });

  test('every country has its own name, each in a valid language', () => {
    for (const country of COUNTRIES.filter((c) => c.kind !== 'SPECIAL')) {
      const names = LOCAL_NAMES[country.code];
      expect(names?.length, country.code).toBeGreaterThan(0);
      for (const [lang, name] of names) {
        expect(Intl.getCanonicalLocales(lang), `${country.code} ${lang}`).toEqual([lang]);
        expect(name.trim(), `${country.code} ${lang}`).not.toBe('');
      }
    }
    for (const place of COUNTRIES.filter((c) => c.kind === 'SPECIAL')) expect(LOCAL_NAMES[place.code], place.code).toBeUndefined();
  });

  test('a double-click opens the cover and turns the pages, and the book’s words can’t be selected', async ({ page }) => {
    await openPassport(page);
    const front = book(page).locator('[data-cover]');
    // The pointing hand over the cover and the pages, never the space beside the closed cover (11 Dec 2026, the user's wish)
    const cursorAt = (locator) => locator.evaluate((el) => getComputedStyle(el).cursor);
    expect(await cursorAt(front)).toBe('pointer');
    expect(await cursorAt(front.locator('*').first())).toBe('pointer');
    expect(await cursorAt(page.locator('[data-book-height] > div').last())).toBe('auto');
    await front.dblclick();
    await expect(pageStatus(page)).toHaveText('Page 2 of 23: Charlie and Alex');
    // The double-click highlighted nothing
    expect(await page.evaluate(() => window.getSelection().toString())).toBe('');

    // The open book is a spread on this screen: a double-click on the right-hand page turns
    // on, one on the left-hand page turns back (both away from the pages' controls)
    const doubleClickAt = async (share) => {
      const box = await book(page).getByRole('region').first().boundingBox();
      await page.mouse.dblclick(box.x + box.width * share, box.y + box.height * 0.8);
    };
    expect(await cursorAt(book(page).locator('.passport-board').first())).toBe('pointer');
    expect(await cursorAt(book(page).locator('[data-passport-surname]').first())).toBe('pointer');
    await doubleClickAt(0.75);
    await expect(pageStatus(page)).toHaveText('Page 3 of 23: United Kingdom');
    await doubleClickAt(0.25);
    await expect(pageStatus(page)).toHaveText('Page 2 of 23: Charlie and Alex');
    expect(await page.evaluate(() => window.getSelection().toString())).toBe('');
  });

  test('a stamp’s landmark shows the moments that happened there, and so does its card on the map', async ({ page }) => {
    await openPassport(page);
    await pageList(page).selectOption({ label: '8. France' });
    await expect(book(page).getByRole('heading', { level: 2, name: 'France' })).toBeVisible();
    await expect(book(page).getByText('Moments here')).toBeVisible();
    await expect(book(page).getByRole('listitem').filter({ hasText: 'Got engaged at the Eiffel Tower' })).toHaveText(
      'Eiffel Tower: Got engaged at the Eiffel Tower, 12 Apr 2019',
    );

    // The country ticket's landmarks put the Eiffel Tower first, with its moment
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    const france = page.getByRole('dialog', { name: 'France' });
    const moments = france.getByRole('list', { name: 'Moments at Eiffel Tower' });
    await expect(moments).toContainText('Got engaged at the Eiffel Tower, 12 Apr 2019');
  });
});
