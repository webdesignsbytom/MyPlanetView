import { createRequire } from 'node:module';
import { test, expect, goInApp, openMap, signOut } from './fixtures.js';

// The pages' accessibility, checked by axe-core against WCAG 2.2 AA (26 Nov 2026, the
// audit: cream lettering on the poster red, gold on the deep red, red words on paper, links
// told apart by colour alone and an unnamed file input; the launch checklist wants
// Lighthouse's accessibility score at 95 or more). Mock mode signs the test user in.

const AXE_SCRIPT = createRequire(import.meta.url).resolve('axe-core/axe.min.js');

// A page's fourth item: decoration hidden for the check. The home page's world map (styles/
// home.css) is layers masked to the countries' shapes, which axe can't see, so it read each as a
// box of its colour behind the words (26 Dec 2026: "contrast 1.31" against a blend of every
// layer). It counted only once the leather picture under it went, as axe skips text over a
// picture. The words sit on the navy, clear of the coloured countries (a picture of it, that day).
const PAGES = [
  ['home', '/', 'h1', '.home-world'],
  ['about', '/about', 'h1'],
  ['FAQ', '/faq', 'h1'],
  ['pricing', '/pricing', '[data-current-plan]'],
  ['forgot password', '/forgot-password', 'h1'],
  ['countries', '/travel', '[data-country-finder]'],
  ['a country guide', '/travel/asia/japan', 'h1'],
  ['a month', '/where-to-go/january', 'h1'],
  ['challenges', '/challenges', 'h1'],
  ['gifts', '/gifts', 'h1'],
  // The bucket list's own page (10 Dec 2026): the list, its progress and the form
  ['bucket list', '/bucket-list', '[data-bucket-row]'],
  // The scrapbook page (15 Dec 2026): its little cards and the grey grid still to see (its pages: below)
  // The print shop (11 Dec 2026, HISTORY.md job 20): its products, and your orders
  ['print shop', '/shop', '[data-shop-from]'],
  ['print shop orders', '/shop/orders', '[data-shop-order-item]'],
  // A product's own page (19 Dec 2026, its redesign: the buying card, sizes and prices, questions)
  ['print shop product', '/shop/framed-poster', '[data-shop-price]'],
  // Indexed pages not checked before (31 Dec 2026, the audit's TST-3), dark mode below
  ['contact', '/contact', 'h1'],
  ['user agreements', '/user-agreements', 'h1'],
  ['a continent', '/travel/europe', 'h1'],
];
// Those three in dark mode too (cream cards on the navy)
const DARK_PAGES = PAGES.filter(([name]) => ['contact', 'user agreements', 'a continent'].includes(name));

/** Every WCAG A and AA problem axe finds on the page (or in the element `within` selects), one line each. */
async function problems(page, within = null) {
  if (!(await page.evaluate(() => Boolean(window.axe)))) await page.addScriptTag({ path: AXE_SCRIPT });
  return page.evaluate(async (selector) => {
    // eslint-disable-next-line no-undef
    const result = await axe.run(selector ? document.querySelector(selector) : document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] }, resultTypes: ['violations'] });
    return result.violations.flatMap((v) => v.nodes.map((node) => `${v.id}: ${node.target.join(' ')} (${node.failureSummary?.split('\n')[1]?.trim() ?? ''})`));
  }, within);
}

test.describe('Accessibility', () => {
  for (const [name, path, ready, decoration] of PAGES) {
    test(`the ${name} page has no WCAG AA problems`, { tag: '@phone' }, async ({ page }) => {
      await page.goto(path);
      await expect(page.locator(ready).first()).toBeVisible();
      await page.waitForLoadState('networkidle');
      if (decoration) await page.addStyleTag({ content: `${decoration} { visibility: hidden !important; }` });
      // Checked again until the page has settled: a lasting problem still fails, a moment of
      // one doesn't (CI, 27 Nov 2026: a nav tab measured over the frame's red as it drew)
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    });
  }

  // The 404 (19 Dec 2026, its wrong-gate card): in light mode (a navy card on the cream paper)
  // and dark (a cream card on the navy), its gate sign navy in both
  for (const colorScheme of ['light', 'dark']) {
    test(`the 404 page in ${colorScheme} mode has no WCAG AA problems`, { tag: '@phone' }, async ({ page }) => {
      await page.emulateMedia({ colorScheme });
      await page.goto('/no-such-page-here');
      await expect(page.locator('[data-gate-sign]')).toBeVisible();
      await page.waitForLoadState('networkidle');
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    });
  }

  for (const [name, path, ready] of DARK_PAGES) {
    test(`the ${name} page in dark mode has no WCAG AA problems`, { tag: '@phone' }, async ({ page }) => {
      await page.emulateMedia({ colorScheme: 'dark' });
      await page.goto(path);
      await expect(page.locator(ready).first()).toBeVisible();
      await page.waitForLoadState('networkidle');
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    });
  }

  // A print shop product (19 Dec 2026, its redesign) in dark mode too: cream cards on the navy
  test('a print shop product in dark mode has no WCAG AA problems', { tag: '@phone' }, async ({ page }) => {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.goto('/shop/framed-poster');
    await expect(page.locator('[data-shop-price]')).toBeVisible();
    await page.waitForLoadState('networkidle');
    await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
  });

  // A country guide (19 Dec 2026, its new look: its words straight on the page's ground, a few
  // things on cards), in dark mode too (the light one is in PAGES)
  test('a country guide in dark mode has no WCAG AA problems', { tag: '@phone' }, async ({ page }) => {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.goto('/travel/asia/japan');
    await expect(page.locator('[data-guide-hero] h1')).toBeVisible();
    await page.waitForLoadState('networkidle');
    await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
  });

  // The account page (19 Dec 2026, its redesign): its top on the page's paper, the index down the
  // side (navy on light mode's cream, cream on dark mode's navy; a dropdown on a phone) and the
  // cards, in both modes
  for (const colorScheme of ['light', 'dark']) {
    test(`the account page in ${colorScheme} mode has no WCAG AA problems`, { tag: '@phone' }, async ({ page }) => {
      await page.emulateMedia({ colorScheme });
      await page.goto('/account');
      await expect(page.locator('[data-account-header]')).toBeVisible();
      await expect(page.locator('[data-section-icon]').first()).toBeVisible();
      await page.waitForLoadState('networkidle');
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    });
  }

  // The daily landmark (9 Dec 2026), while it's played and once it's won (landmark #1 is in
  // Finland); its models' list takes a while on the dev server
  test('the daily landmark has no WCAG AA problems, playing or finished', { tag: '@phone' }, async ({ page }) => {
    await page.clock.setFixedTime(new Date('2026-12-09T12:00:00Z'));
    await page.goto('/daily-landmark-game');
    await expect(page.locator('[data-daily-guess-form]')).toBeVisible({ timeout: 60_000 });
    await page.waitForLoadState('networkidle');
    await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    await page.getByRole('combobox', { name: 'Which country is it in?' }).fill('Finland');
    await page.getByRole('button', { name: 'Guess', exact: true }).click();
    await expect(page.locator('[data-daily-about] [data-daily-mark]')).toBeVisible({ timeout: 30_000 });
    await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
  });

  // The daily landmark's game history (20 Dec 2026, restyled as tickets): a game won, one lost
  // and one left unfinished, kept in this browser, in light and dark mode
  for (const colorScheme of ['light', 'dark']) {
    test(`the daily landmark’s game history in ${colorScheme} mode has no WCAG AA problems`, { tag: '@phone' }, async ({ page }) => {
      await page.emulateMedia({ colorScheme });
      await page.addInitScript(() => {
        const miss = (code, km, direction) => ({ code, correct: false, km, direction });
        const days = {
          1: { guesses: [miss('SE', 400, 'E'), { code: 'FI', correct: true, km: 0, direction: null }], result: 'won' },
          2: { guesses: [miss('BR', 15000, 'NE'), miss('IN', 3500, 'NE'), miss('CN', 2500, 'N'), miss('KZ', 1500, 'E'), miss('RU', 900, 'S'), miss('KR', 2000, 'W')], result: 'lost' },
          3: { guesses: [miss('DE', 1800, 'NE')], result: null },
        };
        localStorage.setItem('mpv:dailyLandmark', JSON.stringify({ days }));
      });
      await page.clock.setFixedTime(new Date('2026-12-12T12:00:00Z'));
      await page.goto('/daily-landmark-game');
      const history = page.locator('[data-daily-history]');
      await expect(history.locator('[data-daily-history-item]')).toHaveCount(3, { timeout: 60_000 });
      await history.scrollIntoViewIfNeeded();
      await page.waitForLoadState('networkidle');
      await expect.poll(() => problems(page, '[data-daily-history]'), { timeout: 15_000 }).toEqual([]);
    });
  }

  // The scrapbook page (15 Dec 2026): the book picker of its first visit (24 Dec 2026), then in each
  // of the four books (their search, sort and page bars drawn in it) the whole page with its little
  // cards, a country's page and a landmark's open with their photos drawn; its models' list takes
  // a while on the dev server
  test('the scrapbook page has no WCAG AA problems: the book picker, then each book’s cards and pages', { tag: '@phone' }, async ({ page }) => {
    test.slow();
    await page.goto('/scrapbook');
    const picker = page.locator('[data-scrap-book-picker]');
    await expect(picker.locator('[data-scrap-picker-book]').first()).toBeVisible({ timeout: 30_000 });
    await page.waitForLoadState('networkidle');
    await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    const next = page.getByRole('navigation', { name: 'Scrapbook pages' }).first().getByRole('button', { name: 'Next page' });
    for (const [id, name] of [
      ['collage', 'Rose collage'],
      ['journal', 'Kraft journal'],
      ['night', 'Black album'],
      ['keepsake', 'Ivory keepsake'],
    ]) {
      if (!(await picker.count())) await page.locator('[data-scrap-change-book]').click();
      await picker.getByRole('button', { name: `Choose ${name}` }).click();
      await expect(page.locator('[data-scrapbook-seen]')).toHaveAttribute('data-scrap-design', id);
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
      // Its first page, a country's, then the next, a landmark's
      await page.locator('[data-scrapbook-card]').first().click();
      const country = page.locator('[data-country-page]');
      await expect(country).toHaveAttribute('data-design', id);
      await expect(country.locator('[data-sight-prints]')).not.toHaveAttribute('data-sight-prints', 'loading');
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
      await next.click();
      const sight = page.locator('[data-sight-entry]');
      await expect(sight).toHaveCount(1);
      await expect(sight.locator('[data-sight-prints]')).not.toHaveAttribute('data-sight-prints', 'loading');
      await expect.poll(() => problems(page, '[data-sight-entry]'), { timeout: 15_000 }).toEqual([]);
      await page.getByRole('button', { name: 'Back to all pages' }).first().click();
    }
  });

  // Signed out, as mock mode signs the test user in on every load (3 Dec 2026: the first page in
  // the atlas look, cream and gold on green)
  // The bucket list with a thing being changed and another asked about before it's deleted, in
  // light mode (navy cards on the cream paper) and dark (cream cards on the navy; 17 Dec 2026,
  // the user's wish: the bucket list's two looks became every page's two modes)
  for (const colorScheme of ['light', 'dark']) {
    test(`the bucket list in ${colorScheme} mode has no WCAG AA problems while a thing is changed or deleted`, { tag: '@phone' }, async ({ page }) => {
      await page.emulateMedia({ colorScheme });
      await page.goto('/bucket-list');
      await expect(page.locator('[data-bucket-row]').first()).toBeVisible();
      await page.getByRole('button', { name: 'Edit Swim with dolphins' }).click();
      await expect(page.getByRole('form', { name: 'Change Swim with dolphins' })).toBeVisible();
      await page.getByRole('button', { name: 'Delete Fly in a hot-air balloon' }).click();
      await expect(page.getByRole('dialog', { name: 'Delete this from the list?' })).toBeVisible();
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    });
  }

  // A map's trips page (21 Dec 2026, the user's wish): its tickets on the cream paper and on the navy
  for (const colorScheme of ['light', 'dark']) {
    test(`a map’s trips page in ${colorScheme} mode has no WCAG AA problems`, { tag: '@phone' }, async ({ page }) => {
      await page.emulateMedia({ colorScheme });
      await page.goto('/maps/map-home/trips');
      await expect(page.locator('[data-map-trip]').first()).toBeVisible({ timeout: 30_000 });
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    });
  }

  // A print shop product with a photo chosen, its sizes judged, and the printer's price shown
  test('a print shop product has no WCAG AA problems with a photo and a price', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/shop/poster');
    await expect(page.locator('[data-shop-photo="none"]')).toBeVisible();
    const photo = await page.evaluate(() => {
      const canvas = document.createElement('canvas');
      canvas.width = 3000;
      canvas.height = 2000;
      const ctx = canvas.getContext('2d');
      ctx.fillStyle = 'rgb(40, 110, 170)';
      ctx.fillRect(0, 0, 3000, 2000);
      return canvas.toDataURL('image/jpeg', 0.7).split(',')[1];
    });
    await page.locator('[data-shop-photo-input]').setInputFiles({ name: 'sea.jpg', mimeType: 'image/jpeg', buffer: Buffer.from(photo, 'base64') });
    await expect(page.locator('[data-shop-preview]')).toHaveAttribute('data-shop-preview', 'drawn', { timeout: 45_000 });
    const order = page.locator('[data-shop-order]');
    await order.locator('input[autocomplete="shipping name"]').fill('Gran');
    await order.locator('input[autocomplete="shipping address-line1"]').fill('12 Harbour Row');
    await order.locator('input[autocomplete="shipping address-level2"]').fill('Whitby');
    await order.getByLabel(/^Country/).selectOption('GB');
    await order.getByRole('button', { name: 'See the price' }).click();
    await expect(order.locator('[data-shop-quote]')).toBeVisible();
    await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
  });

  // Signed out, as anyone signed in is sent on to their map (16 Dec 2026)
  for (const [name, path, heading] of [
    ['login', '/login', 'Welcome back'],
    ['sign-up', '/sign-up', 'Join My Planet View'],
  ]) {
    test(`the ${name} page has no WCAG AA problems`, { tag: '@phone' }, async ({ page }) => {
      await signOut(page);
      await goInApp(page, path);
      await expect(page.getByRole('heading', { level: 1, name: heading })).toBeVisible();
      await page.waitForLoadState('networkidle');
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    });
  }

  // The map's keyboard shortcuts (13 Dec 2026): their list and "Go to a country", each dialog on
  // its own (the map page itself isn't checked here); wide screens, as phones have no keyboard
  test('the keyboard shortcuts’ list and Go to a country have no WCAG AA problems', async ({ page }) => {
    await openMap(page);
    const dialog = '[role="dialog"][aria-modal="true"]';
    await page.keyboard.press('?');
    await expect(page.locator('[data-shortcuts-table]')).toBeVisible();
    await expect.poll(() => problems(page, dialog), { timeout: 15_000 }).toEqual([]);
    await page.keyboard.press('Escape');
    await expect(page.locator('[data-shortcuts-table]')).toHaveCount(0);
    await page.keyboard.press('/');
    await expect(page.getByRole('combobox', { name: 'Country or its code' })).toBeFocused();
    await page.keyboard.type('ital');
    await page.keyboard.press('ArrowDown');
    await expect(page.locator('[data-go-to-option="IT"]')).toHaveAttribute('aria-selected', 'true');
    await expect.poll(() => problems(page, dialog), { timeout: 15_000 }).toEqual([]);
  });

  test('the links inside sentences are underlined, not told apart by colour alone', async ({ page }) => {
    await page.goto('/forgot-password');
    const link = page.getByRole('link', { name: 'Go to login page' });
    await expect(link).toBeVisible();
    expect(await link.evaluate((el) => getComputedStyle(el).textDecorationLine)).toContain('underline');
  });

  test('the avatar’s file input is named and left out of the Tab order', async ({ page }) => {
    await page.goto('/account');
    const input = page.locator('#avatar-file');
    await expect(input).toHaveAttribute('aria-label', 'Choose an avatar picture');
    await expect(input).toHaveAttribute('tabindex', '-1');
  });
});
