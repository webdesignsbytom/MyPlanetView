import { test, expect } from '@playwright/test';
import {
  ABOUT_PAGE_URL,
  CONTACT_PAGE_URL,
  DAILY_LANDMARK_PAGE_URL,
  FAQ_PAGE_URL,
  FORGOT_PASS_PAGE_URL,
  HOME_PAGE_URL,
  LEGAL_AGREEMENTS_PAGE_URL,
  LOGIN_PAGE_URL,
  PRICING_PAGE_URL,
  SIGN_UP_PAGE_URL,
  TRAVEL_PAGE_URL,
  UNSUBSCRIBE_PAGE_URL,
} from '../../src/utils/constants/routes.js';

// A build's two stylesheets (scripts/lib/siteSheets.mjs; 31 Dec 2026, the audit's SPD-3): a public
// page draws with the public pages' sheet alone and must look exactly as it does with the full one on
// top, which is how it looks once an app page has been opened; an app page opened from it adds the
// full one first, once; the app shell links the full one.

// Opened from the home page, as a visitor clicking through would
const PUBLIC_PAGES = [
  ABOUT_PAGE_URL,
  FAQ_PAGE_URL,
  PRICING_PAGE_URL,
  CONTACT_PAGE_URL,
  DAILY_LANDMARK_PAGE_URL,
  LEGAL_AGREEMENTS_PAGE_URL,
  TRAVEL_PAGE_URL,
  LOGIN_PAGE_URL,
  SIGN_UP_PAGE_URL,
  FORGOT_PASS_PAGE_URL,
  '/no-such-page',
];

// Only the site itself: no API, no outside pictures, so a page settles the same way every time
test.beforeEach(async ({ page, baseURL }) => {
  const site = new URL(baseURL).origin;
  await page.route((url) => url.origin !== site, (route) => route.abort());
});

// The router's own way of moving (no reload), as a link does
const openInApp = async (page, path) => {
  await page.evaluate((to) => {
    window.history.pushState({}, '', to);
    window.dispatchEvent(new PopStateEvent('popstate'));
  }, path);
  await page.waitForFunction((to) => window.location.pathname === to && document.querySelector('#main-content'), path);
};

const settle = async (page) => {
  await page.waitForLoadState('networkidle');
  await page.evaluate(() => document.fonts.ready.then(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)))));
};

// Every element's computed style (and its ::before and ::after), kept in the page under `phase`
const recordStyles = (page, phase) =>
  page.evaluate((name) => {
    const kept = (window.__sheetStyles ??= new Map());
    for (const element of [document.documentElement, ...document.body.querySelectorAll('*')]) {
      const entry = kept.get(element) ?? {};
      entry[`@${name}`] = true;
      for (const pseudo of ['', '::before', '::after']) {
        const style = getComputedStyle(element, pseudo || null);
        if (pseudo && style.content === 'none') continue;
        let text = '';
        for (const property of style) text += `${property}\u0001${style.getPropertyValue(property)}\u0002`;
        entry[pseudo + name] = text;
      }
      kept.set(element, entry);
    }
  }, phase);

// What changed between 'second' and 'full', leaving out what changed by itself between 'first' and
// 'second' (an animation) and a layout's hundredths of a pixel (a length worked out from a box)
const styleChanges = (page) =>
  page.evaluate(() => {
    const parse = (text) => new Map(text.split('\u0002').filter(Boolean).map((pair) => pair.split('\u0001')));
    const NUMBER = /-?\d*\.?\d+(?:e[-+]?\d+)?/gi;
    const same = (a, b) => {
      if (a === b) return true;
      const [x, y] = [a.match(NUMBER) ?? [], b.match(NUMBER) ?? []];
      return a.replace(NUMBER, '#') === b.replace(NUMBER, '#') && x.every((n, at) => Math.abs(Number(n) - Number(y[at])) < 0.5);
    };
    const name = (element) =>
      `${element.tagName.toLowerCase()}${element.id ? `#${element.id}` : ''}${[...element.classList].slice(0, 4).map((c) => `.${c}`).join('')}`;
    const changes = [];
    for (const [element, entry] of window.__sheetStyles) {
      // Only what was on the page from the first reading (not a notice that pops up later)
      if (!element.isConnected || !entry['@first'] || !entry['@second'] || !entry['@full'] || changes.length >= 25) continue;
      for (const pseudo of ['', '::before', '::after']) {
        const [first, second, full] = ['first', 'second', 'full'].map((phase) => entry[pseudo + phase]);
        if (second === full || (first === undefined) !== (second === undefined)) continue;
        if (second === undefined || full === undefined) {
          changes.push(`${name(element)}${pseudo} ${second === undefined ? 'appears' : 'goes'} with the full sheet`);
          continue;
        }
        const [was, still, now] = [first, second, full].map(parse);
        for (const [property, value] of still) {
          if (was.get(property) === value && !same(value, now.get(property) ?? '')) changes.push(`${name(element)}${pseudo} ${property}: ${value} → ${now.get(property)}`);
        }
      }
    }
    return changes.slice(0, 25);
  });

const addFullSheet = (page) =>
  page.evaluate(
    () =>
      new Promise((resolve, reject) => {
        const link = Object.assign(document.createElement('link'), { rel: 'stylesheet', href: document.documentElement.dataset.fullSheet });
        link.crossOrigin = '';
        link.dataset.siteSheet = 'full';
        // The full sheet's own copies of the fonts load from the cache
        link.onload = () => document.fonts.ready.then(() => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        link.onerror = reject;
        document.querySelector('link[data-site-sheet="public"]').after(link);
      }),
  );

const sheets = (page) =>
  page.evaluate(() => ({
    public: document.querySelectorAll('link[data-site-sheet="public"]').length,
    full: document.querySelectorAll('link[data-site-sheet="full"]').length,
    fullAfterPublic: document.querySelector('link[data-site-sheet="public"]')?.nextElementSibling?.dataset.siteSheet === 'full',
  }));

// Animations that end (a stamp landing, a fade in), at their end, so they can't move between two
// readings; the ones that loop are left out by styleChanges
const finishAnimations = (page) =>
  page.evaluate(() => {
    for (const animation of document.getAnimations()) {
      if (Number.isFinite(animation.effect?.getComputedTiming().endTime)) animation.finish();
    }
  });

// Draws the page with the public sheet alone, then with the full one on top: nothing may change
const expectSameWithFullSheet = async (page) => {
  await settle(page);
  expect(await sheets(page)).toMatchObject({ public: 1, full: 0 });
  await finishAnimations(page);
  await recordStyles(page, 'first');
  await page.waitForTimeout(400);
  await recordStyles(page, 'second');
  await addFullSheet(page);
  await finishAnimations(page);
  await recordStyles(page, 'full');
  expect(await styleChanges(page)).toEqual([]);
};

for (const [device, viewport] of [
  ['desktop', { width: 1366, height: 900 }],
  ['phone', { width: 390, height: 844 }],
]) {
  test.describe(`The public pages' stylesheet, ${device}`, () => {
    test.use({ viewport });
    // Every style of every element, three times over: the home page has a lot of them
    test.setTimeout(120_000);

    test('the home page looks the same with the full sheet on top', async ({ page }) => {
      await page.goto(HOME_PAGE_URL);
      await expectSameWithFullSheet(page);
    });

    for (const path of PUBLIC_PAGES) {
      test(`${path} opened from the home page looks the same with the full sheet on top`, async ({ page }) => {
        await page.goto(HOME_PAGE_URL);
        await settle(page);
        await openInApp(page, path);
        await expectSameWithFullSheet(page);
      });
    }
  });
}

test('an app page opened from a public page adds the full sheet once, right after the public one', async ({ page }) => {
  await page.goto(HOME_PAGE_URL);
  await settle(page);
  expect(await sheets(page)).toMatchObject({ public: 1, full: 0 });
  await openInApp(page, UNSUBSCRIBE_PAGE_URL);
  await expect.poll(() => sheets(page)).toEqual({ public: 1, full: 1, fullAfterPublic: true });
  await openInApp(page, ABOUT_PAGE_URL);
  await openInApp(page, UNSUBSCRIBE_PAGE_URL);
  expect(await sheets(page)).toEqual({ public: 1, full: 1, fullAfterPublic: true });
});

test('the app shell links the full sheet and not the public one', async ({ page }) => {
  await page.goto(LOGIN_PAGE_URL);
  await page.locator('#main-content').waitFor({ state: 'attached' });
  expect(await sheets(page)).toMatchObject({ public: 0, full: 1 });
});
