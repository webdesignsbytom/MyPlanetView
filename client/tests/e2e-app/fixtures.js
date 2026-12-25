// Shared set-up for the travel-page tests (playwright.app.config.js). Every test gets a
// fresh browser context, so mock mode seeds its demo data afresh (src/dev/mock/seed.js):
// the test user owns "Charlie & Alex's travels" (8 countries, 2 continents, 16 photos, 3
// trips: two of its own and Tom's stag do, a group trip Alex added; 6 moments, one hidden).
import { test as base, expect } from '@playwright/test';
// Constants
import { COOKIE_POLICY_NAME } from '../../src/utils/constants/constants.js';
import { TIPS_SHOWN_KEY } from '../../src/utils/map/mapTips.js';
import { QUICK_FILL_SHOWN_KEY } from '../../src/utils/map/quickFill.js';
import { WELCOME_SHOWN_KEY } from '../../src/utils/map/welcome.js';
import { LOOK_BACK_SHOWN_KEY } from '../../src/utils/recap/lookBacks.js';
import { MAP_SETTINGS_STORAGE_KEY } from '../../src/utils/map/mapSettings.js';
import { REGION_CODES } from '../../src/utils/map/regionPlaces.js';

// How many regions there are (Bali, the Azores…): the stats say "Regions 1 of <this>"
export const REGION_COUNT = REGION_CODES.length;

export { expect };

export const HOME_MAP = "Charlie & Alex's travels";
// The home page's h1 (21 Dec 2026, the user's message: utils/data/homeData.js homeHero), read as one line
export const HOME_TITLE = 'Your travel photo album on your own world map';
// Seeded maps and codes (seed.js): Sam's map is shared with anyone who has the link
export const SAM_MAP = "Sam's gap year";
export const SAM_SHARE_CODE = 'SAMG-4PYE-AR22';
export const HOME_SHARE_CODE = 'K7QX-M2PA-9RTW';
// Where mock mode keeps its demo data (src/dev/mock/store.js STORE_KEY)
export const MOCK_STORE_KEY = 'mpvMockStore.v7';

export const test = base.extend({
  // The tips the map opens with (MapTipsDialog) cover it, so every test starts as if they'd
  // shown already this visit; mapTips.spec.js turns this on to see them
  mapTips: [false, { option: true }],
  // "Where have you been?" (QuickFillDialog) opens over a new map once, so tests start as if
  // it had shown already this visit; quickFill.spec.js turns this on to see it
  quickFill: [false, { option: true }],
  // The welcome (WelcomeDialog) opens over a new person's map once, so tests start as if it had
  // shown already this visit; welcome.spec.js turns this on to see it
  welcome: [false, { option: true }],
  // The celebration (CelebrationDialog) covers the map after a landmark's first tick or a
  // country's first visit, so tests start with the viewer's setting off (this browser's copy:
  // the mock's profile has none, so it stands); celebration.spec.js turns this on to see it
  celebrations: [false, { option: true }],
  // "Try the Christmas theme" (ChristmasInviteDialog) opens over the owner's map once each
  // December, so tests start as if this December's had shown (the viewer's setting
  // `christmasAsked`, this browser's copy); christmas.spec.js turns this on to see it
  christmasInvite: [false, { option: true }],
  // The looks back at a year (YearRecapDialog's pop-ups: last year's in January, the year since
  // a birthday on it; the test user's is 14 January) open over the map once a visit, so tests
  // start as if this visit's had shown; lookBacks.spec.js turns this on to see them
  lookBacks: [false, { option: true }],
  // The founding members' price (docs/API.md "Founding members' price"): how many of the 250
  // places other people have taken. Tests start with all 250 gone, so every page shows the
  // usual prices; founding.spec.js leaves one
  foundingTaken: [250, { option: true }],
  // The community counts (docs/API.md "Community counts"): countries coloured in on other
  // people's maps. Null leaves the seed's 48,173, so the home and Pricing pages show the line;
  // membersSay.spec.js sets a number
  colouredIn: [null, { option: true }],
  // The test site's sample quotes, reviews and count (src/dev/memberSamples.js) show in
  // development while utils/data/membersSayData.js is empty: tests start with them off, so the
  // pages are as they are; membersSay.spec.js turns them on
  memberSamples: [false, { option: true }],
  // Prices in each visitor's currency (docs/API.md "Prices in your currency"): the currency picked
  // in the browser, so the tests see pounds whatever Playwright's locale and time zone; set only
  // when the page has no pick yet, so a pick a test makes lasts through a reload. Null leaves the
  // browser to guess from its time zone (currency.spec.js)
  currency: ['GBP', { option: true }],

  page: async ({ page, mapTips, quickFill, welcome, celebrations, christmasInvite, lookBacks, foundingTaken, colouredIn, memberSamples, currency }, provide) => {
    // Vite's hot-reload socket, answered here and kept silent: a source file saved during
    // a run would otherwise reload the page in the middle of a test
    // (the app opens no other socket; Vite's is ws://<host>/?token=…)
    await page.routeWebSocket((url) => url.searchParams.has('token'), () => {});

    // A refusal is already on record: no cookie pop-up after 10 s (on a phone it covers the
    // map's toolbar), and no analytics
    await page.addInitScript((key) => {
      try {
        if (!localStorage.getItem(key)) {
          localStorage.setItem(key, JSON.stringify({ analytics: 'denied', version: '1.1.0', timestamp: new Date().toISOString() }));
        }
      } catch {
        // Storage blocked: the pop-up may show, which no test relies on
      }
    }, COOKIE_POLICY_NAME);

    if (!mapTips) {
      await page.addInitScript((key) => {
        try {
          sessionStorage.setItem(key, '1');
        } catch {
          // Storage blocked: the tips may show
        }
      }, TIPS_SHOWN_KEY);
    }
    if (!celebrations) {
      await page.addInitScript((key) => {
        try {
          const saved = JSON.parse(localStorage.getItem(key) || '{}') || {};
          localStorage.setItem(key, JSON.stringify({ ...saved, showCelebrations: false }));
        } catch {
          // Storage blocked: a celebration may show
        }
      }, MAP_SETTINGS_STORAGE_KEY);
    }
    if (!christmasInvite) {
      await page.addInitScript((key) => {
        try {
          const saved = JSON.parse(localStorage.getItem(key) || '{}') || {};
          localStorage.setItem(key, JSON.stringify({ ...saved, christmasAsked: new Date().getFullYear() }));
        } catch {
          // Storage blocked: the pop-up may show in December
        }
      }, MAP_SETTINGS_STORAGE_KEY);
    }
    if (!quickFill) {
      await page.addInitScript((key) => {
        try {
          sessionStorage.setItem(key, '1');
        } catch {
          // Storage blocked: it may show over a new map
        }
      }, QUICK_FILL_SHOWN_KEY);
    }
    if (!welcome) {
      await page.addInitScript((key) => {
        try {
          sessionStorage.setItem(key, '1');
        } catch {
          // Storage blocked: it may show over the map
        }
      }, WELCOME_SHOWN_KEY);
    }
    // The mock's MOCK_FOUNDING_TAKEN_KEY (src/dev/mock/foundingPlaces.js, not importable here)
    await page.addInitScript(
      ([key, taken]) => {
        try {
          localStorage.setItem(key, String(taken));
        } catch {
          // Storage blocked: the seed's 137 taken stand
        }
      },
      ['mpv:mockFoundingTaken', foundingTaken],
    );
    // The mock's MOCK_COLOURED_IN_KEY (src/dev/mock/community.js)
    if (colouredIn !== null) {
      await page.addInitScript(
        ([key, count]) => {
          try {
            localStorage.setItem(key, String(count));
          } catch {
            // Storage blocked: the seed's number stands
          }
        },
        ['mpv:mockColouredIn', colouredIn],
      );
    }
    // CURRENCY_KEY (src/utils/plans/currency.js)
    if (currency) {
      await page.addInitScript(
        ([key, code]) => {
          try {
            if (localStorage.getItem(key) === null) localStorage.setItem(key, code);
          } catch {
            // Storage blocked: the browser's guess stands
          }
        },
        ['mpv:currency', currency],
      );
    }
    // MEMBER_SAMPLES_KEY (src/dev/memberSamples.js)
    if (!memberSamples) {
      await page.addInitScript((key) => {
        try {
          localStorage.setItem(key, 'off');
        } catch {
          // Storage blocked: no samples either (memberSamplesOn)
        }
      }, 'mpv:memberSamples');
    }
    if (!lookBacks) {
      await page.addInitScript((key) => {
        try {
          sessionStorage.setItem(key, '1');
        } catch {
          // Storage blocked: a look back may show in January or on a birthday
        }
      }, LOOK_BACK_SHOWN_KEY);
    }

    // An uncaught error, or a mock handler that threw or is missing, fails the test
    const problems = [];
    page.on('pageerror', (err) => problems.push(`Uncaught: ${err.message}`));
    page.on('console', (msg) => {
      const text = msg.text();
      if (/Handler failed|No mock handler|Mock mode failed/.test(text)) problems.push(`Console: ${text}`);
    });

    await provide(page);
    expect(problems, 'errors in the page').toEqual([]);
  },
});

// The map page

/** Open a map page and wait for the map itself. */
export async function openMap(page, path = '/map') {
  await page.goto(path);
  await mapReady(page);
}

/**
 * The map is up and usable: drawn, and its loading screen gone (it stays over the map, the
 * map inert, until every panel's data is in: MapExperience, 17 Nov 2026).
 *
 * Each waits up to 20 s, the loading screen's own cap (MapExperience's LOADING_CAP_MS), not the
 * suite's 10: a map drawn in about 5 s on a laptop took over 10 on CI's runners, still on the
 * page's loading screen with every file downloaded (12 Dec 2026: seven tests in two runs).
 * 30 s since 19 Dec 2026: the cap starts once the map's code and the session are in, and on a
 * machine busy with something else (a model render) those took the rest of the 20 (capitals.spec.js).
 */
const MAP_READY_MS = 30_000;

/**
 * A share link's map ready to use. After goInApp from the same map's own page, that page stays
 * on screen (same map, style and colours) until the share page's code is in, so mapReady alone
 * could pass on it and a panel opened there was torn down as the share page took over (17 Dec
 * 2026, CI: "element was detached from the DOM" until the test's 60 s ran out).
 */
export async function sharedMapReady(page) {
  await expect(page.locator('[data-map-page][data-share-link]')).toBeAttached({ timeout: MAP_READY_MS });
  await mapReady(page);
}

export async function mapReady(page) {
  await expect(page.getByRole('application', { name: /: world map$/ })).toBeVisible({ timeout: MAP_READY_MS });
  await expect(page.locator('[data-map-loading]')).toHaveCount(0, { timeout: MAP_READY_MS });
}

/**
 * Watches the page for `words` ever being added to it (a loading message, which the map's loading
 * screen should have made unneeded: 8 Dec 2026, the user's wish). -> `seen()`, true once they were.
 */
export async function watchForWords(page, words) {
  const name = `__seen${Math.random().toString(36).slice(2)}`;
  await page.evaluate(
    ([flag, text]) => {
      window[flag] = false;
      new MutationObserver((records) => {
        if (records.some((record) => [...record.addedNodes].some((node) => (node.textContent || '').includes(text)))) window[flag] = true;
      }).observe(document.body, { childList: true, subtree: true });
    },
    [name, words],
  );
  return () => page.evaluate((flag) => window[flag], name);
}

export const toolbar = (page) => page.getByRole('navigation', { name: 'Map tools' });


/**
 * The map that's open, by the page's h1. A map just made or switched to is a whole map load, so
 * it gets mapReady's time: under load 10 s ran out with the new map's request still out (26 Dec
 * 2026, plans.spec.js "a map beyond the free and paid ones…").
 */
export const expectMapOpen = (page, name) =>
  expect(page.getByRole('heading', { level: 1, name, exact: true })).toBeAttached({ timeout: MAP_READY_MS });

/** Opens "Your maps", a tool like the others (openTool), on every screen. */
export const openSwitcher = (page) => openTool(page, 'Your maps', 'Your maps');

/**
 * Open the statistics from the tools (the stamp, or the phone's menu). The map had a stats
 * tag under its title until 16 Nov 2026.
 */
export const openStats = (page) => pressTool(page, 'Travel statistics');

/**
 * The map's counts, from the statistics stamp's description: "8 countries, 2 continents, 16
 * photos. Special places 0 of 5" (special places: Antarctica and the poles), and ". Regions
 * 1 of 7" once one's visited (out of every region: regionPlaces.js). Read from the page, as
 * the stamp is hidden on phones.
 */
export const expectStats = (page, text, specialPlaces = 0, regions = 0) =>
  expect
    .poll(() =>
      toolbar(page)
        // The wide stamp and the phone menu's item both carry the counts (one of them hidden)
        .locator('button[aria-label="Travel statistics"]')
        .first()
        .evaluate((stamp) => document.getElementById(stamp.getAttribute('aria-describedby'))?.textContent ?? ''),
    )
    .toBe(`${text}. Special places ${specialPlaces} of 5${regions ? `. Regions ${regions} of ${REGION_COUNT}` : ''}`);

/**
 * On a phone the map's tools are a "Menu" button at the top right that drops the list
 * (MapToolbar, 16 Nov 2026): open it, if it's there and shut. Wide screens show the stamps.
 */
export async function showTools(page) {
  // The tools first (after a reload the map may not have drawn them yet: isVisible doesn't wait)
  await expect(toolbar(page)).toBeVisible();
  const menu = toolbar(page).getByRole('button', { name: 'Menu', exact: true });
  if (!(await menu.isVisible()) || (await menu.getAttribute('aria-expanded')) === 'true') return;
  // On a phone an open panel covers the Menu stamp (17 Nov 2026): shut it first, as a person would
  const panels = page.locator('[data-map-panels]');
  if (await panels.count()) await panels.getByRole('button', { name: /^Close/ }).first().click();
  // A new badge's pop-up sits over the Menu stamp on a phone (27 Nov 2026, the user's wish) and
  // stays while a pointer rests on it, so a person closes it first, and so does the test (14 Dec
  // 2026: a first One Shot's badge was announced just as the stamp was pressed, and the click
  // waited on the pop-up for the test's whole minute)
  const award = page.locator('[role="status"]').getByRole('button', { name: 'Dismiss', exact: true }).first();
  for (let attempt = 1; ; attempt += 1) {
    if (await award.isVisible()) await award.click();
    try {
      await menu.click({ timeout: 5000 });
      return;
    } catch (err) {
      if (attempt === 3) throw err;
    }
  }
}

/** One of the map's tools, by name: a stamp on wide screens, an item of the phone's menu (opened). */
export async function toolButton(page, label) {
  await showTools(page);
  return toolbar(page).getByRole('button', { name: label, exact: true });
}

/** Press one of the map's tools (through the phone's menu on a phone). */
export async function pressTool(page, label) {
  await (await toolButton(page, label)).click();
}

/**
 * Opens a row of the share dialog (17 Dec 2026, the user's design and wishes: Invite people,
 * People with access, Put it on your website and Slideshows each fold open under their row, one at
 * a time; slim tickets since 21 Dec 2026), only if it's folded: the row left open stays open for the
 * visit. Returns its section.
 */
export async function openShareRow(dialog, name) {
  const section = dialog.getByRole('region', { name, exact: true });
  const toggle = section.locator('[data-share-row-toggle]');
  await expect(toggle).toBeVisible();
  if ((await toggle.getAttribute('aria-expanded')) !== 'true') await toggle.click();
  await expect(toggle).toHaveAttribute('aria-expanded', 'true');
  return section;
}

/** Press a toolbar stamp and return the panel it opens. */
export async function openTool(page, label, panelTitle) {
  await pressTool(page, label);
  const panel = page.getByRole('dialog', { name: panelTitle, exact: true });
  // The map's 20 s: every panel is lazy, so its first opening downloads its code too, which the
  // dev server took past the suite's 10 on a busy machine (17 Dec 2026: Badges and goals)
  await expect(panel).toBeVisible({ timeout: MAP_READY_MS });
  return panel;
}

/** The trip planner's Next, `times` times: Where, When, Name it (23 Dec 2026, the user's design "Route, cover and steps"). */
export async function planNext(plan, times = 1) {
  for (let i = 0; i < times; i += 1) await plan.getByRole('button', { name: 'Next', exact: true }).click();
}

/**
 * The Trips panel, from Where to go next's "Plan a trip" ("See the trips" for someone who
 * can't edit; the toolbar's own "Trips" stamp until 9 Dec 2026, the user's wish).
 */
export async function openTrips(page) {
  const next = await openTool(page, 'Where to go next', 'Where to go next');
  await next.getByRole('button', { name: /^(Plan a trip|See the trips)$/ }).click();
  const panel = page.getByRole('dialog', { name: 'Trips', exact: true });
  await expect(panel).toBeVisible();
  return panel;
}

/**
 * A trip's page opened from its address, waiting for its title. On the dev server its code is
 * about 590 files, which took past 10 seconds on a busy machine (15 Dec 2026), so the first
 * wait is 30, as the scrapbook page's tests'.
 */
export async function openTrip(page, id) {
  await page.goto(`/trips/${id}`);
  await expect(page.locator('h1#trip-title')).toBeVisible({ timeout: 30_000 });
}

/** The Strings panel, from the country list (its own stamp until 24 Nov 2026, the user's wish: a shorter bar). */
export async function openStringsPanel(page) {
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'Strings', exact: true }).click();
  const panel = page.getByRole('dialog', { name: 'Strings', exact: true });
  // The map's wait, as openTool's: its code downloads on the first opening ("Opening the
  // strings…" past the suite's 10 s on a busy machine, 19 Dec 2026)
  await expect(panel).toBeVisible({ timeout: MAP_READY_MS });
  return panel;
}

/** "Play my world", from the photo album (its own stamp until 24 Nov 2026): the whole map's slideshow. */
export async function playMyWorld(page) {
  const album = await openTool(page, 'Photo album', 'Photo album');
  await album.getByRole('button', { name: 'Play my world', exact: true }).click();
  const show = page.getByRole('dialog', { name: /^Slideshow: / });
  await expect(show).toBeVisible();
  return show;
}

/**
 * One part of Settings, a region named as its row (18 Dec 2026, the user's redesign: a list down
 * its side, each part a page of its own; two tabs before, "How it looks" and "This map"): pressed
 * in the list, or, on a phone, where a part replaces the list, after "All settings". `settings` is
 * the panel (openTool's). The parts: Map style, Visited places, Custom design, Map overlays (what
 * the map shows, landmark pins, distances), Map details (lines, names, key, sea and hover),
 * Preferences (looking back, Help), This map, Plan, Import and download.
 */
export async function settingsPart(settings, name) {
  const part = settings.getByRole('region', { name, exact: true });
  if (await part.isVisible()) return part;
  const back = settings.locator('[data-settings-back]');
  if (await back.isVisible()) await back.click();
  await settings.locator('[data-settings-nav]').getByRole('button', { name, exact: true }).click();
  await expect(part).toBeVisible();
  return part;
}

/** Settings opened at one of its parts: the panel and the part. */
export async function openSettings(page, name) {
  const settings = await openTool(page, 'Map settings', 'Settings');
  const part = name ? await settingsPart(settings, name) : null;
  return { settings, part };
}

/** The tips, from Settings' Help ("Show the tips"; their own stamp until 24 Nov 2026). */
export async function openTipsFromSettings(page) {
  const { part } = await openSettings(page, 'Preferences');
  await part.getByRole('button', { name: 'Show the tips', exact: true }).click();
  const tips = page.getByRole('dialog', { name: 'Tips', exact: true });
  await expect(tips).toBeVisible();
  return tips;
}

/**
 * Open the upload panel ("Add photos"): the toolbar's Photos stamp opens the map's photos,
 * whose "Add photos" button (editors only) opens it (16 Nov 2026; the stamp opened it before).
 */
export async function openUploader(page) {
  const photos = await openTool(page, 'Photo album', 'Photo album');
  await photos.getByRole('button', { name: 'Add photos', exact: true }).click();
  const panel = page.getByRole('dialog', { name: 'Add photos', exact: true });
  await expect(panel).toBeVisible();
  return panel;
}

/**
 * Tap or click a country on the map itself. The shapes have no role (the country list is
 * the accessible way in), so this finds a point of the shape that is on screen and not
 * under a tag or the toolbar, and presses there. The map then waits 300 ms (a second tap
 * would zoom instead) before it opens the country's panel.
 */
export async function pressCountry(page, code, { touch = false } = {}) {
  const shape = page.locator(`[data-code="${code}"]`);
  await expect(shape).toBeAttached();
  const point = await shape.evaluate((g) => {
    const box = g.getBoundingClientRect();
    const centre = { x: box.left + box.width / 2, y: box.top + box.height / 2 };
    const points = [];
    const steps = 16;
    for (let i = 1; i < steps; i++) {
      for (let j = 1; j < steps; j++) points.push({ x: box.left + (box.width * i) / steps, y: box.top + (box.height * j) / steps });
    }
    points.sort((a, b) => Math.hypot(a.x - centre.x, a.y - centre.y) - Math.hypot(b.x - centre.x, b.y - centre.y));
    return (
      points.find(({ x, y }) => x > 0 && y > 0 && x < window.innerWidth && y < window.innerHeight && g.contains(document.elementFromPoint(x, y))) ||
      null
    );
  });
  expect(point, `a visible point of ${code} on the map`).not.toBeNull();
  if (touch) await page.touchscreen.tap(point.x, point.y);
  else await page.mouse.click(point.x, point.y);
}

/**
 * A landmark's own card, opened from a country ticket's landmark list (15 Dec 2026, the user's
 * wish: the list has no ticks, every card opens its landmark): a dialog over the ticket, named by
 * the landmark, with the "Been here" tick. `name` as the landmark is named (the list's button adds
 * " (UNESCO World Heritage Site)" to a site's).
 */
export const landmarkCard = (page, name) => page.getByRole('dialog', { name, exact: true }).filter({ has: page.locator('[data-landmark-dialog]') });

export async function openLandmark(page, ticket, name) {
  const escaped = name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  await ticket.getByRole('button', { name: new RegExp(`^${escaped}( \\(UNESCO World Heritage Site\\))?$`) }).click();
  const card = landmarkCard(page, name);
  await expect(card).toBeVisible();
  return card;
}

/** Its "Been here" tick ticked (`been` false: taken off), from the ticket; the card stays open. */
export async function tickLandmark(page, ticket, name, been = true) {
  const card = await openLandmark(page, ticket, name);
  const box = card.getByRole('checkbox', { name: `Been to ${name}` });
  await box.setChecked(been);
  return card;
}

/**
 * Every animation of the celebration screen (styles/celebration.css, each named celebration-…)
 * stopped at `ms` after the screen opened, to look at that moment of it (24 Dec 2026). Only
 * with motion on (`reducedMotion: 'no-preference'`).
 */
export function stopCelebrationAt(page, ms) {
  return page.evaluate((at) => {
    for (const animation of document.getAnimations()) {
      if (!animation.animationName?.startsWith('celebration-')) continue;
      animation.pause();
      animation.currentTime = at;
    }
  }, ms);
}

/** An element's opacity as drawn now, a number. */
export const opacityOf = (locator) => locator.evaluate((el) => Number(getComputedStyle(el).opacity));

/** Shut a landmark's card with its close stamp, back to the ticket. */
export async function closeLandmark(card) {
  await card.getByRole('button', { name: 'Close', exact: true }).click();
  await expect(card).toBeHidden();
}

// Photos

/**
 * A small JPEG made by the browser's canvas, optionally with a GPS position and the time it
 * was taken (`takenAt`, "YYYY-MM-DDTHH:mm:ss") written into its EXIF (as a phone would), for
 * the upload tests and the photo scan. Returns setInputFiles' file payload.
 */
export async function makeJpeg(page, { name = 'photo.jpg', gps = null, takenAt = null } = {}) {
  const base64 = await page.evaluate(() => {
    const canvas = document.createElement('canvas');
    canvas.width = 320;
    canvas.height = 240;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = 'rgb(40, 110, 170)';
    ctx.fillRect(0, 0, 320, 240);
    ctx.fillStyle = 'rgb(240, 220, 160)';
    ctx.fillRect(80, 60, 160, 120);
    return canvas.toDataURL('image/jpeg', 0.8).split(',')[1];
  });
  let buffer = Buffer.from(base64, 'base64');
  if (gps || takenAt) buffer = Buffer.concat([buffer.subarray(0, 2), exifSegment({ gps, takenAt }), buffer.subarray(2)]);
  return { name, mimeType: 'image/jpeg', buffer };
}

// An APP1 Exif segment holding a GPS position, a date taken, or both: a big-endian TIFF
// header, IFD0 with an entry for each (the Exif IFD's offset, then the GPS IFD's: tags in
// order), the Exif IFD (DateTimeOriginal, "YYYY:MM:DD HH:MM:SS" as a camera writes it, no time
// zone), then the GPS IFD (latitude and longitude, each a reference letter and three
// rationals: degrees, minutes, seconds). `takenAt` is "YYYY-MM-DDTHH:mm:ss".
function exifSegment({ gps = null, takenAt = null }) {
  const tiff = Buffer.alloc(256);
  tiff.write('MM', 0, 'ascii');
  tiff.writeUInt16BE(42, 2);
  tiff.writeUInt32BE(8, 4); // IFD0 at 8
  const entry = (at, tag, type, count, write) => {
    tiff.writeUInt16BE(tag, at);
    tiff.writeUInt16BE(type, at + 2);
    tiff.writeUInt32BE(count, at + 4);
    write(at + 8);
  };
  const pointers = (takenAt ? 1 : 0) + (gps ? 1 : 0);
  let next = 8 + 2 + pointers * 12 + 4;
  const exifAt = takenAt ? next : null;
  if (takenAt) next += 2 + 12 + 4;
  const gpsAt = gps ? next : null;
  if (gps) next += 2 + 4 * 12 + 4;
  const latitudeAt = next;
  const longitudeAt = next + 24;
  if (gps) next += 48;
  const dateAt = next;

  tiff.writeUInt16BE(pointers, 8);
  let at = 10;
  if (takenAt) {
    entry(at, 0x8769, 4, 1, (o) => tiff.writeUInt32BE(exifAt, o)); // ExifIFD, LONG
    at += 12;
  }
  if (gps) {
    entry(at, 0x8825, 4, 1, (o) => tiff.writeUInt32BE(gpsAt, o)); // GPSInfo, LONG
    at += 12;
  }
  tiff.writeUInt32BE(0, at); // no next IFD

  if (takenAt) {
    tiff.writeUInt16BE(1, exifAt);
    entry(exifAt + 2, 0x9003, 2, 20, (o) => tiff.writeUInt32BE(dateAt, o)); // DateTimeOriginal, ASCII
    tiff.writeUInt32BE(0, exifAt + 14);
    tiff.write(`${takenAt.slice(0, 10).replaceAll('-', ':')} ${takenAt.slice(11, 19)}\0`, dateAt, 'ascii');
  }
  if (gps) {
    const { latitude, longitude } = gps;
    tiff.writeUInt16BE(4, gpsAt); // four entries
    entry(gpsAt + 2, 1, 2, 2, (o) => tiff.write(latitude >= 0 ? 'N' : 'S', o, 'ascii'));
    entry(gpsAt + 14, 2, 5, 3, (o) => tiff.writeUInt32BE(latitudeAt, o));
    entry(gpsAt + 26, 3, 2, 2, (o) => tiff.write(longitude >= 0 ? 'E' : 'W', o, 'ascii'));
    entry(gpsAt + 38, 4, 5, 3, (o) => tiff.writeUInt32BE(longitudeAt, o));
    tiff.writeUInt32BE(0, gpsAt + 50); // no next IFD
    const rationals = (value, offset) => {
      const abs = Math.abs(value);
      const degrees = Math.floor(abs);
      const minutes = Math.floor((abs - degrees) * 60);
      const milliSeconds = Math.round(((abs - degrees) * 60 - minutes) * 60 * 1000);
      [
        [degrees, 1],
        [minutes, 1],
        [milliSeconds, 1000],
      ].forEach(([num, den], i) => {
        tiff.writeUInt32BE(num, offset + i * 8);
        tiff.writeUInt32BE(den, offset + i * 8 + 4);
      });
    };
    rationals(latitude, latitudeAt);
    rationals(longitude, longitudeAt);
  }
  const body = Buffer.concat([Buffer.from('Exif\0\0', 'binary'), tiff]);
  const marker = Buffer.alloc(4);
  marker.writeUInt16BE(0xffe1, 0);
  marker.writeUInt16BE(body.length + 2, 2);
  return Buffer.concat([marker, body]);
}

// Signing out

/**
 * Sign out from the account page (mock mode signs the test user back in on the next page
 * load, so stay in this page and move on with `goInApp`).
 */
export async function signOut(page) {
  await page.goto('/account');
  await page.getByRole('button', { name: 'Log out', exact: true }).click();
  await expect(page).toHaveURL(/\/$/);
  // ...and the home page drawn, not only its address: signed out, the account page's guard
  // shows the sign-in page first, and the move home comes 300 ms later (useNavigateToPage), in a
  // transition. A test that went on at the address typed its email into that sign-in form,
  // which the home page then replaced (29 Nov 2026, a CI run: the email box empty on signing in)
  await expect(page.getByRole('heading', { level: 1, name: HOME_TITLE })).toBeVisible();
}

/** Change the address inside the app, as a link would (no page load). */
export async function goInApp(page, path) {
  await page.evaluate((to) => {
    window.history.pushState({}, '', to);
    window.dispatchEvent(new PopStateEvent('popstate'));
  }, path);
}
