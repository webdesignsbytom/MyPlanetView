import { test, expect, MOCK_STORE_KEY, openMap, openTool, mapReady } from './fixtures.js';

// The photo album (17 Dec 2026, the user's redesign: its name, a dropdown of the five views, the
// search and its buttons on one row; "Remove the redundant “Newest added” heading"; "make sure
// everything matches size"; and the three tools the user chose: sort, choose photos, a list). Its
// paging (15 Dec 2026: "once you scroll to the bottom the next set should load automatically") and
// its size ("the album container can be taller", 17 Dec 2026: "one fixed size"). The paging test
// adds 130 photos to the test user's map, copies of the Eiffel Tower's, each added a minute apart.

const EXTRA = 130;

async function manyPhotos(page) {
  await openMap(page);
  const total = await page.evaluate(
    ({ key, extra }) => {
      const db = JSON.parse(localStorage.getItem(key));
      const eiffel = db.photos.find((p) => p.id === 'photo-eiffel');
      const start = Date.parse('2020-01-01T00:00:00Z');
      for (let i = 0; i < extra; i++) {
        db.photos.push({
          ...eiffel,
          id: `photo-album-${i}`,
          caption: `Album ${i + 1}`,
          countryPosition: 2000 + i,
          createdAt: new Date(start + i * 60_000).toISOString(),
        });
      }
      localStorage.setItem(key, JSON.stringify(db));
      return db.photos.filter((p) => p.mapId === eiffel.mapId).length;
    },
    { key: MOCK_STORE_KEY, extra: EXTRA },
  );
  await page.reload();
  await mapReady(page);
  return total;
}

const viewSelect = (album) => album.getByRole('combobox', { name: 'Show the photos' });
const centreOf = (box) => box.y + box.height / 2;
// The site's phone layout (utils/layout/phone.js PHONE_QUERY): the desktop project runs the
// @phone tests too, at its own size
const onPhone = (page) => page.viewportSize().width < 768 || page.viewportSize().height < 500;
const photoIds = (album) => album.locator('[data-album-photo]').evaluateAll((els) => els.map((el) => el.getAttribute('data-album-photo')));

test.describe('The photo album', () => {
  test('loads the next photos by itself as it’s scrolled to the end, with no button', async ({ page }) => {
    const total = await manyPhotos(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    const tiles = album.locator('[data-album-photo]');
    const marker = album.locator('[data-load-more-marker]');

    // The first page, and no button to press for more
    await expect(tiles).toHaveCount(60);
    await expect(album.getByRole('button', { name: 'Show more photos' })).toHaveCount(0);

    // Whatever shows at the foot while a page loads is the album's own stamp, never a plain spinner
    // (17 Dec 2026, the user's wish: "the loading spinner at the bottom of this page should be the
    // custom photo loading spinner")
    await album.locator('[data-album-scroll]').evaluate((scroll) => {
      window.__albumFoot = { stamp: 0, words: '', spinner: 0 };
      const look = () => {
        const stamp = scroll.querySelector('[data-album-more-loading]');
        if (stamp && stamp.querySelector('[data-busy-ring]')) {
          window.__albumFoot.stamp += 1;
          window.__albumFoot.words = stamp.textContent;
        }
        if (scroll.querySelector('svg.animate-spin')) window.__albumFoot.spinner += 1;
      };
      new MutationObserver(look).observe(scroll, { childList: true, subtree: true });
    });

    // Scrolled to the end, the next page comes; then the last
    await marker.scrollIntoViewIfNeeded();
    await expect(tiles).toHaveCount(120);
    await marker.scrollIntoViewIfNeeded();
    await expect(tiles).toHaveCount(Math.min(total, 180));
    if (total > 180) {
      await marker.scrollIntoViewIfNeeded();
      await expect(tiles).toHaveCount(total);
    }
    // All in: nothing left to watch, and still no button
    await expect(marker).toHaveCount(0);
    await expect(album.getByRole('button', { name: 'Show more photos' })).toHaveCount(0);
    const foot = await page.evaluate(() => window.__albumFoot);
    expect(foot.stamp).toBeGreaterThan(0);
    expect(foot.words).toBe('Loading more photos…');
    expect(foot.spinner).toBe(0);
    await expect(album.locator('[data-album-more-loading]')).toHaveCount(0);
  });

  // 29 Dec 2026, the user's wish: "make these 2 container fill the screen to give it that little more space"
  test('on a phone it fills the screen, held either way', { tag: '@phone' }, async ({ page }) => {
    // On the computer's run too, in a phone-sized window
    if (test.info().project.name !== 'phone') await page.setViewportSize({ width: 412, height: 839 });
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    const coversScreen = () =>
      expect(async () => {
        const view = page.viewportSize();
        const box = await album.boundingBox();
        for (const [got, want] of [[box.x, 0], [box.y, 0], [box.width, view.width], [box.height, view.height]]) expect(Math.abs(got - want)).toBeLessThan(1.5);
      }).toPass();
    await coversScreen();
    expect(await album.evaluate((el) => getComputedStyle(el).borderTopLeftRadius)).toBe('0px');
    await page.setViewportSize({ width: 863, height: 360 });
    await coversScreen();
  });

  test('has its name, the views, the search and its buttons on one row, and no heading saying the view', async ({ page }) => {
    await openMap(page);
    const viewport = page.viewportSize();
    const album = await openTool(page, 'Photo album', 'Photo album');
    await expect(album.locator('[data-album-photo]').first()).toBeVisible();

    // Half the other panels' room: 2.25rem above and below (the map has no banner since 23 Dec 2026)
    const box = await album.boundingBox();
    expect(Math.round(box.y)).toBe(36);
    expect(Math.round(viewport.height - box.y - box.height)).toBe(36);

    // One row: the name, the dropdown, the search, the buttons and the close stamp, level
    const title = await album.getByRole('heading', { name: 'Photo album' }).boundingBox();
    const select = viewSelect(album);
    await expect(select).toHaveValue('added');
    await expect(select.locator('option')).toHaveText(['Newest added', 'By date taken', 'By country', 'By trip', 'Search by tag']);
    const search = album.getByRole('searchbox', { name: 'Search the photos' });
    await expect(search).toHaveAttribute('placeholder', 'Search photos…');
    const actions = album.locator('[data-album-actions] > *');
    await expect(actions).toHaveCount(3);
    const close = album.getByRole('button', { name: 'Close Photo album' });
    const row = await Promise.all([select.boundingBox(), search.boundingBox(), actions.first().boundingBox(), close.boundingBox()]);
    for (const part of row) expect(Math.abs(centreOf(part) - centreOf(title))).toBeLessThan(6);
    // Left to right, the search taking the room
    expect(row[0].x).toBeGreaterThan(title.x + title.width);
    expect(row[1].x).toBeGreaterThan(row[0].x + row[0].width);
    expect(row[2].x).toBeGreaterThan(row[1].x + row[1].width);
    expect(row[1].width).toBeGreaterThan(row[0].width);
    await expect(album.locator('[data-album-controls]')).toHaveCount(0);

    // No "Newest added" heading over the photos: how many there are, then "Last 30 days" and the months
    await expect(album.locator('[data-album-note]')).toHaveText('16 photos');
    await expect(album.locator('[data-album-title]')).toHaveCount(0);
    await expect(album.locator('[data-photo-heading]').first()).toBeVisible();
    const headings = await album.locator('[data-photo-heading]').evaluateAll((els) => els.map((el) => el.getAttribute('data-photo-heading')));
    expect(headings).not.toContain('Newest added');
  });

  // 21 Dec 2026, the user's wish: "buttons in a row or group should be uniform anywhere" ("Play my
  // world" and "Add photos" were 15.2px beside "Slideshows" at 13.7px)
  test('its buttons with words have one size of lettering, the burgundy and the navy alike', async ({ page }) => {
    await page.setViewportSize({ width: 1700, height: 900 });
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    await expect(album.getByRole('button', { name: 'Slideshows' })).toContainText('Slideshows');
    const lettering = await album
      .locator('[data-album-actions] button')
      .evaluateAll((buttons) => buttons.map((b) => [b.textContent.trim(), parseFloat(getComputedStyle(b).fontSize)]));
    expect(lettering.map(([words]) => words)).toEqual(['Play my world', 'Add photos', 'Slideshows']);
    for (const [, size] of lettering) expect(size).toBeCloseTo(13.68, 1);
  });

  // 17 Dec 2026, the user's report: "this screen is missing the padding at the bottom and overflows
  // the screen ... it says there are no images but we have loads. and the first lot of images
  // should have loaded when the album container was opening"
  test('opens on its photos, never saying it has none on the way, with room under them at its foot', async ({ page }) => {
    await openMap(page);
    await page.evaluate(() => {
      window.__albumSaidEmpty = false;
      new MutationObserver(() => {
        if (document.querySelector('[data-album-body] [data-album-empty]')) window.__albumSaidEmpty = true;
      }).observe(document.body, { childList: true, subtree: true });
    });
    const album = await openTool(page, 'Photo album', 'Photo album');
    await expect(album.locator('[data-album-photo]')).toHaveCount(16);
    expect(await page.evaluate(() => window.__albumSaidEmpty)).toBe(false);

    // The photos stop short of the album's foot, as they start below its header
    const footRoom = async (selector) => {
      const [box, inner] = await Promise.all([album.boundingBox(), album.locator(selector).boundingBox()]);
      return box.y + box.height - (inner.y + inner.height);
    };
    expect(await footRoom('[data-album-scroll]')).toBeGreaterThan(14);
    // ...and so does a page filling the room (Search by tag with no tag chosen)
    await viewSelect(album).selectOption({ label: 'Search by tag' });
    await expect(album.locator('[data-tag-help]')).toBeVisible();
    expect(await footRoom('[data-tag-help]')).toBeGreaterThan(14);
  });

  // 17 Dec 2026, the user's report: "In HTML, <button> cannot be a child of <select>. This will
  // cause a hydration error." on opening the album. The dropdown's closed box is put in by hand
  // (hooks/useSelectBox.js), and still shows the choice
  test('its views dropdown shows the choice in its box, with no warning from React', async ({ page }) => {
    const warnings = [];
    page.on('console', (message) => {
      if (/cannot be a child of <select>/.test(message.text())) warnings.push(message.text());
    });
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    const views = viewSelect(album);
    await expect(views.locator('> button selectedcontent')).toHaveText('Newest added');
    await views.selectOption({ label: 'By trip' });
    await expect(views.locator('> button selectedcontent')).toHaveText('By trip');
    await expect(views.locator('button')).toHaveCount(1);
    expect(warnings).toEqual([]);
  });

  test('draws every photo the same size, 4:3, where it was taken along its foot', async ({ page }) => {
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    const tiles = album.locator('[data-album-photo]');
    await expect(tiles).toHaveCount(16);
    const boxes = await Promise.all([0, 1, 2, 3, 4].map((i) => tiles.nth(i).boundingBox()));
    for (const tile of boxes) {
      expect(Math.abs(tile.width - boxes[0].width)).toBeLessThan(1);
      expect(Math.abs(tile.width / tile.height - 4 / 3)).toBeLessThan(0.02);
    }
    // The picture fills its tile with no frame (21 Dec 2026, the user's wish)
    const first = tiles.first();
    const [tile, picture] = await Promise.all([first.boundingBox(), first.locator('img').boundingBox()]);
    expect(Math.abs(tile.width - picture.width)).toBeLessThan(1);
    await expect(first).toHaveCSS('border-top-width', '0px');
    await expect(album.locator('[data-album-photo="photo-eiffel"] [data-album-caption]')).toHaveText('Eiffel Tower, France');
  });

  test('keeps its whole height whatever it shows: each view, the folders, a folder, the search', async ({ page }) => {
    await openMap(page);
    const viewport = page.viewportSize();
    const album = await openTool(page, 'Photo album', 'Photo album');
    await expect(album.locator('[data-album-photo]').first()).toBeVisible();
    const sameSize = async () => {
      const box = await album.boundingBox();
      expect(Math.round(box.y)).toBe(36);
      expect(Math.round(viewport.height - box.y - box.height)).toBe(36);
      return box;
    };
    const first = await sameSize();
    const view = (label) => viewSelect(album).selectOption({ label });

    await view('By date taken');
    await expect(album.locator('[data-album-sidebar="date"]')).toBeVisible();
    await expect(album.locator('[data-photo-heading]').first()).toBeVisible();
    await sameSize();
    await view('By country');
    await expect(album.locator('[data-photo-folder]').first()).toBeVisible();
    await sameSize();
    // A folder of a few photos
    await album.locator('[data-album-cards] [data-photo-folder]').last().click();
    await expect(album.locator('[data-album-folder]')).toBeVisible();
    await sameSize();
    // By trip opens on the newest trip
    await view('By trip');
    await expect(album.locator('[data-album-folder]')).toBeVisible();
    await sameSize();
    await view('Search by tag');
    await expect(album.locator('[data-album-search]')).toBeVisible();
    const last = await sameSize();
    expect(last.width).toBe(first.width);
  });

  // The user's choice, 17 Dec 2026: "Build all three"
  test('sorts its photos, oldest added first or back, and keeps the sort for the visit', async ({ page }) => {
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    await expect(album.locator('[data-album-photo]')).toHaveCount(16);
    const newest = await photoIds(album);
    await album.getByRole('button', { name: 'Sort: Newest added first' }).click();
    await album.getByRole('button', { name: 'Oldest added first' }).click();
    await expect(album.getByRole('button', { name: 'Sort: Oldest added first' })).toBeVisible();
    // The new order, all of it (while it loads, the album's loading page shows no photos)
    await expect
      .poll(async () => {
        const ids = await photoIds(album);
        return ids.length === newest.length && ids.join() !== newest.join();
      })
      .toBe(true);
    const oldest = await photoIds(album);
    expect([...oldest].sort()).toEqual([...newest].sort());
    expect(oldest[0]).toBe(newest.at(-1));

    await album.getByRole('button', { name: 'Close Photo album' }).click();
    const again = await openTool(page, 'Photo album', 'Photo album');
    await expect(again.getByRole('button', { name: 'Sort: Oldest added first' })).toBeVisible();
  });

  // 22 Dec 2026, the user's pick from the design lab, "option 8": the table's columns, the ticket's look
  test('shows its photos as a list of slim tickets, under column headings where it has room', async ({ page }) => {
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    await album.getByRole('group', { name: 'Show the photos as' }).getByRole('button', { name: 'A list' }).click();
    await expect(album.locator('[data-album-layout]')).toHaveAttribute('data-album-layout', 'list');
    const eiffel = album.locator('[data-album-photo="photo-eiffel"]');
    const row = album.locator('[data-album-photo-row]:has([data-album-photo="photo-eiffel"])');
    // The whole album is wide enough for its columns: the headings over them, each fact under its own
    await expect(row).toHaveAttribute('data-album-photo-row', 'wide');
    const headings = album.locator('[data-album-row-headings] > span');
    await expect(headings).toHaveText(['Photo', 'Name', 'Where', 'Taken', 'Trip', 'Tags']);
    await expect(eiffel).toContainText('Eiffel Tower, France');
    await expect(eiffel).toContainText(/\d{1,2} [A-Z][a-z]{2} \d{4}/);
    await expect(eiffel).toContainText('Paris in spring');
    const columns = await album.locator('[data-album-row-headings]').evaluate((head, button) => {
      const cells = [...button.children];
      return [...head.children].map((heading, i) => Math.round(heading.getBoundingClientRect().left - cells[i].getBoundingClientRect().left));
    }, await eiffel.elementHandle());
    // "Photo" is centred over the stub; every other heading starts where its column's words do
    expect(columns.slice(1).every((gap) => Math.abs(gap) <= 2)).toBe(true);
    // A ticket, its photo filling the stub behind a punched perforation, wider than tall
    const look = await eiffel.evaluate((button) => {
      const ticket = button.closest('[data-album-photo-row]');
      const stub = button.querySelector('[data-album-row-stub]').getBoundingClientRect();
      const photo = button.querySelector('[data-album-row-photo] img').getBoundingClientRect();
      const notch = ticket.querySelector('.stub-ticket-notch').getBoundingClientRect();
      return { overflow: getComputedStyle(ticket).overflow, stub: stub.width, photo: photo.width, middle: notch.left + notch.width / 2, line: stub.right - 1 };
    });
    expect(look.overflow).toBe('hidden');
    expect(look.stub).toBe(136);
    expect(Math.abs(look.photo - (look.stub - 2))).toBeLessThan(1);
    expect(Math.abs(look.middle - look.line)).toBeLessThan(1.5);
    const box = await eiffel.boundingBox();
    expect(box.width).toBeGreaterThan(box.height * 4);
    // Beside the years there's less room: each ticket's words stacked, no headings
    await album.getByRole('combobox', { name: 'Show the photos' }).selectOption({ label: 'By date taken' });
    const stacked = album.locator('[data-album-photo-row]:has([data-album-photo="photo-eiffel"])');
    const narrow = (await album.locator('[data-album-scroll]').evaluate((el) => el.clientWidth)) < 760;
    if (narrow) {
      await expect(stacked).toHaveAttribute('data-album-photo-row', 'stacked');
      await expect(album.locator('[data-album-row-headings]')).toHaveCount(0);
      await expect(stacked).toContainText(/Taken \d{1,2} [A-Z][a-z]{2} \d{4}/);
    }
    await album.getByRole('button', { name: 'Tiles' }).click();
    await expect(album.locator('[data-album-layout]')).toHaveAttribute('data-album-layout', 'grid');
  });

  test('chooses photos, then plays only those', async ({ page }) => {
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    await album.getByRole('button', { name: 'Choose photos' }).click();
    await expect(album.locator('[data-album-selection]')).toContainText('Press photos to choose them');
    await album.locator('[data-album-photo="photo-eiffel"]').click();
    await album.locator('[data-album-photo="photo-colosseum"]').click();
    await expect(album.locator('[data-album-photo="photo-eiffel"]')).toHaveAttribute('aria-pressed', 'true');
    await expect(album.locator('[data-album-selection]')).toContainText('2 chosen');
    await album.getByRole('button', { name: 'Play these' }).click();
    const show = page.getByRole('dialog', { name: 'Slideshow: 2 photos chosen' });
    await expect(show).toBeVisible();
    await show.getByRole('button', { name: 'Pause' }).click();
    // Those two, oldest taken first, then the end: no moments or title cards
    const stage = show.locator('[data-slide-id]');
    await expect(stage).toHaveAttribute('data-slide-kind', 'photo');
    const first = await stage.getAttribute('data-slide-id');
    await show.getByRole('button', { name: 'Next' }).click();
    await expect(stage).not.toHaveAttribute('data-slide-id', first);
    await expect(stage).toHaveAttribute('data-slide-kind', 'photo');
    const second = await stage.getAttribute('data-slide-id');
    expect([first, second].sort()).toEqual(['photo-colosseum', 'photo-eiffel']);
    await show.getByRole('button', { name: 'Next' }).click();
    await expect(stage).toHaveAttribute('data-slide-kind', 'end');
  });

  test('its editors make a slideshow from the “Slideshows” menu, and open the saved ones', async ({ page }) => {
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    await album.getByRole('button', { name: 'Slideshows' }).click();
    await album.getByRole('button', { name: 'Make a slideshow' }).click();
    const maker = page.getByRole('dialog', { name: 'Make a slideshow' });
    await expect(maker).toBeVisible();
    await maker.getByRole('button', { name: /^Close/ }).first().click();
    await album.getByRole('button', { name: 'Slideshows' }).click();
    await album.getByRole('button', { name: 'Saved slideshows' }).click();
    await expect(page.getByRole('dialog', { name: 'Saved slideshows' })).toBeVisible();
  });

  test('on a phone, its name and round buttons on one row, the views and the search side by side', { tag: '@phone' }, async ({ page }) => {
    test.skip(!onPhone(page), 'phone only');
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    await expect(album.locator('[data-album-photo]').first()).toBeVisible();
    const title = await album.getByRole('heading', { name: 'Photo album' }).boundingBox();
    const play = await album.getByRole('button', { name: 'Play my world' }).boundingBox();
    const close = await album.getByRole('button', { name: 'Close Photo album' }).boundingBox();
    // The name on one line, level with the buttons
    expect(title.height).toBeLessThan(40);
    expect(Math.abs(centreOf(play) - centreOf(title))).toBeLessThan(6);
    expect(Math.abs(centreOf(close) - centreOf(title))).toBeLessThan(6);
    const [select, search] = await Promise.all([viewSelect(album).boundingBox(), album.getByRole('searchbox', { name: 'Search the photos' }).boundingBox()]);
    expect(Math.abs(centreOf(select) - centreOf(search))).toBeLessThan(4);
    expect(Math.abs(select.width - search.width)).toBeLessThan(2);
    await expect(album.getByRole('searchbox', { name: 'Search the photos' })).toHaveAttribute('placeholder', 'Search…');
    // Two photos across, each the same size
    const boxes = await Promise.all([0, 1, 2, 3, 4, 5].map((i) => album.locator('[data-album-photo]').nth(i).boundingBox()));
    const pair = boxes.findIndex((box, i) => i > 0 && Math.abs(box.y - boxes[i - 1].y) < 1);
    expect(pair).toBeGreaterThan(0);
    expect(Math.abs(boxes[pair].width - boxes[pair - 1].width)).toBeLessThan(1);
    expect(boxes[pair - 1].x + boxes[pair - 1].width * 2).toBeLessThan(page.viewportSize().width);
  });

  // 19 Dec 2026, the user's report: on a phone the albums sat a little inside the controls above
  // them ("even this out"). The photos and the albums keep to the bar's edges on every screen, on
  // a phone exactly under the views and the search
  test('its photos and albums line up with the edges of the bar and the controls above them', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    await expect(album.locator('[data-album-photo]').first()).toBeVisible();
    const near = (a, b) => expect(Math.abs(a - b)).toBeLessThan(1);
    // 22 Dec 2026, the user's wish: where there's a scrollbar (a mouse or trackpad), the photos stop
    // 8px short of the bar's right edge, 12px clear of the scrollbar's place; a touch screen has none
    const fine = await page.evaluate(() => matchMedia('(pointer: fine)').matches);
    const lineUp = async (grid, item, scroller) => {
      const [bar, list, first] = await Promise.all([album.locator('[data-album-bar]').boundingBox(), album.locator(grid).first().boundingBox(), album.locator(item).first().boundingBox()]);
      const bars = fine ? await album.locator(scroller).evaluate((el) => el.offsetWidth - el.clientWidth) : 0;
      near(list.x, bar.x);
      near(list.x + list.width, bar.x + bar.width - (fine ? 8 + bars : 0));
      near(first.x, list.x);
      if (onPhone(page)) {
        const [select, search] = await Promise.all([viewSelect(album).boundingBox(), album.getByRole('searchbox', { name: 'Search the photos' }).boundingBox()]);
        near(list.x, select.x);
        near(list.x + list.width, search.x + search.width);
      }
    };
    // Newest added's photos
    await lineUp('[data-album-scroll] ul', '[data-album-photo]', '[data-album-scroll]');
    // The albums by country
    await viewSelect(album).selectOption({ label: 'By country' });
    await expect(album.locator('[data-photo-folder]').first()).toBeVisible();
    await lineUp('[data-album-cards]', '[data-photo-folder]', '[data-album-cards-scroll]');
  });

  // 21 Dec 2026, the user's wish: "remove the white borders from the images and have no gap
  // between them". The photos edge to edge and touching; the albums stay prints in the landmark
  // cards' white frame (19 Dec 2026, the user's wish), straight and square
  test('its photos touch with no frame, its albums are prints in a white frame, straight and square', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    const straight = async (item) => {
      await expect(item).toHaveCSS('border-top-left-radius', '0px');
      await expect(item).toHaveCSS('transform', 'none');
      await expect(item).toHaveCSS('rotate', 'none');
    };
    const tiles = album.locator('[data-album-photo]');
    await expect(tiles.nth(3)).toBeVisible();
    await expect(tiles.first()).toHaveCSS('border-top-width', '0px');
    await expect(tiles.first()).toHaveCSS('box-shadow', 'none');
    await straight(tiles.first());
    // The photos are slim tickets in a list now (22 Dec 2026): one under the next with nothing between them
    const [a, b] = await Promise.all([tiles.nth(0).boundingBox(), tiles.nth(1).boundingBox()]);
    expect(Math.abs(a.x - b.x)).toBeLessThan(1);
    expect(b.y).toBeGreaterThanOrEqual(a.y + a.height - 1);
    await viewSelect(album).selectOption({ label: 'By country' });
    const folder = album.locator('[data-photo-folder]').first();
    await expect(folder).toHaveCSS('border-top-width', '4px');
    await expect(folder).toHaveCSS('border-top-color', 'color(srgb 0.997176 0.987294 0.972471)');
    await straight(folder);
  });
});
