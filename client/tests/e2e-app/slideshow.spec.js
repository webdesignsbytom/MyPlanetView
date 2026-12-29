import { test, expect, HOME_MAP, SAM_MAP, SAM_SHARE_CODE, goInApp, openMap, openTool, playMyWorld, signOut, sharedMapReady } from './fixtures.js';

// The slideshows (docs/FEATURE-PLAN.md, "Slideshows"). The test user's map has 16 photos
// (one hidden, which its owner sees); oldest taken first they start in the United States
// (the demo couple's first trip, 2014), then the Netherlands (2016) and Spain (2018). Its dated
// moments come between them in date order: both births (1990, 1991) and "Moved to Dublin"
// (2012) open the show, "Our first trip together" follows the United States' card, and "Saw
// flamenco in Granada" (August 2018) Spain's.

// What's on screen in words, for screen readers: the footer shows only the controls
// (16 Nov 2026, the user's wish), with this live region out of sight
const saidIn = (show) => show.locator('footer [aria-live]');

/**
 * The captions (alt texts) of the next `count` photos, stepping on with the arrow key
 * (title cards skipped). The stage says which slide it shows (`data-slide-id`).
 */
async function photosInOrder(page, show, count) {
  const stage = show.locator('[data-slide-id]');
  await expect(stage).not.toHaveAttribute('data-slide-id', '');
  const seen = [];
  while (seen.length < count) {
    const id = await stage.getAttribute('data-slide-id');
    if ((await stage.getAttribute('data-slide-kind')) === 'photo') seen.push(await stage.locator('img').getAttribute('alt'));
    await page.keyboard.press('ArrowRight');
    await expect(stage).not.toHaveAttribute('data-slide-id', id);
  }
  return seen;
}

test.describe('Slideshows', () => {
  test('the whole map plays oldest first: steps, pauses, plays on and closes', async ({ page }) => {
    await openMap(page);
    // "Play my world" is the photo album's (24 Nov 2026), pressed with the keyboard
    const album = await openTool(page, 'Photo album', 'Photo album');
    const stamp = album.getByRole('button', { name: 'Play my world', exact: true });
    await stamp.focus();
    await page.keyboard.press('Enter');
    const show = page.getByRole('dialog', { name: `Slideshow: ${HOME_MAP}` });
    await expect(show).toBeVisible();

    // It plays at once, from the oldest moment (its kind, date, place and story), with
    // focus on Pause: Space pauses it
    const born = show.getByRole('article', { name: 'Moment: Charlie was born' });
    await expect(born).toBeVisible();
    await expect(born.getByText(/^Born · 14 Jan(uary)? 1990$/)).toBeVisible();
    await expect(born.getByText('Manchester, United Kingdom')).toBeVisible();
    await expect(born.getByText('In a snowstorm, apparently.')).toBeVisible();
    await expect(show.getByRole('button', { name: 'Pause', exact: true })).toBeFocused();
    await page.keyboard.press('Space');
    const play = show.getByRole('button', { name: 'Play', exact: true });
    await expect(play).toBeVisible();

    // Paused, it waits for you: the next moments, then the first country's title card (its
    // poster and name), the moment there, then the first photo (its count, place and day for
    // screen readers only: nothing but the controls under it)
    const next = show.getByRole('button', { name: 'Next', exact: true });
    await next.click();
    await expect(show.getByRole('article', { name: 'Moment: Alex was born' })).toBeVisible();
    await next.click();
    await expect(show.getByRole('article', { name: 'Moment: Moved to Dublin' }).getByText('Moved here · September 2012')).toBeVisible();
    await next.click();
    await expect(show.getByText('First stop', { exact: true })).toBeVisible();
    await expect(show.getByRole('img', { name: 'Travel poster for United States' })).toBeVisible();
    await next.click();
    await expect(show.getByRole('article', { name: 'Moment: Our first trip together' })).toBeVisible();
    await next.click();
    const firstPhoto = show.getByRole('img', { name: 'Lower Manhattan from Jersey City' });
    await expect(firstPhoto).toBeVisible();
    // No frame round the photo (19 Dec 2026, the user's wish: it had a cream border)
    expect(await firstPhoto.evaluate((img) => getComputedStyle(img).borderTopWidth)).toBe('0px');
    await expect(saidIn(show)).toContainText('Photo 1 of 16. United States');
    await expect(saidIn(show)).toContainText('21 Jun 2014');

    // The arrow keys: the Golden Gate, the Netherlands' card and photo, on to Spain's card,
    // the moment there, then its photo, and back
    await page.keyboard.press('ArrowRight');
    await expect(show.getByRole('img', { name: 'The Golden Gate from Crissy Field' })).toBeVisible();
    await page.keyboard.press('ArrowRight');
    await expect(show.getByRole('img', { name: 'Travel poster for Netherlands' })).toBeVisible();
    await page.keyboard.press('ArrowRight');
    await expect(show.getByRole('img', { name: 'Canals at dusk' })).toBeVisible();
    await page.keyboard.press('ArrowRight');
    await expect(show.getByText('Next stop', { exact: true })).toBeVisible();
    await expect(show.getByRole('img', { name: 'Travel poster for Spain' })).toBeVisible();
    await page.keyboard.press('ArrowRight');
    const flamenco = show.getByRole('article', { name: 'Moment: Saw flamenco in Granada' });
    await expect(flamenco.getByText('Alhambra, Spain')).toBeVisible();
    await page.keyboard.press('ArrowRight');
    await expect(show.getByRole('img', { name: 'Granada' })).toBeVisible();
    await page.keyboard.press('ArrowLeft');
    await expect(flamenco).toBeVisible();

    // Still paused a while later; then playing at 3 seconds a photo moves on by itself
    // (a moment stays up 6 seconds, long enough to read)
    await page.waitForTimeout(3500);
    await expect(flamenco).toBeVisible();
    await show.getByRole('button', { name: '3 seconds a photo' }).click();
    await expect(show.getByRole('button', { name: '3 seconds a photo' })).toHaveAttribute('aria-pressed', 'true');
    await play.click();
    await expect(show.getByRole('button', { name: 'Pause', exact: true })).toBeVisible();
    await expect(show.getByRole('img', { name: 'Granada' })).toBeVisible({ timeout: 8000 });

    // Escape closes it, and focus goes back to the stamp
    await page.keyboard.press('Escape');
    await expect(show).toBeHidden();
    await expect(stamp).toBeFocused();
  });

  test('the shuffle plays the photos in another order', async ({ page }) => {
    await openMap(page);
    const show = await playMyWorld(page);
    await show.getByRole('button', { name: 'Pause', exact: true }).click();
    const taken = await photosInOrder(page, show, 6);
    expect(taken).toEqual([
      'Lower Manhattan from Jersey City',
      'The Golden Gate from Crissy Field',
      'Canals at dusk',
      'Granada',
      'Sagrada Família',
      'Evening by the Seine',
    ]);

    const shuffle = show.getByRole('button', { name: 'Shuffle', exact: true });
    await shuffle.click();
    await expect(shuffle).toHaveAttribute('aria-pressed', 'true');
    await expect(show.locator('[data-slide-id]')).toHaveAttribute('data-slide-index', '0');
    const shuffled = await photosInOrder(page, show, 6);
    expect(shuffled).toHaveLength(6);
    expect(shuffled).not.toEqual(taken);
  });

  test('a country’s photos, and a trip’s, play from their own pages', async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    const france = page.getByRole('dialog', { name: 'France' });
    await france.getByRole('button', { name: 'Play slideshow' }).click();
    const show = page.getByRole('dialog', { name: 'Slideshow: France' });
    // One country: no title cards. The engagement (2019) came before its oldest photo
    await expect(show.getByRole('article', { name: 'Moment: Got engaged at the Eiffel Tower' })).toBeVisible();
    await show.getByRole('button', { name: 'Next', exact: true }).click();
    await expect(show.getByRole('img', { name: 'Evening by the Seine' })).toBeVisible();
    await expect(saidIn(show)).toContainText('Photo 1 of 3');
    await show.getByRole('button', { name: 'Close the slideshow' }).click();
    await expect(show).toBeHidden();
    await expect(france).toBeVisible();

    await page.goto('/trips/trip-italy');
    await page.getByRole('button', { name: 'Slideshow of Italian summer' }).click();
    const trip = page.getByRole('dialog', { name: 'Slideshow: Italian summer' });
    await expect(trip.getByRole('img', { name: 'First morning in Rome' })).toBeVisible();
    await expect(saidIn(trip)).toContainText('Photo 1 of 3');
  });

  // 20 Dec 2026, the user's wish: while its photos load, the stage is the panels' loading page (the
  // dashed ring turning round a stamp, over the faint passport stamps), filling it, never a plain
  // spinner on the navy
  test('while its photos load, the stage is the panels’ loading page', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    const france = page.getByRole('dialog', { name: 'France' });
    // What the stage shows before its first slide, caught as it's drawn
    await page.evaluate(() => {
      window.__showLoading = null;
      new MutationObserver(() => {
        const box = document.querySelector('[data-slideshow-loading]');
        if (!box || window.__showLoading) return;
        const loading = box.querySelector('[data-panel-busy]');
        const stage = box.closest('[data-slide-id]').getBoundingClientRect();
        const own = loading.getBoundingClientRect();
        window.__showLoading = {
          // Its own line, not the stamps' words behind it
          words: loading.querySelector('p').textContent.trim(),
          role: loading.getAttribute('role'),
          ring: Boolean(loading.querySelector('[data-busy-ring]')),
          wide: own.width / stage.width,
          tall: own.height / stage.height,
        };
      }).observe(document.body, { childList: true, subtree: true });
    });
    await france.getByRole('button', { name: 'Play slideshow' }).click();
    const show = page.getByRole('dialog', { name: 'Slideshow: France' });
    await expect(show.getByRole('article', { name: 'Moment: Got engaged at the Eiffel Tower' })).toBeVisible();
    await expect(show.locator('[data-slideshow-loading]')).toHaveCount(0);
    const seen = await page.evaluate(() => window.__showLoading);
    expect(seen).toMatchObject({ words: 'Loading the photos…', role: 'status', ring: true });
    // It fills the stage, but for the stage's own margin
    expect(seen.wide).toBeGreaterThan(0.85);
    expect(seen.tall).toBeGreaterThan(0.85);
  });

  // 29 Dec 2026, the user's wishes: on a phone the show fills the screen ("its not filling the
  // screen"), a photo its whole stage ("no padding at all around the images"), and on its side
  // the bars above and below are half height, for more room for the photos
  test('on a phone it fills the screen, a photo its whole stage, and on its side its bars are half height', { tag: '@phone' }, async ({ page }) => {
    // On the computer's run too, in a phone-sized window (a mouse, not a touch screen)
    if (test.info().project.name !== 'phone') await page.setViewportSize({ width: 412, height: 839 });
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    await page.getByRole('dialog', { name: 'France' }).getByRole('button', { name: 'Play slideshow' }).click();
    const show = page.getByRole('dialog', { name: 'Slideshow: France' });
    await show.getByRole('button', { name: 'Pause', exact: true }).click();
    const stage = show.locator('[data-slide-id]');
    const padding = () => stage.evaluate((el) => getComputedStyle(el).paddingTop);
    const fillsScreen = async () => {
      const view = page.viewportSize();
      const box = await show.boundingBox();
      expect([Math.round(box.x), Math.round(box.y), Math.round(box.width), Math.round(box.height)]).toEqual([0, 0, view.width, view.height]);
    };

    // Held upright: the engagement's card keeps its padding; the photo after it has none
    await expect(show.getByRole('article', { name: 'Moment: Got engaged at the Eiffel Tower' })).toBeVisible();
    await fillsScreen();
    expect(await padding()).not.toBe('0px');
    await show.getByRole('button', { name: 'Next', exact: true }).click();
    await expect(show.getByRole('img', { name: 'Evening by the Seine' })).toBeVisible();
    expect(await padding()).toBe('0px');

    // On its side: still the whole screen, and the bars about half their height upright
    await page.setViewportSize({ width: 863, height: 360 });
    await fillsScreen();
    expect(await padding()).toBe('0px');
    const header = (await show.locator('header').first().boundingBox()).height;
    const footer = (await show.locator('footer').boundingBox()).height;
    expect(header).toBeLessThanOrEqual(32);
    expect(footer).toBeLessThanOrEqual(36);
  });

  test('a share link’s map plays for someone signed out', async ({ page }) => {
    await signOut(page);
    await goInApp(page, `/shared/${SAM_SHARE_CODE}`);
    await sharedMapReady(page);
    await expect(page.getByRole('application', { name: `${SAM_MAP}: world map` })).toBeVisible();
    const show = await playMyWorld(page);
    await expect(show.getByText('First stop', { exact: true })).toBeVisible();
    await show.getByRole('button', { name: 'Next', exact: true }).click();
    await expect(show.getByRole('img', { name: 'Temple roofs' })).toBeVisible();
    await expect(saidIn(show)).toContainText('Photo 1 of 1');
  });

  // The end card (19 Dec 2026, the user's design): the passport office's stamp, then the show's
  // first photo again, on an old print under two gold postmarks, a plane and the kind of place its
  // landmark is; no "The end"
  test('the end card shows the show’s first photo on a print under two postmarks', { tag: '@phone' }, async ({ page }) => {
    // The seed's saved show: the Colosseum, the Eiffel Tower and Amsterdam
    await page.goto('/show/SPN2-SHW8-TRP5');
    const show = page.getByRole('dialog', { name: 'Our favourite photos' });
    await show.getByRole('button', { name: 'Pause', exact: true }).click();
    const stage = show.locator('[data-slide-id]');
    await expect(stage).toHaveAttribute('data-slide-kind', 'intro');
    await page.keyboard.press('ArrowRight');
    await expect(stage).toHaveAttribute('data-slide-id', 'photo-colosseum');
    for (const id of ['photo-eiffel', 'photo-dam', 'end']) {
      await page.keyboard.press('ArrowRight');
      await expect(stage).toHaveAttribute('data-slide-id', id);
    }

    const print = show.locator('[data-end-print]');
    await expect(print).toHaveAttribute('data-end-print', 'photo-colosseum');
    await expect(print).toBeVisible();
    await expect.poll(() => print.locator('img').evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
    await expect(show.locator('[data-end-postmark="plane"]')).toBeVisible();
    await expect(show.locator('[data-end-postmark="landmark"]')).toHaveAttribute('data-landmark-kind', 'ancient-ruins');
    await expect(show.getByText('The end', { exact: true })).toHaveCount(0);
    // The passport office's stamp in the room above the photo, clear of it
    const stamp = show.locator('[data-end-office-stamp]');
    await expect(stamp).toBeVisible();
    const stampBox = await stamp.boundingBox();
    const printBox = await print.locator('.deckle-print').boundingBox();
    expect(stampBox.height).toBeGreaterThanOrEqual(60);
    expect(stampBox.y).toBeLessThan(printBox.y);
    // The print stays in view on the card with its buttons and the shared show's invitation
    await expect(show.getByRole('button', { name: 'Play again' })).toBeInViewport();
    await expect(show.getByRole('link', { name: 'Make your own travel map, free' })).toBeVisible();

    // Play again starts over, from the title
    await show.getByRole('button', { name: 'Play again' }).click();
    await expect(stage).toHaveAttribute('data-slide-index', '0');
  });

  // 19 Dec 2026, the user's wish: a Share button on the end card. A saved show shares its own link
  // (for anyone watching it), on a row of its own under the other two on a phone
  test('the end card shares a saved slideshow’s own link', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/show/SPN2-SHW8-TRP5');
    const show = page.getByRole('dialog', { name: 'Our favourite photos' });
    await show.getByRole('button', { name: 'Pause', exact: true }).click();
    const stage = show.locator('[data-slide-id]');
    await expect(stage).toHaveAttribute('data-slide-kind', 'intro');
    for (let i = 0; i < 4; i++) await page.keyboard.press('ArrowRight');
    await expect(stage).toHaveAttribute('data-slide-id', 'end');

    const share = show.getByRole('button', { name: 'Share this slideshow' });
    await expect(share).toBeInViewport();
    const playBox = await show.getByRole('button', { name: 'Play again' }).boundingBox();
    const shareBox = await share.boundingBox();
    const phone = (page.viewportSize()?.width ?? 1280) < 640;
    if (phone) expect(shareBox.y).toBeGreaterThan(playBox.y + playBox.height - 1);
    else expect(Math.abs(shareBox.y - playBox.y)).toBeLessThan(2);

    await share.click();
    const dialog = page.getByRole('dialog', { name: 'Share Our favourite photos' });
    await expect(dialog).toBeVisible();
    await expect(dialog.getByLabel('The link goes after it')).toHaveValue(/\/show\/SPN2-SHW8-TRP5$/);
    await expect(dialog.getByLabel('Your message')).toHaveValue('Watch the slideshow “Our favourite photos” on My Planet View:');
    // The arrow keys belong to the dialog while it's open, not the show behind it
    await page.keyboard.press('ArrowLeft');
    await expect(stage).toHaveAttribute('data-slide-id', 'end');
    // Escape closes the share dialog alone, the focus back on Share
    await page.keyboard.press('Escape');
    await expect(dialog).toHaveCount(0);
    await expect(show).toBeVisible();
    await expect(share).toBeFocused();
  });

  // The trip's editors get "Make a slideshow" with the trip's photos ticked, to save it and share
  // its link; a viewer of the map gets no Share
  test('the end card of a trip’s slideshow makes it a saved slideshow, for its editors', async ({ page }) => {
    await page.goto('/trips/trip-italy');
    await page.getByRole('button', { name: 'Slideshow of Italian summer' }).click();
    const show = page.getByRole('dialog', { name: 'Slideshow: Italian summer' });
    await show.getByRole('button', { name: 'Pause', exact: true }).click();
    const stage = show.locator('[data-slide-id]');
    await expect(stage).not.toHaveAttribute('data-slide-id', '');
    for (let i = 0; i < 20 && (await stage.getAttribute('data-slide-kind')) !== 'end'; i++) {
      const id = await stage.getAttribute('data-slide-id');
      await page.keyboard.press('ArrowRight');
      await expect(stage).not.toHaveAttribute('data-slide-id', id);
    }
    await expect(stage).toHaveAttribute('data-slide-kind', 'end');

    await show.getByRole('button', { name: 'Share this slideshow' }).click();
    const maker = page.getByRole('dialog', { name: 'Make a slideshow' });
    await expect(maker).toBeVisible();
    await expect(maker.getByLabel('Title')).toHaveValue('Italian summer');
    await expect(maker.locator('[data-show-chosen]')).toHaveAttribute('data-show-chosen', '3');
    await maker.getByRole('button', { name: 'Save the slideshow' }).click();
    await expect(maker.getByRole('status').first()).toContainText('“Italian summer” is saved: 3 photos');
    await expect(maker.getByRole('textbox', { name: 'Link to Italian summer' })).toHaveValue(/\/show\/[2-9A-Z]{4}-[2-9A-Z]{4}-[2-9A-Z]{4}$/);
    await maker.getByRole('button', { name: 'Done' }).click();
    await expect(maker).toHaveCount(0);
    // Back on the end card, the show still open
    await expect(show).toBeVisible();
    await expect(stage).toHaveAttribute('data-slide-kind', 'end');
  });

  // 19 Dec 2026, the user's report: with the page full screen (the phone menu's Full screen, the F
  // key), leaving the show's full screen took the page's away too, a phone's bars coming back. So
  // inside the page's the show only fills the screen, and never asks the browser
  test('a control at the foot turns burgundy while it is held down, and back when let go', async ({ page }) => {
    // The main button's burgundy top, --atlas-red-top (21 Dec 2026, the user's report: you
    // couldn't tell a press did anything)
    const BURGUNDY = 'rgb(116, 32, 21)';
    const fill = (button) => button.evaluate((el) => getComputedStyle(el).backgroundColor);
    await openMap(page);
    const show = await playMyWorld(page);
    // Not Pause: pressed, it's renamed Play
    for (const name of ['Next', '5 seconds a photo']) {
      const button = show.getByRole('button', { name, exact: true });
      await expect(button).toHaveAttribute('data-press-flash', '');
      const before = await fill(button);
      expect(before).not.toBe(BURGUNDY);
      await button.hover();
      await page.mouse.down();
      await expect.poll(() => fill(button)).toBe(BURGUNDY);
      await page.mouse.up();
      await expect.poll(() => fill(button)).not.toBe(BURGUNDY);
    }
  });

  test('the show’s full screen leaves the page’s own full screen alone', async ({ page }) => {
    const fullOne = () => page.evaluate(() => (document.fullscreenElement ? document.fullscreenElement.getAttribute('role') || document.fullscreenElement.tagName : 'none'));
    await openMap(page);
    await page.keyboard.press('f');
    await expect.poll(fullOne).toBe('HTML');

    let show = await playMyWorld(page);
    await show.getByRole('button', { name: 'Pause', exact: true }).click();
    await show.getByRole('button', { name: 'Full screen', exact: true }).click();
    await expect(show).toHaveAttribute('data-fills-screen', '');
    expect(await fullOne()).toBe('HTML');
    await show.getByRole('button', { name: 'Leave full screen', exact: true }).click();
    await expect(show).not.toHaveAttribute('data-fills-screen');
    await expect(show.getByRole('button', { name: 'Full screen', exact: true })).toBeVisible();
    expect(await fullOne()).toBe('HTML');
    // Filling it again, then closing the show: the page is still full screen
    await show.getByRole('button', { name: 'Full screen', exact: true }).click();
    await expect(show).toHaveAttribute('data-fills-screen', '');
    await show.getByRole('button', { name: 'Close the slideshow' }).click();
    await expect(show).toBeHidden();
    expect(await fullOne()).toBe('HTML');

    // With the page not full screen, the show's full screen is the browser's own, and leaving it
    // leaves none
    await page.evaluate(() => document.exitFullscreen());
    await expect.poll(fullOne).toBe('none');
    // The photo album is still open under where the show was
    await page.getByRole('dialog', { name: 'Photo album', exact: true }).getByRole('button', { name: 'Play my world', exact: true }).click();
    show = page.getByRole('dialog', { name: /^Slideshow: / });
    await show.getByRole('button', { name: 'Pause', exact: true }).click();
    await show.getByRole('button', { name: 'Full screen', exact: true }).click();
    await expect.poll(fullOne).toBe('dialog');
    await expect(show).not.toHaveAttribute('data-fills-screen');
    await show.getByRole('button', { name: 'Leave full screen', exact: true }).click();
    await expect.poll(fullOne).toBe('none');
  });
});
