import { test, expect } from './fixtures.js';

// The design lab (dev server only, /dev/design-lab; 15 Dec 2026, the user's wish: "make a new
// test page with a bunch of different options"; the button lab until 16 Dec 2026): the country
// ticket's buttons drawn several ways, numbered to be picked, every loading look, and the bucket
// list's numbers card.
test.describe('The design lab', () => {
  test('numbers each design of both sets, never indexed, nothing running off a phone', { tag: '@phone' }, async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await page.goto('/dev/design-lab');
    await expect(page.getByRole('heading', { level: 1, name: 'Design lab' })).toBeVisible();
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,nofollow');
    const albums = page.locator('section[aria-labelledby="lab-albums"] [data-lab-design]');
    const actions = page.locator('section[aria-labelledby="lab-actions"] [data-lab-design]');
    await expect(albums).toHaveCount(8);
    await expect(actions).toHaveCount(8);
    await expect(albums.first().getByRole('heading', { level: 3 })).toHaveText('1. Pressed keys (now)');
    await expect(actions.last().getByRole('heading', { level: 3 })).toHaveText('8. One “More” button');

    // At a phone's width every sample stays inside its card
    await page.getByLabel('As wide as a phone').check();
    const spilling = await page.locator('[data-lab-design] .atlas-card').evaluateAll((cards) =>
      cards.filter((card) => card.scrollWidth > card.clientWidth + 1).map((card) => card.closest('[data-lab-design]').getAttribute('data-lab-design')),
    );
    // A sideways-scrolling design scrolls inside itself, never its card
    expect(spilling).toEqual([]);
    expect(errors).toEqual([]);
  });

  test('presses an album, and opens the “More” menu', async ({ page }) => {
    await page.goto('/dev/design-lab');
    const chips = page.locator('[data-lab-design="chips"]');
    const second = chips.getByRole('button', { name: /Vietnam 2015/ });
    await second.click();
    await expect(second).toHaveAttribute('aria-pressed', 'true');
    const more = page.locator('[data-lab-design="more"]');
    await more.getByRole('button', { name: /More/ }).click();
    await expect(more.getByRole('button', { name: /More/ })).toHaveAttribute('aria-expanded', 'true');
    await expect(more).toContainText('Send a postcard');
  });

  // 16 Dec 2026, the user's wish: every loading look at the foot of the page, each running on a
  // loop, with where it's used
  test('the loading section draws every loading look, each running on a loop', async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await page.goto('/dev/design-lab');
    const loaders = page.locator('section[aria-labelledby="lab-loaders"] [data-lab-loader]');
    await expect(loaders).toHaveCount(9);
    await expect(loaders.first().getByRole('heading', { level: 3 })).toHaveText('1. The map’s loading screen');
    for (let i = 0; i < 9; i++) expect(await loaders.nth(i).locator('[data-lab-used-on] li').count()).toBeGreaterThan(0);

    // The map's screen keeps pressing stamps, then starts a new load
    const map = page.locator('[data-lab-loader="map"]');
    await map.scrollIntoViewIfNeeded();
    const stamps = map.locator('[data-loading-stamps] > *');
    const pressed = await stamps.count();
    await expect.poll(() => stamps.count()).toBeGreaterThan(pressed);

    // The bars fill
    const video = page.locator('[data-lab-loader="video"] [role="progressbar"]');
    const first = Number(await video.getAttribute('aria-valuenow'));
    await expect.poll(async () => Number(await video.getAttribute('aria-valuenow'))).not.toBe(first);

    await expect(map.locator('[data-lab-map-loading]')).toHaveAttribute('data-lab-map-loading', '1', { timeout: 20_000 });
    expect(errors).toEqual([]);
  });

  // 17 Dec 2026, the user's wish: "a new section between the buttons and the loading spinners ...
  // we will be working on the selector tabs ... check of any others and label them", and "give
  // these sections more of a clear gap"
  test('the tabs, between the buttons and the loading, drawn as on the site, nothing running off a phone', { tag: '@phone' }, async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    // No panel has these tabs since the Strings panel's redesign (19 Dec 2026: a dropdown), so the
    // lab's are looked at alone: the chosen one's layers differ from the other's
    const looksOf = (tab) =>
      tab.evaluate((el) => {
        const s = getComputedStyle(el);
        const edge = getComputedStyle(el.querySelector('[data-tab-edge]'));
        const paper = getComputedStyle(el.querySelector('[data-tab-paper]'));
        return [edge.backgroundColor, edge.clipPath, paper.backgroundColor, paper.backgroundImage, s.color, s.fontFamily, s.textTransform, s.height];
      });

    await page.goto('/dev/design-lab');
    await expect(page.getByRole('heading', { level: 2, name: 'Tabs', exact: true })).toBeVisible();
    const order = await page.locator('main section[aria-labelledby^="lab-"]').evaluateAll((sections) => sections.map((s) => s.getAttribute('aria-labelledby')));
    expect(order).toEqual(['lab-albums', 'lab-actions', 'lab-tabs', 'lab-side-tabs', 'lab-more-tabs', 'lab-loaders', 'lab-cards']);
    const section = page.locator('section[aria-labelledby="lab-tabs"]');
    await expect(section.getByRole('heading', { level: 2 })).toHaveText('Tabs');
    const types = section.locator('[data-lab-tab]');
    await expect(types).toHaveCount(10);
    await expect(types.first().getByRole('heading', { level: 3 })).toHaveText('1. Panel tabs');
    await expect(types.nth(1).getByRole('heading', { level: 3 })).toHaveText('2. Settings’ list');
    await expect(types.nth(2).getByRole('heading', { level: 3 })).toHaveText('3. Life’s One Shots’ chapters');
    for (let i = 0; i < 10; i++) expect(await types.nth(i).locator('[data-lab-used-on] li').count()).toBeGreaterThan(0);

    // The site's PanelTabs: one height, the chosen one in its own colours
    const panel = types.first();
    const [chosen, other] = [await looksOf(panel.getByRole('tab', { name: 'Visited' })), await looksOf(panel.getByRole('tab', { name: 'Planned' }))];
    expect(chosen[7]).toBe(other[7]);
    expect(chosen[2]).not.toBe(other[2]);
    // And work as tabs
    await panel.getByRole('tab', { name: 'Visited' }).focus();
    await page.keyboard.press('ArrowRight');
    await expect(panel.getByRole('tab', { name: 'Planned' })).toHaveAttribute('aria-selected', 'true');
    await expect(panel.getByRole('tab', { name: 'Planned' })).toBeFocused();
    // Settings' list down its side (18 Dec 2026)
    await types.nth(1).getByRole('button', { name: 'Plan', exact: true }).click();
    await expect(types.nth(1).getByRole('button', { name: 'Plan', exact: true })).toHaveAttribute('aria-current', 'true');
    // A country's trip albums (the photo album's views until 17 Dec 2026, a dropdown since)
    await types.nth(3).getByRole('button', { name: 'Italian summer (7)' }).click();
    await expect(types.nth(3).getByRole('button', { name: 'Italian summer (7)' })).toHaveAttribute('aria-pressed', 'true');
    // The photo album's list down its side
    await types.nth(4).locator('[data-album-sidebar] button').nth(3).click();
    await expect(types.nth(4).locator('[data-album-sidebar] button').nth(3)).toHaveAttribute('aria-current', 'true');

    // A gold rule between every two sections, with room either side
    const dividers = page.locator('main [data-lab-divider]');
    await expect(dividers).toHaveCount(6);
    const room = await dividers.first().evaluate((el) => {
      const before = el.previousElementSibling.getBoundingClientRect();
      const after = el.nextElementSibling.getBoundingClientRect();
      return after.top - before.bottom;
    });
    expect(room).toBeGreaterThanOrEqual(120);

    // At a phone's width every row stays inside its ground
    await page.getByLabel('As wide as a phone').check();
    const spilling = await section.locator('.atlas-card, .bucket-section').evaluateAll((grounds) =>
      grounds.filter((ground) => ground.scrollWidth > ground.clientWidth + 1).map((ground) => ground.closest('[data-lab-tab]').getAttribute('data-lab-tab')),
    );
    expect(spilling).toEqual([]);
    expect(errors).toEqual([]);
  });

  // 17 Dec 2026, the user's wishes: "the same tab design we have on the close windows button of
  // the menu on the map page", "tabs at the top all equal height", nothing round what they show
  test('the new tabs: the menu tab stood up, one height, apart, the joined one over the rule, nothing off a phone', { tag: '@phone' }, async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await page.goto('/dev/design-lab');
    const designs = page.locator('section[aria-labelledby="lab-side-tabs"] [data-lab-side]');
    await expect(designs).toHaveCount(7);
    // The one on the site, marked
    await expect(designs.last().getByRole('heading', { level: 3 })).toHaveText('7. Filling the width, burgundy for the chosen one (now)');
    await expect(designs.first().getByRole('heading', { level: 3 })).toHaveText('1. The menu tab, the chosen one joined');
    await expect(page.locator('#lab-folder-tabs')).toHaveCount(0);

    // Cut to the menu tab's outline, in its own edge and paper
    const row = designs.first().getByRole('tablist', { name: 'Settings' });
    await row.scrollIntoViewIfNeeded();
    const looks = await row.getByRole('tab').first().evaluate((tab) => ({
      clip: getComputedStyle(tab.querySelector('[data-tab-edge]')).clipPath,
      edge: getComputedStyle(tab.querySelector('[data-tab-edge]')).backgroundColor,
      paper: getComputedStyle(tab.querySelector('[data-tab-paper]')).backgroundColor,
    }));
    expect(looks.clip).toMatch(/^shape\(/);
    const tokens = await page.evaluate(() => {
      const probe = document.createElement('span');
      probe.className = 'atlas-paperwork bg-poster-brown';
      document.querySelector('main').append(probe);
      const colour = getComputedStyle(probe).backgroundColor;
      probe.remove();
      return colour;
    });
    expect(looks.edge).toBe(tokens);

    // Every tab in each row one height, side by side, never overlapping
    for (let i = 0; i < 7; i++) {
      for (const name of ['Settings', 'Life’s One Shots']) {
        const boxes = await designs.nth(i).getByRole('tablist', { name }).getByRole('tab').evaluateAll((els) => els.map((el) => el.getBoundingClientRect().toJSON()));
        expect(new Set(boxes.map((b) => b.height)).size).toBe(1);
        for (let j = 1; j < boxes.length; j++) expect(boxes[j].left).toBeGreaterThanOrEqual(boxes[j - 1].right);
      }
    }

    // Joined: the chosen tab's paper reaches down over the rule; the others' stop on it
    const gap = (n) =>
      row.getByRole('tab').nth(n).evaluate((tab) => {
        const paper = tab.querySelector('[data-tab-paper]').getBoundingClientRect();
        return Math.round((tab.getBoundingClientRect().bottom - paper.bottom) * 10) / 10;
      });
    await expect.poll(() => gap(0)).toBe(0);
    await expect.poll(() => gap(1)).toBe(1.5);
    await row.getByRole('tab').nth(1).click();
    await expect.poll(() => gap(1)).toBe(0);
    await expect.poll(() => gap(0)).toBe(1.5);
    await page.keyboard.press('ArrowLeft');
    await expect(row.getByRole('tab').first()).toHaveAttribute('aria-selected', 'true');
    await expect(row.getByRole('tab').first()).toBeFocused();

    // At a phone's width every design stays inside its card (a row too wide scrolls inside it)
    await page.getByLabel('As wide as a phone').check();
    const spilling = await page.locator('[data-lab-side] > .atlas-card').evaluateAll((cards) =>
      cards.filter((card) => card.scrollWidth > card.clientWidth + 1).map((card) => card.parentElement.getAttribute('data-lab-side')),
    );
    expect(spilling).toEqual([]);
    expect(errors).toEqual([]);
  });

  // 17 Dec 2026, the user's wish: "design some more options and add them to the design page. dont
  // delete old designs just add new ones"
  test('more new tabs: twelve more, numbered on, each row one height, its shapes drawn, nothing off a phone', { tag: '@phone' }, async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await page.goto('/dev/design-lab');
    const section = page.locator('section[aria-labelledby="lab-more-tabs"]');
    await expect(section.getByRole('heading', { level: 2 })).toHaveText('More new tabs');
    const designs = section.locator('[data-lab-more]');
    await expect(designs).toHaveCount(12);
    await expect(designs.first().getByRole('heading', { level: 3 })).toHaveText('8. A gold line under the chosen one');
    await expect(designs.last().getByRole('heading', { level: 3 })).toHaveText('19. Postage stamps');
    // The first seven still there
    await expect(page.locator('[data-lab-side]')).toHaveCount(7);

    // Every tab in each row one height, side by side, never overlapping (laid out, as the chosen
    // stamp is tilted). A pixel's give: tabs sharing a row's width are 368.66px each, and
    // offsetLeft and offsetWidth, each rounded on its own, made two that touch overlap by one
    // (19 Dec 2026)
    for (let i = 0; i < 12; i++) {
      for (const name of ['Settings', 'Life’s One Shots']) {
        const boxes = await designs
          .nth(i)
          .getByRole('tablist', { name })
          .getByRole('tab')
          .evaluateAll((els) => els.map((el) => ({ height: el.offsetHeight, left: el.offsetLeft, right: el.offsetLeft + el.offsetWidth })));
        expect(new Set(boxes.map((b) => b.height)).size).toBe(1);
        for (let j = 1; j < boxes.length; j++) expect(boxes[j].left).toBeGreaterThanOrEqual(boxes[j - 1].right - 1);
      }
    }

    // The ticket's notches and the postage stamp's perforations are masks the browser draws
    const maskOf = (id) =>
      section.locator(`[data-lab-more="${id}"] [role="tab"]`).first().evaluate((el) => getComputedStyle(el).maskImage || getComputedStyle(el).webkitMaskImage);
    expect(await maskOf('tickets')).toContain('radial-gradient');
    expect(await maskOf('postage')).toContain('radial-gradient');

    // A press and the arrow keys choose; the plane flies to the chosen stop
    const flight = section.locator('[data-lab-more="flight"]').getByRole('tablist', { name: 'Life’s One Shots' });
    await flight.scrollIntoViewIfNeeded();
    await flight.getByRole('tab').nth(2).click();
    await expect(flight.getByRole('tab').nth(2)).toHaveAttribute('aria-selected', 'true');
    await expect(flight.getByRole('tab').nth(2).locator('[data-more-mark] svg')).toHaveCount(1);
    await expect(flight.getByRole('tab').first().locator('[data-more-mark] svg')).toHaveCount(0);
    await page.keyboard.press('ArrowRight');
    await expect(flight.getByRole('tab').first()).toHaveAttribute('aria-selected', 'true');
    await expect(flight.getByRole('tab').first()).toBeFocused();

    // At a phone's width every design stays inside its card (a row too wide scrolls inside it)
    await page.getByLabel('As wide as a phone').check();
    const spilling = await section.locator('[data-lab-more] > .atlas-card').evaluateAll((cards) =>
      cards.filter((card) => card.scrollWidth > card.clientWidth + 1).map((card) => card.parentElement.getAttribute('data-lab-more')),
    );
    expect(spilling).toEqual([]);
    expect(errors).toEqual([]);
  });

  // 16 Dec 2026, the user's wish: "change the name from button lab to design lab"
  test('its old address opens it under its new name', async ({ page }) => {
    await page.goto('/dev/button-lab');
    await expect(page).toHaveURL(/\/dev\/design-lab$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Design lab' })).toBeVisible();
    await expect(page).toHaveTitle(/Design Lab/);
  });

  // 16 Dec 2026, the user's wish: "add all those design options to a new section"
  test('the bucket list’s numbers card, sixteen ways on the page’s cream, nothing running off its cream', { tag: '@phone' }, async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await page.goto('/dev/design-lab');
    const section = page.locator('section[aria-labelledby="lab-cards"]');
    await expect(section.getByRole('heading', { level: 2 })).toHaveText('The bucket list’s numbers card');
    const cards = section.locator('[data-lab-card]');
    await expect(cards).toHaveCount(16);
    await expect(cards.first().getByRole('heading', { level: 3 })).toHaveText('1. Stamps and a flight path');
    await expect(cards.nth(3).getByRole('heading', { level: 3 })).toHaveText('4. Tickets on the page (now)');
    await expect(cards.last().getByRole('heading', { level: 3 })).toHaveText('16. Passport cover');

    // Straight on the page's ground, as on the bucket list page (the cream paper in light mode,
    // 17 Dec 2026), Option 4's tickets punched as on the page
    await expect(page.locator('[data-site-page]')).toHaveCSS('background-color', 'rgb(251, 237, 216)'); // --atlas-paper
    for (let i = 0; i < 16; i++) {
      const ground = cards.nth(i).locator('[data-lab-card-ground]');
      expect(await ground.evaluate((el) => getComputedStyle(el).backgroundColor)).toBe('rgba(0, 0, 0, 0)');
      await expect(ground.getByRole('list', { name: 'The list in numbers' })).toContainText('8');
    }
    const ticket = cards.nth(3).locator('.bucket-ticket').first();
    expect(await ticket.evaluate((el) => getComputedStyle(el).maskImage)).toContain('radial-gradient');

    // Every card inside its ground, on a phone too
    const spilling = await section.locator('[data-lab-card-ground]').evaluateAll((grounds) =>
      grounds.filter((ground) => ground.scrollWidth > ground.clientWidth + 1).map((ground) => ground.closest('[data-lab-card]').getAttribute('data-lab-card')),
    );
    expect(spilling).toEqual([]);

    // Its buttons work as on the page: the map opens with the bucket list's panel
    await cards.nth(1).getByRole('link', { name: 'View on map' }).click();
    await expect(page).toHaveURL(/\/map$/);
    await expect(page.locator('[data-bucket-panel]')).toBeVisible({ timeout: 30_000 });
    expect(errors).toEqual([]);
  });
});
