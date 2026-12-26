import { test, expect } from './fixtures.js';

// 24 Dec 2026, the user's wishes after a sweep of every page at seven screen sizes (320 to 2560px):
// nothing runs past a narrow phone, each thing shrunk only as far as it must and back to its own
// size as soon as it fits, and nothing squeezed on a 1024px screen
// A page's first opening on the dev server waits for its code: past the suite's 10 s on a busy
// machine, so the 30 s the map's tests allow
const PAGE_MS = 30_000;
const sideways = (page) => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
const titleSize = (page) => page.locator('h1').first().evaluate((h1) => parseFloat(getComputedStyle(h1).fontSize));
// Every element under `selector` whose words run out of its box
const spills = (page, selector) =>
  page.locator(selector).evaluateAll((els) => els.filter((el) => el.scrollWidth > el.clientWidth + 1).map((el) => el.textContent.trim()));

test.describe('Screen sizes', () => {
  test('a title steps down a size on a 320px phone, so the page never runs past the screen, and is back as soon as it fits', async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 640 });
    const pages = [
      ['/account', 'Your account', 36],
      ['/admin?mockRole=ADMIN', 'Admin Dashboard', 30],
      ['/import', 'Bring your travels from Polarsteps', 30],
    ];
    for (const [path, heading, size] of pages) {
      await page.goto(path);
      await expect(page.getByRole('heading', { level: 1, name: heading })).toBeVisible({ timeout: PAGE_MS });
      expect(await sideways(page), path).toBe(0);
      expect(await titleSize(page), path).toBe(size);
    }
    // The title card's own size from 360px, the account's from 350px
    await page.setViewportSize({ width: 360, height: 640 });
    expect(await titleSize(page)).toBe(36);
    expect(await sideways(page)).toBe(0);
    await page.goto('/account');
    await page.setViewportSize({ width: 350, height: 640 });
    await expect(page.getByRole('heading', { level: 1, name: 'Your account' })).toBeVisible({ timeout: PAGE_MS });
    expect(await titleSize(page)).toBe(48);
    expect(await sideways(page)).toBe(0);
  });

  test('the plan cards’ rows fit on a 320px phone, at their own sizes from 350px', async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 640 });
    await page.goto('/account');
    const rows = page.locator('[data-plan-fields] > div');
    await expect(rows.first()).toBeAttached({ timeout: PAGE_MS });
    // Each label and its value side by side, the label never running into the value
    const clear = () =>
      rows.evaluateAll((divs) =>
        divs.filter((row) => {
          const label = row.querySelector('dt');
          return label.scrollWidth > label.clientWidth + 1;
        }).map((row) => row.textContent),
      );
    expect(await clear()).toEqual([]);
    // A size smaller to 349px ("Photos kept as" beside Economy's "Print copies" fits at its own from
    // 345, 25 Dec 2026), then its own
    for (const width of [340, 345, 350]) {
      await page.setViewportSize({ width, height: 640 });
      expect(await clear(), `${width}px`).toEqual([]);
    }
    const sizes = await rows.first().evaluate((row) => [row.querySelector('dt'), row.querySelector('dd')].map((el) => getComputedStyle(el).fontSize));
    expect(sizes).toEqual(['11px', '14px']);
  });

  test('a month page’s month pills step down a size on a 320px phone, each name clear of its arrow, and are back from 360px', async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 640 });
    await page.goto('/where-to-go/march');
    const pills = page.locator('section[data-month-nav] li > *');
    await expect(pills).toHaveCount(12, { timeout: PAGE_MS });
    const looks = () =>
      pills.evaluateAll((items) =>
        items.map((pill) => {
          const range = document.createRange();
          range.selectNodeContents(pill.tagName === 'A' ? pill.firstElementChild : pill.firstChild);
          return { name: pill.textContent, size: getComputedStyle(pill).fontSize, clear: range.getBoundingClientRect().right < pill.querySelector('svg').getBoundingClientRect().left };
        }),
      );
    for (const look of await looks()) {
      expect(look.size, look.name).toBe('12px');
      expect(look.clear, look.name).toBe(true);
    }
    await page.setViewportSize({ width: 360, height: 640 });
    for (const look of await looks()) {
      expect(look.size, look.name).toBe('14px');
      expect(look.clear, look.name).toBe(true);
    }
  });

  test('the plans’ names fit their columns on a 320px phone, at their own size from about 385px', async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 640 });
    await page.goto('/pricing');
    const names = '[data-compare-plan] > span:first-child, [data-compare-heading] span span';
    await expect(page.locator('[data-compare-plan]')).toHaveCount(3, { timeout: PAGE_MS });
    expect(await spills(page, names)).toEqual([]);
    await page.setViewportSize({ width: 390, height: 844 });
    const sizes = await page.locator(names).evaluateAll((els) => els.map((el) => getComputedStyle(el).fontSize));
    expect(new Set(sizes)).toEqual(new Set(['11.2px']));
  });

  test('a guide’s month pills say three letters, clear of their arrows, on a 1024px tablet', async ({ page }) => {
    await page.setViewportSize({ width: 1024, height: 768 });
    await page.goto('/travel/oceania/australia');
    const pills = page.getByRole('navigation', { name: 'Where to go, month by month' }).getByRole('link');
    await expect(pills.first()).toBeVisible({ timeout: PAGE_MS });
    const looks = await pills.evaluateAll((links) =>
      links.map((a) => {
        const words = a.querySelector('span').getBoundingClientRect();
        const arrow = a.querySelector('svg').getBoundingClientRect();
        return { text: a.querySelector('span').textContent, label: a.getAttribute('aria-label'), clear: words.right <= arrow.left };
      }),
    );
    expect(looks.length).toBeGreaterThan(0);
    for (const look of looks) {
      expect(look.text).toHaveLength(3);
      expect(look.label.startsWith(look.text)).toBe(true);
      expect(look.clear, look.label).toBe(true);
    }
  });

  test('the About page’s three cards sit closer below lg, so their labels fit, and a third closer from xl', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.goto('/about');
    const gap = () => page.locator('[data-about-group]').first().evaluate((card) => getComputedStyle(card.closest('ul')).columnGap);
    await expect(page.locator('[data-about-group]')).toHaveCount(3, { timeout: PAGE_MS });
    expect(await gap()).toBe('8px');
    expect(await spills(page, '[data-about-group-head] *')).toEqual([]);
    await page.setViewportSize({ width: 1024, height: 768 });
    expect(await gap()).toBe('24px');
    await page.setViewportSize({ width: 1280, height: 800 });
    expect(await gap()).toBe('16px');
  });

  test('the country finder’s letters take two rows from lg, A to M over N to Z, each letter inside its button', async ({ page }) => {
    await page.setViewportSize({ width: 1024, height: 768 });
    await page.goto('/travel');
    await expect(page.locator('[data-letter="Z"]')).toBeVisible({ timeout: PAGE_MS });
    const top = (value) => page.locator(`[data-letter="${value}"]`).evaluate((el) => Math.round(el.getBoundingClientRect().top));
    const first = await top('all');
    expect(await top('M')).toBe(first);
    const second = await top('N');
    expect(second).toBeGreaterThan(first);
    expect(await top('Z')).toBe(second);
    expect(await spills(page, '[data-letter]')).toEqual([]);
  });

  test('the account’s cards take the whole width beside the index until xl', async ({ page }) => {
    await page.setViewportSize({ width: 1075, height: 824 });
    await page.goto('/account');
    await expect(page.getByRole('heading', { level: 1, name: 'Your account' })).toBeVisible({ timeout: PAGE_MS });
    const width = (selector) => page.locator(selector).evaluate((el) => el.getBoundingClientRect().width);
    // 1075 less the page's edges, the index and the gap: about 680px (three quarters left 440)
    expect(await width('[data-account-cards]')).toBeGreaterThan(640);
    await page.setViewportSize({ width: 1440, height: 900 });
    const [layout, main] = [await width('[data-account-layout]'), await width('#main-content')];
    expect(layout).toBeLessThan(main * 0.8);
  });
});
