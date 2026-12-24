import fs from 'node:fs';
import { test, expect, MOCK_STORE_KEY, makeJpeg, openMap, openTool, signOut } from './fixtures.js';

// Postcards (26 Nov 2026, the user's wish: "while you're on a trip you can send a post card. With
// a message, selection of images, and a selection of styles. Or upload your own photo. Cool stamps
// and address area. You send them with a share link. They are not part of the map. And people can
// download them so they keep them forever"; docs/API.md "Postcards"). From a place's ticket, an
// editor sends a card by a link of its own, a photo across its front (27 Nov 2026, the user's
// wish): a city's or the wilderness's on every plan, a landmark's or one from your own photo on a
// paid plan (the seeded test user pays for Business). Whoever opens the link sees
// the card, turns it over and downloads both sides. The seed has two: France's (PST2-CRD8-FRNC, to
// Gran) and the Colosseum's (PST2-CRD8-RMEC, to Sam).

const CODE_LINK = /\/postcard\/[2-9A-Z]{4}-[2-9A-Z]{4}-[2-9A-Z]{4}$/;
// The drawing's code holds the little 3D models' list: on the dev server that's about 1,800 small
// modules the first time, so a card can take a while to draw (a built site has them in one file)
const DRAWN = { timeout: 45_000 };

// The maker's parts are folding tickets (22 Dec 2026, the user's pick of the design lab's): photo,
// style, lettering, words, writing, message, one open at a time
async function openPart(maker, id) {
  const part = maker.locator(`[data-postcard-part="${id}"]`);
  if ((await part.getAttribute('data-open')) !== 'true') await part.locator('[data-postcard-part-toggle]').click();
  await expect(part).toHaveAttribute('data-open', 'true');
}
// Which ticket holds a radio card: the style's, or a font's (the front's lettering or the message's hand)
const partOf = (attribute, value) => (attribute === 'style' ? 'style' : ['block', 'serif', 'comic'].includes(value) ? 'lettering' : 'writing');

/** Press one of the maker's radio cards (the radio itself is hidden: its card is what's seen). */
async function choose(maker, attribute, value) {
  await openPart(maker, partOf(attribute, value));
  await maker.locator(`[data-postcard-${attribute}="${value}"]`).click();
  await expect(maker.locator(`[data-postcard-${attribute}="${value}"] input`)).toBeChecked();
}

/** Open one of the front's photo tabs (c a city, w the wilderness, l landmarks, own your photo). */
async function photoTab(maker, value) {
  await openPart(maker, 'photo');
  await maker.locator(`[data-postcard-tab="${value}"]`).click();
  await expect(maker.locator(`[data-postcard-tab="${value}"]`)).toHaveAttribute('aria-pressed', 'true');
}

/** Choose a photo for the front. -> its tile */
async function pickPhoto(maker, slug) {
  await openPart(maker, 'photo');
  const tile = slug ? maker.locator(`[data-postcard-pick="${slug}"]`) : maker.locator('[data-postcard-pick]').first();
  await tile.click();
  await expect(tile).toHaveAttribute('aria-pressed', 'true');
  return tile;
}

/** The card's page has opened, and its card is drawn. */
async function cardOpened(page, title) {
  await expect(page.getByRole('heading', { level: 1, name: title })).toBeVisible();
  await expect(page.locator('[data-postcard-view]')).toHaveAttribute('data-postcard-drawn', 'true', DRAWN);
}

/** A PNG's width and height, from its header. */
const pngSize = (buffer) => ({ signature: buffer.subarray(1, 4).toString('ascii'), width: buffer.readUInt32BE(16), height: buffer.readUInt32BE(20) });

/** Open a place's ticket from the country list, then its "Send a postcard". -> the maker dialog */
async function openMaker(page, country) {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('searchbox', { name: 'Search countries' }).fill(country.toLowerCase());
  await list.getByRole('button', { name: country, exact: true }).click();
  const ticket = page.getByRole('dialog', { name: country });
  await ticket.getByRole('button', { name: 'Send a postcard' }).click();
  const maker = page.getByRole('dialog', { name: `Send a postcard from ${country}` });
  await expect(maker).toBeVisible();
  return maker;
}

/** Send the maker's card with its message and who it's to. -> the card's link */
/** Show the card's back, where its words (the message, to and from) are written; the front's are on the front. */
async function toBack(maker) {
  // The Message ticket holds them; opening it turns the card to its back
  await openPart(maker, 'message');
  if ((await maker.locator('[data-postcard-view]').getAttribute('data-postcard-side')) === 'back') return;
  await maker.getByRole('button', { name: 'Turn it over to see the back' }).click();
  await expect(maker.locator('[data-postcard-view]')).toHaveAttribute('data-postcard-side', 'back');
}

async function sendIt(page, maker, { message, to }) {
  await toBack(maker);
  await maker.getByRole('textbox', { name: 'Your message' }).fill(message);
  if (to) await maker.getByRole('textbox', { name: 'To' }).fill(to);
  await maker.getByRole('button', { name: 'Send the postcard' }).click();
  await expect(maker.getByRole('status').first()).toContainText('Your postcard is ready');
  const link = await maker.locator('[data-postcard-link]').inputValue();
  expect(link).toMatch(CODE_LINK);
  return link;
}

test.describe('Postcards', () => {
  // 17 Dec 2026, the user's report: a small place drawn big from the whole map's outlines is a
  // jagged polygon (Bali in the celebration). A card draws its place's outline only when its
  // pictures can't be fetched (offline, or a network blocking the bucket): then a small place's
  // detailed one, fetched only then.
  test('a small place’s card falls back to its detailed outline when its pictures can’t be fetched', async ({ page }) => {
    const outlines = [];
    page.on('request', (request) => {
      const match = /\/detailShapes\/([A-Z]{2})\.js/.exec(request.url());
      if (match) outlines.push(match[1]);
    });
    const maker = await openMaker(page, 'Ireland');
    await expect(maker.locator('[data-postcard-drawn="true"]')).toBeVisible(DRAWN);
    // Its photo and stamp drawn: no outline fetched
    expect(outlines).not.toContain('IE');

    // Every picture refused: the card is still drawn, with Ireland's detailed outline
    await page.route(/\/local-media\/|\/landmarkModels\/.+\.webp/, (route) => route.abort());
    // Another photo for the front, so it's drawn again: a landmark's (the test user pays for Business)
    await photoTab(maker, 'l');
    await pickPhoto(maker, 'bru-na-boinne');
    await expect(maker.locator('[data-postcard-drawn="true"]')).toBeVisible(DRAWN);
    await expect.poll(() => outlines.includes('IE')).toBe(true);
  });

  test('an editor sends a country’s card from its ticket, and whoever has the link turns it over and keeps it', { tag: '@phone' }, async ({ page }) => {
    const maker = await openMaker(page, 'France');
    // One of its city photos to start with, and a preview of it, drawn
    await expect(maker.locator('[data-postcard-tab="c"]')).toHaveAttribute('aria-pressed', 'true');
    await expect(maker.locator('[data-postcard-pick]').first()).toHaveAttribute('aria-pressed', 'true');
    await expect(maker.locator('[data-postcard-drawn="true"]')).toBeVisible(DRAWN);
    // ...or the wilderness's
    await photoTab(maker, 'w');
    await pickPhoto(maker);
    await expect(maker.locator('[data-postcard-drawn="true"]')).toBeVisible(DRAWN);
    await choose(maker, 'style', 'airmail');
    // The big letters' font and the message's hand, each redrawing the preview
    await choose(maker, 'font', 'serif');
    await choose(maker, 'font', 'typed');
    // Each ticket says what's chosen
    await expect(maker.locator('[data-postcard-part="style"] [data-postcard-part-summary]')).toHaveText('Airmail');
    await expect(maker.locator('[data-postcard-part="writing"] [data-postcard-part-summary]')).toHaveText('Typed');
    // The words on the front: a preset, then one row changed, in their ticket, which turns the
    // card back to its front (choosing the handwriting turned it to its back)
    await openPart(maker, 'words');
    await expect(maker.locator('[data-postcard-view]')).toHaveAttribute('data-postcard-side', 'front');
    await maker.locator('[data-postcard-preset="hello"]').click();
    await expect(maker.locator('[data-postcard-front-line="0"]')).toHaveValue('Hello from');
    await maker.locator('[data-postcard-front-line="2"]').fill('Café time');
    await expect(maker.locator('[data-postcard-drawn="true"]')).toBeVisible(DRAWN);
    // One ticket open at a time: the Message ticket folds the front's words away
    await expect(maker.getByRole('textbox', { name: 'Your message' })).toBeHidden();
    await toBack(maker);
    await expect(maker.locator('[data-postcard-front-line="0"]')).toBeHidden();
    await maker.getByRole('textbox', { name: 'Your message' }).fill('Bonjour!');
    await expect(maker.getByText('8 of 400 characters')).toBeVisible();
    await expect(maker.locator('[data-postcard-part="message"] [data-postcard-part-summary]')).toHaveText('Bonjour!');
    await maker.getByRole('button', { name: 'Turn it over to see the front' }).click();
    await expect(maker.locator('[data-postcard-view]')).toHaveAttribute('data-postcard-side', 'front');

    const link = await sendIt(page, maker, { message: 'Bonjour from Paris!\nThe croissants are as good as you said.', to: 'Gran' });
    await expect(maker.getByRole('link', { name: 'Open your postcard to Gran (opens in a new tab)' })).toHaveAttribute('target', '_blank');
    await expect(maker.getByText('It isn’t part of your map.', { exact: false })).toBeVisible();
    await maker.getByRole('button', { name: 'Done' }).click();
    await expect(maker).toBeHidden();

    // Someone with the link, not signed in
    await signOut(page);
    await page.goto(new URL(link).pathname);
    await cardOpened(page, 'A postcard from France');
    await expect(page.getByText(/^To Gran · from Charlie · /)).toBeVisible();
    const view = page.locator('[data-postcard-view]');
    await expect(page.getByRole('img', { name: /Hello from France Café time/ })).toBeVisible();
    await page.getByRole('button', { name: 'Turn it over to see the back' }).click();
    await expect(view).toHaveAttribute('data-postcard-side', 'back');
    await expect(page.getByRole('img', { name: /The message: “Bonjour from Paris!/ })).toBeVisible();

    // Both sides download as the pictures they are: 1200 × 800 PNGs
    for (const side of ['front', 'back']) {
      const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('link', { name: `Download the ${side}` }).click()]);
      expect(download.suggestedFilename()).toBe(`a-postcard-from-france-${side}.png`);
      expect(pngSize(fs.readFileSync(await download.path()))).toEqual({ signature: 'PNG', width: 1200, height: 800 });
    }
    await expect(page.getByRole('link', { name: 'Make your own travel map, free' })).toBeVisible();
  });

  // 24 Dec 2026: the share cards' tickets as postcard styles, with their own lettering
  test('a card in a ticket style is sent, drawn on its ticket, and opens for whoever has the link', async ({ page }) => {
    const maker = await openMaker(page, 'France');
    await expect(maker.locator('[data-postcard-drawn="true"]')).toBeVisible(DRAWN);
    await expect(maker.locator('[data-postcard-part="lettering"]')).toHaveCount(1);
    await choose(maker, 'style', 'ticket-admit');
    await expect(maker.locator('[data-postcard-part="style"] [data-postcard-part-summary]')).toHaveText('Admit one');
    // The ticket's lettering is its own: no Lettering ticket for it
    await expect(maker.locator('[data-postcard-part="lettering"]')).toHaveCount(0);
    await expect(maker.locator('[data-postcard-drawn="true"]')).toBeVisible(DRAWN);
    const link = await sendIt(page, maker, { message: 'Bonjour from Paris!', to: 'Gran' });
    await maker.getByRole('button', { name: 'Done' }).click();
    await signOut(page);
    await page.goto(new URL(link).pathname);
    await cardOpened(page, 'A postcard from France');
    await page.getByRole('button', { name: 'Turn it over to see the back' }).click();
    await expect(page.getByRole('img', { name: /The message: “Bonjour from Paris!/ })).toBeVisible();
  });

  test('a postcard is offered only from a place visited or lived in', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('germany');
    await list.getByRole('button', { name: 'Germany', exact: true }).click();
    const ticket = page.getByRole('dialog', { name: 'Germany' });
    const send = ticket.getByRole('button', { name: 'Send a postcard' });
    const status = ticket.getByRole('combobox', { name: 'Been there?' });
    await expect(status).toHaveValue('');
    await expect(send).toHaveCount(0);
    await status.selectOption('Want to go');
    await expect(send).toHaveCount(0);
    await status.selectOption('Visited');
    await expect(send).toBeVisible();
    await status.selectOption('Lived there');
    await expect(send).toBeVisible();
  });

  test('on a paid plan, a landmark’s card and one from your own photo', async ({ page }) => {
    let maker = await openMaker(page, 'France');
    await photoTab(maker, 'l');
    await pickPhoto(maker, 'eiffel-tower');
    let link = await sendIt(page, maker, { message: 'We went up to the very top.', to: 'Sam' });
    await page.goto(new URL(link).pathname);
    await cardOpened(page, 'A postcard from Eiffel Tower');

    // One of the place's photos on the map
    maker = await openMaker(page, 'France');
    await photoTab(maker, 'own');
    await maker.locator('[data-postcard-photo="photo-eiffel"]').click();
    await expect(maker.locator('[data-postcard-own-photo]')).toBeVisible();
    await expect(maker.locator('[data-postcard-photo="photo-eiffel"]')).toHaveAttribute('aria-pressed', 'true');
    link = await sendIt(page, maker, { message: 'Our photo from the river.' });
    await maker.getByRole('button', { name: 'Send another' }).click();

    // ...or one from the device
    await photoTab(maker, 'own');
    await maker.locator('[data-postcard-file]').setInputFiles(await makeJpeg(page, { name: 'holiday.jpg' }));
    await expect(maker.locator('[data-postcard-own-photo]')).toBeVisible();
    await sendIt(page, maker, { message: 'One from my phone.' });

    // The card shows the photo (this session still has the upload)
    await page.goto(new URL(link).pathname);
    await cardOpened(page, 'A postcard from France');
  });

  test('one of the map’s photos is fetched afresh for the card, never the browser’s cached copy', async ({ page }) => {
    // 27 Nov 2026, the live test: a photo the slideshow had shown failed with "Failed to fetch",
    // as the browser handed the card's CORS fetch the copy an <img> had cached without CORS. A
    // fetch that skips the cache carries Cache-Control: no-cache (the Fetch standard's no-store).
    const maker = await openMaker(page, 'France');
    await photoTab(maker, 'own');
    const tile = maker.locator('[data-postcard-photo="photo-eiffel"]');
    const fetched = page.waitForRequest((request) => request.resourceType() === 'fetch' && /\/seed-photos\/[^/]+\/display\.webp$/.test(new URL(request.url()).pathname));
    await tile.click();
    expect((await (await fetched).allHeaders())['cache-control']).toBe('no-cache');
    await expect(maker.locator('[data-postcard-own-photo]')).toBeVisible();
    await expect(tile).toHaveAttribute('aria-pressed', 'true');
  });

  test('on Economy, a landmark’s photo and your own are locked, saying which plans have them, and a city’s or the wilderness’s free', async ({ page }) => {
    // The store is saved once mock mode has started on a page
    await openMap(page);
    await page.evaluate((key) => {
      const db = JSON.parse(localStorage.getItem(key));
      db.subscriptions = db.subscriptions.filter((s) => s.userId !== 'mock-user');
      localStorage.setItem(key, JSON.stringify(db));
    }, MOCK_STORE_KEY);
    const maker = await openMaker(page, 'France');
    const note = maker.getByText('Postcards of landmarks and of your own photos come with Business and First Class.');
    await expect(note).toHaveCount(0);
    // A locked tab opens the upgrade dialog (7 Dec 2026), as the sender's own plan's limit
    const upgrade = page.getByRole('dialog', { name: 'Landmark and photo fronts are part of Business' });
    await photoTab(maker, 'l');
    await expect(upgrade.locator('[data-upgrade-plan]')).toHaveCount(2);
    await expect(upgrade.getByRole('button', { name: 'Try Business free' })).toBeVisible();
    await upgrade.getByRole('button', { name: 'Not now' }).click();
    await expect(upgrade).toBeHidden();
    await expect(maker.locator('[data-postcard-pick="eiffel-tower"]')).toBeDisabled();
    await expect(note).toBeVisible();
    await expect(maker.getByRole('button', { name: 'See how to send them' })).toBeVisible();
    await photoTab(maker, 'own');
    await upgrade.getByRole('button', { name: 'Not now' }).click();
    await expect(upgrade).toBeHidden();
    await expect(maker.locator('[data-postcard-file]')).toHaveCount(0);
    await expect(note).toBeVisible();
    // A city's and the wilderness's photos are still free
    await photoTab(maker, 'w');
    await pickPhoto(maker);
    await sendIt(page, maker, { message: 'Free postcards for everyone.' });
  });

  test('the account page lists the cards sent, gives one a new link and deletes one, each asked first', async ({ page }) => {
    await page.goto('/account');
    await expect(page.getByRole('heading', { name: 'Postcards you sent' })).toBeVisible();
    const rome = page.locator('[data-postcard-row="postcard-rome"]');
    const france = page.locator('[data-postcard-row="postcard-france"]');
    // Newest first
    await expect(page.locator('[data-postcard-row]').first()).toHaveAttribute('data-postcard-row', 'postcard-rome');
    await expect(rome).toContainText('A postcard from Colosseum');
    await expect(rome).toContainText('To Sam');
    await expect(france.getByRole('textbox', { name: 'Link to your postcard to Gran' })).toHaveValue(/\/postcard\/PST2-CRD8-FRNC$/);
    // Copied from an icon inside the field at its right, Share and Open it the only buttons
    // (20 Dec 2026, the user's wish: "the buttons dont fit")
    const franceLink = france.getByRole('textbox', { name: 'Link to your postcard to Gran' });
    const copyIcon = france.getByRole('button', { name: 'Copy the link to your postcard to Gran' });
    const fieldBox = await franceLink.boundingBox();
    const iconBox = await copyIcon.boundingBox();
    expect(iconBox.x).toBeGreaterThan(fieldBox.x + fieldBox.width / 2);
    expect(iconBox.x + iconBox.width).toBeLessThanOrEqual(fieldBox.x + fieldBox.width);
    expect(iconBox.y).toBeGreaterThanOrEqual(fieldBox.y);
    expect(iconBox.y + iconBox.height).toBeLessThanOrEqual(fieldBox.y + fieldBox.height);
    await expect(france.locator('[data-share-link-actions]').getByRole('button')).toHaveText(['Share']);
    await expect(france.locator('[data-share-link-actions]').getByRole('link')).toHaveText(['Open it']);
    await copyIcon.click();
    await expect(france.getByText('Copied: paste it to whoever the card is for.')).toBeVisible();
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(await franceLink.inputValue());

    await france.getByRole('button', { name: 'New link for your postcard to Gran' }).click();
    await france.getByRole('button', { name: 'Make a new link' }).click();
    await expect(france.getByRole('status')).toHaveText('A new link is ready. The old one no longer works.');
    await expect(france.getByRole('textbox', { name: 'Link to your postcard to Gran' })).not.toHaveValue(/PST2-CRD8-FRNC$/);

    await rome.getByRole('button', { name: 'Delete your postcard to Sam' }).click();
    await expect(rome.getByText('Anyone who downloaded it keeps their copy.', { exact: false })).toBeVisible();
    await rome.getByRole('button', { name: 'Delete it' }).click();
    await expect(rome).toHaveCount(0);

    // Both old links find nothing now
    for (const code of ['PST2-CRD8-FRNC', 'PST2-CRD8-RMEC']) {
      await page.goto(`/postcard/${code}`);
      await expect(page.getByRole('alert')).toHaveText('This postcard isn’t there any more. Ask whoever sent it for a new link.');
    }
  });

  test('a seeded card opens for anyone, no sign-in, with nothing of the map', { tag: '@phone' }, async ({ page }) => {
    await signOut(page);
    await page.goto('/postcard/pst2crd8frnc');
    await cardOpened(page, 'A postcard from France');
    await expect(page.getByText("Charlie & Alex's travels")).toHaveCount(0);
    await page.getByRole('button', { name: 'Turn it over to see the back' }).click();
    await expect(page.getByRole('img', { name: /The message: “Bonjour Gran!/ })).toBeVisible();
  });
});
