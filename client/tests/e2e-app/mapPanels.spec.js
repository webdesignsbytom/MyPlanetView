import { test, expect, HOME_MAP, HOME_SHARE_CODE, MOCK_STORE_KEY, goInApp, openMap, openTool, openTrips, pressTool, sharedMapReady, signOut } from './fixtures.js';

// France's ticket, from the country list
async function openFrance(page) {
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
  await list.getByRole('button', { name: 'France', exact: true }).click();
  const france = page.getByRole('dialog', { name: 'France', exact: true });
  await expect(france).toBeVisible();
  return france;
}

// The map's panels (22 Nov 2026, the user's wishes): a tool from the toolbar closes whatever is
// open, every panel opens over the dimmed map,
// a press on which closes it, and the panels are 10% wider than they were (26 and 34rem).

const scrim = (page) => page.locator('[data-map-scrim]');

test('a tool from the toolbar closes the open panel, sharing included; the album’s slideshow plays over it', async ({ page }) => {
  await openMap(page);
  // "Play my world" is the album's own button (24 Nov 2026): the album is still there after
  const album = await openTool(page, 'Photo album', 'Photo album');
  await album.getByRole('button', { name: 'Play my world', exact: true }).click();
  const show = page.getByRole('dialog', { name: `Slideshow: ${HOME_MAP}` });
  await expect(show).toBeVisible();
  await show.getByRole('button', { name: /^Close/ }).first().click();
  await expect(show).toBeHidden();
  await expect(album).toBeVisible();
  await pressTool(page, 'Travel statistics');
  await expect(album).toBeHidden();

  const settings = await openTool(page, 'Map settings', 'Settings');
  await pressTool(page, 'Share this map');
  await expect(page.getByRole('dialog', { name: `Share ${HOME_MAP}` })).toBeVisible();
  await expect(settings).toBeHidden();
});

test('a panel opens over the dimmed map, which closes it when pressed', async ({ page }) => {
  await openMap(page);
  await expect(scrim(page)).toHaveCount(0);
  const settings = await openTool(page, 'Map settings', 'Settings');
  await expect(scrim(page)).toBeVisible();
  // Settings 68rem (18 Dec 2026, the user's redesign), or the room there is: the 1280-pixel
  // screen less the toolbar's room either side, 1088; the rest 28.5rem (16px each)
  expect(Math.round((await settings.boundingBox()).width)).toBe(Math.min(1088, page.viewportSize().width - 192));

  // The toolbar stays above it, so another tool is one press away
  const switcher = await openTool(page, 'Your maps', 'Your maps');
  await expect(settings).toBeHidden();
  expect(Math.round((await switcher.boundingBox()).width)).toBe(456);

  // A press on the dimmed map, beside the panel, closes it
  const box = await switcher.boundingBox();
  await page.mouse.click(Math.max(10, box.x - 60), box.y + box.height / 2);
  await expect(switcher).toBeHidden();
  await expect(scrim(page)).toHaveCount(0);
});

// A country's ticket (23 Nov 2026, the user's wish: on a phone a long name ran under the map
// button and the close stamp): on phones and tablets they share the continent's row, above the
// name, which has the ticket's whole width and is a size smaller there; from 1024px wide they
// stand beside the name as before
test('a country ticket’s buttons share the continent’s row on a phone, and stand beside the name on a wide screen', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'Philippines', exact: true }).click();
  const ticket = page.getByRole('dialog', { name: 'Philippines' });
  const name = ticket.getByRole('heading', { name: 'Philippines' });
  const mapButton = ticket.getByRole('button', { name: 'Open Philippines on its own map' });
  const close = ticket.getByRole('button', { name: 'Close Philippines' });
  await expect(mapButton).toBeVisible();
  const [nameBox, continentBox, mapBox, closeBox] = await Promise.all(
    [name, ticket.getByText('Asia', { exact: true }), mapButton, close].map((item) => item.boundingBox()),
  );
  const middle = (box) => box.y + box.height / 2;
  if (page.viewportSize().width < 1024) {
    for (const box of [mapBox, closeBox]) {
      expect(Math.abs(middle(box) - middle(continentBox))).toBeLessThan(4);
      expect(middle(box)).toBeLessThan(nameBox.y);
    }
    expect(nameBox.x + nameBox.width).toBeGreaterThan(mapBox.x);
    await expect(name).toHaveCSS('font-size', '24px');
    // The close stamp at the row's size (28px, a little more for its tilt)
    expect(closeBox.height).toBeLessThan(36);
  } else {
    expect(mapBox.x).toBeGreaterThanOrEqual(nameBox.x + nameBox.width);
    expect(middle(mapBox)).toBeGreaterThan(nameBox.y);
    expect(middle(mapBox)).toBeLessThan(nameBox.y + nameBox.height);
    await expect(name).toHaveCSS('font-size', '36px');
  }

  // "Open country" in the close stamp's look (8 Dec 2026, the user's wish): the same fill, double
  // ring and ink, as tall as the stamp (28px on a phone, 40px on a laptop; the stamp's own box is
  // bigger by its tilt), and on a phone a round stamp of its own with the icon alone
  const look = (item) =>
    item.evaluate((el) => {
      const s = getComputedStyle(el);
      return [s.backgroundColor, s.borderTopStyle, s.borderTopWidth, s.borderTopColor, s.color, s.boxShadow];
    });
  expect(await look(mapButton)).toEqual(await look(close));
  expect(mapBox.height).toBeCloseTo(page.viewportSize().width < 1024 ? 28 : 40, 0);
  if (page.viewportSize().width < 768) expect(mapBox.width).toBeCloseTo(mapBox.height, 0);
});

// A country's buttons (23 Nov 2026, the user's wish: five in one row barely fit): the slideshow,
// adding photos and planning a trip above its photos, side by side on a wide screen; "Print or
// download" and the Travel Desk under them
// 15 Dec 2026, the user's wishes: the slideshow, adding photos (a round camera), planning a trip
// and the note's pen in a row at the top of the ticket (its trip albums under it until 19 Dec
// 2026, now above the album), the note's box
// opened by the pen; then a round landmark button down to the landmarks
test('a country ticket’s slideshow, add photos, plan a trip, note pen and landmarks button sit in a row at its top', async ({ page }) => {
  await openMap(page);
  const france = await openFrance(page);
  const firstPhoto = france.getByRole('region', { name: 'Album' }).locator('ul > li').first();
  await expect(firstPhoto).toBeVisible();
  const top = ['Play slideshow', 'Add photos', 'Plan a trip', 'Notes', 'Go to the landmarks'].map((name) => france.getByRole('button', { name, exact: true }));
  const below = [france.getByRole('button', { name: 'Print or download' }), france.getByRole('button', { name: /Travel Desk/ })];
  const albums = await france.getByRole('group', { name: 'France: photos by trip' }).boundingBox();
  const moments = await france.getByRole('heading', { name: 'Moments' }).boundingBox();
  const albumHeading = await france.getByRole('heading', { name: 'Album' }).boundingBox();
  const photoBox = await firstPhoto.boundingBox();
  const topBoxes = await Promise.all(top.map((button) => button.boundingBox()));
  const belowBoxes = await Promise.all(below.map((button) => button.boundingBox()));
  for (const box of topBoxes) expect(box.y + box.height).toBeLessThanOrEqual(moments.y);
  // The trip albums inside the album they choose for, under its heading and above its photos (19
  // Dec 2026, the user's wishes: they were under this row, above the moments)
  expect(albums.y).toBeGreaterThan(moments.y + moments.height);
  expect(albums.y).toBeGreaterThanOrEqual(albumHeading.y + albumHeading.height);
  expect(albums.y + albums.height).toBeLessThanOrEqual(photoBox.y);
  for (const box of belowBoxes) expect(box.y).toBeGreaterThanOrEqual(photoBox.y + photoBox.height);
  // One row of five, the round ones as wide as they're tall; and one row under the photos
  const middle = (box) => box.y + box.height / 2;
  for (const box of topBoxes) expect(Math.abs(middle(box) - middle(topBoxes[0]))).toBeLessThan(2);
  for (const box of [topBoxes[1], topBoxes[3], topBoxes[4]]) expect(Math.abs(box.width - box.height)).toBeLessThan(1);
  expect(Math.abs(belowBoxes[1].y - belowBoxes[0].y)).toBeLessThan(2);
  // The pen opens the note's box, ready to write in
  await expect(france.getByRole('textbox', { name: 'Notes' })).toHaveCount(0);
  await top[3].click();
  await expect(france.getByRole('textbox', { name: 'Notes' })).toBeFocused();
  await expect(top[3]).toHaveAttribute('aria-expanded', 'true');
});

// 16 Dec 2026, the user's wish: in a country's ticket only the landmarks are prints in a frame;
// the album's and the moments' photos are the photos alone, edge to edge
test('a country ticket’s album and moments show their photos with no frame, its landmarks keep theirs', async ({ page }) => {
  await openMap(page);
  const france = await openFrance(page);
  const border = (item) => item.evaluate((el) => getComputedStyle(el).borderTopWidth);
  const albumPhoto = france.getByRole('region', { name: 'Album' }).getByRole('button', { name: /^Open / }).first();
  await expect(albumPhoto).toBeVisible();
  expect(await border(albumPhoto)).toBe('0px');
  const momentPhoto = france.getByRole('list', { name: 'Photos of Got engaged at the Eiffel Tower' }).getByRole('button').first();
  await momentPhoto.scrollIntoViewIfNeeded();
  expect(await border(momentPhoto)).toBe('0px');
  // The photo fills its tile: no cream round it
  const [tile, picture] = await Promise.all([albumPhoto.boundingBox(), albumPhoto.locator('img').boundingBox()]);
  expect(Math.abs(tile.width - picture.width)).toBeLessThan(1);
  const landmark = france.locator('[data-landmark-open]').first().locator('div').first();
  await landmark.scrollIntoViewIfNeeded();
  expect(await border(landmark)).toBe('4px');
});

// 18 Dec 2026, the user's wish: half the usual gap (8px) between "Been there?" and "First went" and
// their boxes, these two only
test('a country ticket’s “Been there?” and “First went” sit half the usual gap above their boxes', async ({ page }) => {
  await openMap(page);
  const france = await openFrance(page);
  for (const name of [/^Been there\?$/, /^First went$/]) {
    const label = france.locator('label').filter({ hasText: name });
    await expect(label).toBeVisible();
    const gap = await label.evaluate((el) => el.nextElementSibling.getBoundingClientRect().top - el.getBoundingClientRect().bottom);
    expect(Math.abs(gap - 4)).toBeLessThan(1);
  }
});

// 19 Dec 2026, the user's wish: "Print or download", "Make a slideshow", "Send a postcard" and the
// Travel Desk a size smaller than the map's buttons (15px, not 17px), on every screen. Then, the
// same day, on a phone every map panel's button a size smaller ("drop any 17 to 15 and any 15 to
// 13.5"): there "Play slideshow" is as small as the row, the navy buttons' lettering 13.5px
test('a country ticket’s row of four buttons has lettering a size smaller, and on a phone so has every button', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const france = await openFrance(page);
  const size = (button) => button.evaluate((el) => parseFloat(getComputedStyle(el).fontSize));
  const usual = await size(france.getByRole('button', { name: 'Play slideshow', exact: true }));
  const onPhone = page.viewportSize().width < 768;
  expect(usual).toBeCloseTo(onPhone ? 13.5 : 15.3, 1);
  const row = france.locator('[data-ticket-more-buttons]');
  const names = ['Print or download', 'Make a slideshow', 'Send a postcard', /Travel Desk/];
  for (const name of names) {
    const button = row.getByRole('button', { name });
    await expect(button).toBeVisible();
    expect(await size(button)).toBeCloseTo(13.5, 1);
    // 25 Dec 2026, the user's wish: the row's lines a little closer, 18px
    expect(await button.evaluate((el) => parseFloat(getComputedStyle(el).lineHeight))).toBeCloseTo(18, 1);
  }
});

// 25 Dec 2026, the user's wish: a country's ticket 5% wider (58.8rem) where the screen has room
test('a country ticket is 58.8rem wide on a wide screen', async ({ page }) => {
  await page.setViewportSize({ width: 1600, height: 900 });
  await openMap(page);
  const france = await openFrance(page);
  const width = await france.evaluate((el) => el.closest('section').getBoundingClientRect().width);
  expect(width).toBeCloseTo(58.8 * 16, 0);
});

// 19 Dec 2026, the user's wish: the lighter paper of the phone's header at every size
test('a country ticket’s header is on the lighter paper at every size', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const france = await openFrance(page);
  const header = france.locator('header').first();
  await expect(header.getByRole('heading', { name: 'France' })).toBeVisible();
  const look = await header.evaluate((el) => {
    const style = getComputedStyle(el);
    return { image: style.backgroundImage, colour: style.backgroundColor };
  });
  expect(look.image).toContain('radial-gradient');
  expect(look.colour).not.toBe('rgba(0, 0, 0, 0)');
});

// 19 Dec 2026, the user's wish: "All the menu panels that open need this" (Your maps, sharing, the
// timeline and the rest had their titles on the card's navy)
test('every panel’s and dialog’s title is on the same lighter paper as a country ticket’s header', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const lookOf = (strip) =>
    strip.evaluate((el) => {
      const style = getComputedStyle(el);
      return { image: style.backgroundImage, colour: style.backgroundColor };
    });
  const france = await openFrance(page);
  const ticket = await lookOf(france.locator('header').first());
  expect(ticket.image).toContain('radial-gradient');

  // The country list's header (it stayed on the navy)
  const list = await openTool(page, 'Country list', 'Countries');
  expect(await lookOf(list.locator('header').first())).toEqual(ticket);

  // The panels' title strips, the gold rule under each
  for (const [tool, title] of [
    ['Timeline', 'Timeline'],
    ['Your maps', 'Your maps'],
    ['Map settings', 'Settings'],
  ]) {
    const panel = await openTool(page, tool, title);
    const strip = panel.locator('[data-panel-header-strip]');
    await expect(strip.getByRole('heading', { name: title, exact: true })).toBeVisible();
    expect(await lookOf(strip)).toEqual(ticket);
    expect(await strip.evaluate((el) => el.nextElementSibling.classList.contains('atlas-rule'))).toBe(true);
  }

  // A dialog's (the share dialog's)
  await pressTool(page, 'Share this map');
  await expect(page.locator('[data-share-loading]')).toHaveCount(0, { timeout: 20_000 });
  const share = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
  const shareStrip = share.locator('[data-panel-header-strip]');
  await expect(shareStrip).toBeVisible();
  expect(await lookOf(shareStrip)).toEqual(ticket);
});

// 19 Dec 2026, the user's design: "move most of the stuff from the left hand col into the top
// part". On a phone held upright the ticket has no stub: the poster (a little bigger, the user's
// wish) beside the name, the round stamp and first visit under it, the guide among the round
// buttons; and "Been there?" and "First went" share a row
test('on a phone a country ticket has its poster, stamp and first visit at the top', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const france = await openFrance(page);
  if (page.viewportSize().width >= 768) {
    await expect(france.locator('aside')).toHaveCount(1);
    await expect(france.locator('[data-ticket-header-poster]')).toHaveCount(0);
    return;
  }
  await expect(france.locator('aside')).toHaveCount(0);
  const header = france.locator('header[data-ticket-header-poster]');
  const poster = header.locator('[data-ticket-poster]');
  const stamp = header.locator('[data-ticket-stamp]');
  await expect(stamp).toHaveText('Visited');
  await expect(header.locator('[data-ticket-status]')).toContainText('First went');
  const [posterBox, nameBox, stampBox] = await Promise.all([poster, france.getByRole('heading', { name: 'France' }), stamp].map((item) => item.boundingBox()));
  expect(posterBox.width).toBeCloseTo(88, 0);
  expect(nameBox.x).toBeGreaterThan(posterBox.x + posterBox.width);
  expect(stampBox.x).toBeGreaterThan(posterBox.x + posterBox.width);
  expect(stampBox.y).toBeGreaterThan(nameBox.y + nameBox.height);
  // A round stamp (its box squared by the tilt), small enough that the header is no taller than
  // the poster beside it (the user's wish: "so the container doesnt stretch so much")
  expect(Math.abs(stampBox.width - stampBox.height)).toBeLessThan(1);
  // (the ring itself, not its tilted box: a turned circle is no bigger)
  const ring = await stamp.evaluate((el) => el.offsetHeight);
  const headerBox = await header.boundingBox();
  expect(stampBox.y + stampBox.height / 2 + ring / 2).toBeLessThanOrEqual(posterBox.y + posterBox.height + 2);
  expect(headerBox.height).toBeLessThan(posterBox.height + 40);

  const [statusBox, dateBox] = await Promise.all([france.getByRole('combobox', { name: 'Been there?' }), france.getByLabel('First went')].map((item) => item.boundingBox()));
  expect(Math.abs(statusBox.y - dateBox.y)).toBeLessThan(2);
  expect(dateBox.x).toBeGreaterThan(statusBox.x + statusBox.width);

  const guide = france.locator('[data-ticket-buttons] a[data-country-guide]');
  await expect(guide).toHaveAttribute('href', '/travel/europe/france');
  await expect(guide).toHaveAccessibleName('Country guide');
});

// 21 Dec 2026, the user's wish: on a shared map a ticket has fewer buttons, so on a phone too the
// slideshow, the landmarks and the guide (a phone held upright's) share one row
test('on a shared map a country ticket’s slideshow and round buttons share one row', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  await page.evaluate((key) => {
    const db = JSON.parse(localStorage.getItem(key));
    db.maps.find((m) => m.id === 'map-home').linkAccess = 'ANYONE_WITH_LINK';
    localStorage.setItem(key, JSON.stringify(db));
  }, MOCK_STORE_KEY);
  await signOut(page);
  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'France', exact: true }).click();
  const france = page.getByRole('dialog', { name: 'France' });
  const row = france.locator('[data-ticket-buttons]');
  const play = row.getByRole('button', { name: 'Play slideshow' });
  const landmarks = row.getByRole('button', { name: 'Go to the landmarks' });
  await expect(play).toBeVisible();
  const [playBox, landmarksBox] = await Promise.all([play.boundingBox(), landmarks.boundingBox()]);
  expect(Math.abs(playBox.y + playBox.height / 2 - (landmarksBox.y + landmarksBox.height / 2))).toBeLessThan(2);
  expect(landmarksBox.x).toBeGreaterThan(playBox.x + playBox.width);
  if (page.viewportSize().width < 768) {
    const guideBox = await row.locator('a[data-country-guide]').boundingBox();
    expect(Math.abs(guideBox.y - landmarksBox.y)).toBeLessThan(2);
    expect(guideBox.x).toBeGreaterThan(landmarksBox.x + landmarksBox.width);
  }
  // Life's One Shots: what's been seen alone, so nothing in France, where nothing has (21 Dec
  // 2026, the user's wish: "still to see" is no visitor's)
  await expect(france.locator('[data-landmark-open]').first()).toBeVisible();
  await expect(france.locator('[data-one-shots-here]')).toHaveCount(0);
  await expect(france).not.toContainText('Still to see');

  // The statistics have no unplaced photos for a visitor (21 Dec 2026, the user's wish)
  await page.keyboard.press('Escape');
  await expect(france).toHaveCount(0);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await expect(stats.getByRole('button', { name: 'Badges & Goals' })).toBeVisible();
  await expect(stats.getByRole('button', { name: /^Unplaced/ })).toHaveCount(0);
});

// 19 Dec 2026, the user's wish: a moment's photos "edge to edge", not starting right of its stamp
test('a moment’s photos run the card’s whole width, from under its stamp', async ({ page }) => {
  await openMap(page);
  const france = await openFrance(page);
  const photos = france.getByRole('list', { name: 'Photos of Got engaged at the Eiffel Tower' });
  await photos.scrollIntoViewIfNeeded();
  await expect(photos.locator('li').first()).toBeVisible();
  // Against the card's inside edges (the stamp's own box is a little wider for its shadow and ring)
  const edges = await photos.evaluate((ul) => {
    const card = ul.closest('article');
    const box = card.getBoundingClientRect();
    const style = getComputedStyle(card);
    const words = card.firstElementChild.nextElementSibling.getBoundingClientRect();
    const list = ul.getBoundingClientRect();
    return {
      insideLeft: box.left + card.clientLeft + parseFloat(style.paddingLeft),
      insideRight: box.right - card.clientLeft - parseFloat(style.paddingRight),
      wordsLeft: words.left,
      wordsBottom: words.bottom,
      left: list.left,
      right: list.right,
      top: list.top,
    };
  });
  expect(Math.abs(edges.left - edges.insideLeft)).toBeLessThan(1);
  expect(Math.abs(edges.right - edges.insideRight)).toBeLessThan(1);
  expect(edges.left).toBeLessThan(edges.wordsLeft - 20);
  expect(edges.top).toBeGreaterThanOrEqual(edges.wordsBottom);
});

// 18 Dec 2026, the user's wish: no gap between a country ticket's photos, across or down
test('a country ticket’s album and moments set their photos edge to edge, with no gaps', async ({ page }) => {
  await openMap(page);
  const france = await openFrance(page);
  // Each tile against the one before it: on its row, touching its left edge; else starting a new
  // row right under the row before
  const gaps = (list) =>
    list.evaluate((ul) => {
      const boxes = [...ul.children].map((li) => li.getBoundingClientRect());
      const across = [];
      const down = [];
      boxes.slice(1).forEach((box, i) => {
        const before = boxes[i];
        if (Math.abs(box.top - before.top) < 1) across.push(box.left - before.right);
        else down.push(box.top - before.bottom);
      });
      return { count: boxes.length, across, down, gridGap: [getComputedStyle(ul).columnGap, getComputedStyle(ul).rowGap] };
    });

  const album = france.getByRole('region', { name: 'Album' }).locator('ul').first();
  await expect(album.getByRole('button', { name: /^Open / }).first()).toBeVisible();
  const albumGaps = await gaps(album);
  expect(albumGaps.count).toBeGreaterThan(1);
  expect(albumGaps.gridGap).toEqual(['0px', '0px']);
  for (const gap of [...albumGaps.across, ...albumGaps.down]) expect(Math.abs(gap)).toBeLessThan(1);

  const moment = france.getByRole('list', { name: 'Photos of Got engaged at the Eiffel Tower' });
  await moment.scrollIntoViewIfNeeded();
  // The demo moments have a photo each, so its grid is checked to leave none
  const momentGaps = await gaps(moment);
  expect(momentGaps.count).toBeGreaterThan(0);
  expect(momentGaps.gridGap).toEqual(['0px', '0px']);
  for (const gap of [...momentGaps.across, ...momentGaps.down]) expect(Math.abs(gap)).toBeLessThan(1);
});

// 15 Dec 2026, the user's wishes: the landmark button goes down to the landmarks; the photos are
// the "Album", folding away as the moments do; "Add a moment" a round blue plus by its heading
test('a country ticket’s landmark button, its album’s fold and its round “Add a moment”', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const france = await openFrance(page);
  const landmarks = france.getByRole('heading', { name: /^Landmarks \(\d+\)$/ });
  await expect(landmarks).not.toBeInViewport();
  await france.getByRole('button', { name: 'Go to the landmarks' }).click();
  await expect(landmarks).toBeFocused();
  await expect(landmarks).toBeInViewport();
  // The focus put there by the button draws no ring
  expect(await landmarks.evaluate((el) => getComputedStyle(el).outlineStyle)).toBe('none');

  const album = france.getByRole('button', { name: 'Album', exact: true });
  const photo = france.getByRole('region', { name: 'Album' }).getByRole('button', { name: /^Open / }).first();
  await album.scrollIntoViewIfNeeded();
  await expect(album).toHaveAttribute('aria-expanded', 'true');
  await expect(photo).toBeVisible();
  await album.click();
  await expect(album).toHaveAttribute('aria-expanded', 'false');
  await expect(photo).toBeHidden();
  await album.click();
  await expect(photo).toBeVisible();

  // The plus: round, blue (the quiet button), level with the Moments heading, twice the room above
  const plus = france.getByRole('button', { name: 'Add a moment' });
  await plus.scrollIntoViewIfNeeded();
  const plusBox = await plus.boundingBox();
  expect(Math.abs(plusBox.width - plusBox.height)).toBeLessThan(1);
  expect(await plus.textContent()).toBe('');
  expect(await plus.evaluate((el) => el.classList.contains('btn-paper'))).toBe(true);
  const heading = await france.getByRole('heading', { name: 'Moments' }).boundingBox();
  expect(Math.abs(plusBox.y + plusBox.height / 2 - (heading.y + heading.height / 2))).toBeLessThan(4);
  await plus.click();
  await expect(france.getByRole('region', { name: 'Add a moment' })).toBeVisible();
});

// 15 Dec 2026, the user's wish: closing what they opened went back to the bare map
test('closing what a ticket’s "Add photos" or "Plan a trip" opened brings the ticket back', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const france = await openFrance(page);
  await france.getByRole('button', { name: 'Add photos', exact: true }).click();
  const upload = page.getByRole('dialog', { name: 'Add photos: France' });
  await expect(upload).toBeVisible();
  await expect(france).toHaveCount(0);
  // 19 Dec 2026, the user's wishes: the title says where, so no country to choose, and the drop
  // box is on the lighter paper of a ticket's header
  await expect(upload.getByRole('combobox', { name: 'Country for photos with no location' })).toHaveCount(0);
  const drop = upload.locator('[data-upload-drop]');
  await expect(drop).toHaveClass(/\bpaper-aged\b/);
  expect(await drop.evaluate((el) => getComputedStyle(el).backgroundImage)).toContain('radial-gradient');
  await upload.getByRole('button', { name: /^Close/ }).click();
  await expect(france).toBeVisible();

  await france.getByRole('button', { name: 'Plan a trip', exact: true }).click();
  const plan = page.getByRole('dialog', { name: 'Plan a trip', exact: true });
  await expect(plan).toBeVisible();
  await plan.getByRole('button', { name: /^Close/ }).click();
  await expect(france).toBeVisible();
  // Its Cancel too
  await france.getByRole('button', { name: 'Plan a trip', exact: true }).click();
  await plan.getByRole('button', { name: 'Cancel', exact: true }).click();
  await expect(france).toBeVisible();

  // The ticket's own close goes back to the map, as ever
  await france.getByRole('button', { name: 'Close France' }).click();
  await expect(france).toHaveCount(0);
  await expect(plan).toHaveCount(0);
});

// 15 Dec 2026, the user's wish: "the plan a trip section should open in a new container so we
// can fit stuff in better"; closing it brings the trips back. Since 19 Dec 2026 (the user's
// design) a dialog as Life's One Shots' is, with the world across its top for a trip planned to
// nowhere yet (the user: "a picture of the world … but lots of countries")
test('the trips’ “Plan a new trip” opens a dialog of its own, and closing it brings the trips back', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const trips = await openTrips(page);
  await trips.getByRole('button', { name: 'Plan a new trip' }).click();
  const plan = page.getByRole('dialog', { name: 'Plan a trip', exact: true });
  await expect(plan).toBeVisible();
  await expect(trips).toHaveCount(0);
  await expect(plan.locator('[data-plan-trip-picture]')).toHaveAttribute('data-plan-trip-picture', 'world');
  await expect(plan.locator('[data-plan-trip-world]')).toBeVisible();
  await expect(plan.locator('[data-plan-trip-credit]')).toHaveCount(0);
  await expect(plan.locator('[data-plan-trip-name]')).toHaveText('Your trip');
  await plan.getByRole('button', { name: 'Cancel', exact: true }).click();
  await expect(page.getByRole('dialog', { name: 'Trips', exact: true })).toBeVisible();
});

// 15 Dec 2026, the user's wish: the same for the country list's Strings and Capital cities
test('closing the Strings or Capital cities the country list opened brings the list back', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');

  await list.getByRole('button', { name: 'Strings', exact: true }).click();
  const strings = page.getByRole('dialog', { name: 'Strings', exact: true });
  // Each panel's code downloads on its first opening: the map's wait, as openTool's (19 Dec 2026)
  await expect(strings).toBeVisible({ timeout: 30_000 });
  await expect(list).toHaveCount(0);
  await strings.getByRole('button', { name: /^Close/ }).first().click();
  await expect(list).toBeVisible();

  await list.getByRole('button', { name: 'Capital cities', exact: true }).click();
  const capitals = page.getByRole('dialog', { name: 'Capital cities', exact: true });
  await expect(capitals).toBeVisible({ timeout: 30_000 });
  await expect(list).toHaveCount(0);
  await capitals.getByRole('button', { name: /^Close/ }).first().click();
  await expect(list).toBeVisible();

  // Escape too, and then the list's own close goes back to the map
  await list.getByRole('button', { name: 'Capital cities', exact: true }).click();
  await expect(capitals).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(list).toBeVisible();
  await list.getByRole('button', { name: /^Close/ }).first().click();
  await expect(list).toHaveCount(0);
  await expect(scrim(page)).toHaveCount(0);

  // Opened from the statistics, Capital cities still closes to the map
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.locator('[data-open-capitals]').click();
  await expect(capitals).toBeVisible();
  await capitals.getByRole('button', { name: /^Close/ }).first().click();
  await expect(capitals).toHaveCount(0);
  await expect(stats).toHaveCount(0);
  await expect(list).toHaveCount(0);

  // "Tie strings on the map" goes to the map, never back to the list
  await (await openTool(page, 'Country list', 'Countries')).getByRole('button', { name: 'Strings', exact: true }).click();
  await strings.getByRole('button', { name: 'Tie strings on the map' }).click();
  await expect(page.locator('[data-string-mode]')).toBeVisible();
  await expect(list).toHaveCount(0);
});
