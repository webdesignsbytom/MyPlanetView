import { createRequire } from 'node:module';
import { test, expect } from './fixtures.js';

// The credits page (/credits; 18 Dec 2026, the user's wish: "build the credits page with all the
// credits", every credit staying where it's shown too): every photo on the site with who took it,
// its licence and where it's from, by where it shows, with a search. Linked from the footer.

const AXE_SCRIPT = createRequire(import.meta.url).resolve('axe-core/axe.min.js');

// The credits list is more than a thousand rows, its chunks big on the dev server
const LOADED = { timeout: 30_000 };

const credit = (page, id) => page.locator(`[data-credit="${id}"]`);
const searchFor = (page, words) => page.getByRole('searchbox', { name: 'Search by place, photo or photographer' }).fill(words);

async function openCredits(page) {
  await page.goto('/about');
  await page.getByRole('contentinfo').getByRole('link', { name: 'Credits', exact: true }).click();
  await expect(page).toHaveURL(/\/credits$/);
  // The page comes up with its big chunk, so its heading gets the rows' wait too (the phone run
  // waited past 10 s on a busy machine, 24 Dec 2026)
  await expect(page.getByRole('heading', { level: 1, name: 'Credits' })).toBeVisible(LOADED);
  await expect(page.locator('[data-credit]').first()).toBeVisible(LOADED);
}

// A card's colour, as one pixel
const fill = (locator) =>
  locator.evaluate((element) => {
    const context = document.createElement('canvas').getContext('2d');
    context.fillStyle = getComputedStyle(element).backgroundColor;
    context.fillRect(0, 0, 1, 1);
    return [...context.getImageData(0, 0, 1, 1).data.slice(0, 3)];
  });
const isNavy = ([red, , blue]) => blue > red + 30 && red < 40;
const isCream = ([red, green, blue]) => red > 200 && green > 180 && blue > 140;

/** Every WCAG A and AA problem axe finds in the page's main. */
async function problems(page) {
  if (!(await page.evaluate(() => Boolean(window.axe)))) await page.addScriptTag({ path: AXE_SCRIPT });
  return page.evaluate(async () => {
    // eslint-disable-next-line no-undef
    const result = await axe.run(document.querySelector('main'), { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] }, resultTypes: ['violations'] });
    return result.violations.flatMap((v) => v.nodes.map((node) => `${v.id}: ${node.target.join(' ')} (${node.failureSummary?.split('\n')[1]?.trim() ?? ''})`));
  });
}

test.describe('The credits page', () => {
  test('the footer opens it: every photo, by where it shows, each credited as under the photo', { tag: '@phone' }, async ({ page }) => {
    await openCredits(page);
    const sections = page.locator('main [data-credit-section]');
    await expect(sections).toHaveCount(6);
    expect(await sections.evaluateAll((els) => els.map((el) => el.getAttribute('data-credit-section')))).toEqual([
      'home',
      'pages',
      'landmarks',
      'festivals',
      'one-shots',
      'words',
    ]);
    const count = await page.locator('[data-credit-count]').textContent();
    expect(count).toMatch(/^All [\d,]+ photos$/);
    expect(Number(count.replace(/\D/g, ''))).toBeGreaterThan(1700);

    // A landmark's photo: named as the map names it, under its country, its author linked to its
    // Commons page and its licence to the licence, and its picture there
    await searchFor(page, 'colosseum');
    const colosseum = credit(page, 'landmark:colosseum');
    await expect(colosseum).toBeVisible();
    await expect(page.locator('[data-credit-count]')).toHaveText(/^\d+ of [\d,]+ photos$/);
    await expect(page.locator('[data-credit-group="landmarks-it"] h3')).toHaveText('Italy');
    await expect(colosseum.locator('p').first()).toHaveText('Colosseum');
    // Each link says, to a screen reader, that it opens a new tab (audit 3, D1)
    await expect(colosseum.locator('[data-credit-line]')).toHaveText('Photo: FeaturedPics (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    await expect(colosseum.getByRole('link', { name: 'FeaturedPics (opens in a new tab)', exact: true })).toHaveAttribute('href', 'https://commons.wikimedia.org/wiki/File:Colosseo_2020.jpg');
    await expect(colosseum.getByRole('link', { name: 'CC BY-SA 4.0 (opens in a new tab)', exact: true })).toHaveAttribute('href', /^https:\/\/creativecommons\.org\/licenses\/by-sa\/4\.0/);
    await expect.poll(() => colosseum.locator('img').evaluate((img) => img.complete && img.naturalWidth), LOADED).toBeGreaterThan(0);

    // A festival's, linking to its guide
    await searchFor(page, 'avignon');
    const avignon = credit(page, 'festival:fr-festival-d-avignon');
    await expect(avignon).toBeVisible();
    await expect(avignon.locator('p').first()).toHaveText('Festival d\'Avignon');

    // A One Shot's, and the home page's top's (no globe since 24 Dec 2026)
    await searchFor(page, 'giraffe');
    await expect(credit(page, 'one-shot:giraffe')).toBeVisible();
    await searchFor(page, 'mount fuji japan');
    await expect(credit(page, 'home:392')).toBeVisible();
    await searchFor(page, 'machu picchu');
    await expect(credit(page, 'home:604').locator('[data-credit-line]')).toHaveText('Photo: Draceane (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    await searchFor(page, 'solar system scope');
    await expect(page.locator('[data-credit]')).toHaveCount(0);
    // The user's own pictures (the banners' maps, the Mongol Rally photos) aren't listed (25 Dec 2026)
    for (const words of ['starry night', 'states and landmark models', 'mongol rally', 'all rights reserved']) {
      await searchFor(page, words);
      await expect(page.locator('[data-credit]')).toHaveCount(0);
    }

    // Nothing found, said
    await searchFor(page, 'nowhere at all');
    await expect(page.locator('[data-credit]')).toHaveCount(0);
    await expect(page.locator('[data-credit-count]')).toHaveText('No photo matches “nowhere at all”.');

    // The festival's guide, from its credit
    await searchFor(page, 'avignon');
    await avignon.getByRole('link', { name: 'France guide' }).click();
    await expect(page).toHaveURL(/\/travel\/europe\/france$/);
    await expect(page.getByRole('heading', { level: 1 })).toContainText('France');
  });

  test('a photo fills the top of its credit’s tile, and a press opens it full screen with its credit', { tag: '@phone' }, async ({ page }) => {
    await openCredits(page);
    await searchFor(page, 'colosseum');
    const colosseum = credit(page, 'landmark:colosseum');
    const open = colosseum.getByRole('button', { name: 'Show the photo of Colosseum full screen' });
    // The tile's whole width (17rem or more, or the card's width on a phone), a photo's shape. Read
    // once the search's list has settled: straight after it, the two were measured mid-layout on a
    // phone (384 against 330, 26 Dec 2026)
    const widths = async () => [(await open.boundingBox())?.width ?? 0, (await colosseum.boundingBox())?.width ?? -1].map(Math.round);
    await expect.poll(async () => new Set(await widths()).size).toBe(1);
    const [thumb, tile] = [await open.boundingBox(), await colosseum.boundingBox()];
    expect(Math.round(thumb.width)).toBe(Math.round(tile.width));
    expect(thumb.width).toBeGreaterThan(240);
    expect(thumb.height).toBeCloseTo((thumb.width * 2) / 3, 0);

    await open.click();
    const viewer = page.getByRole('dialog', { name: 'Colosseum' });
    await expect(viewer).toBeVisible();
    await expect(viewer.locator('[data-credit-line]')).toHaveText('Photo: FeaturedPics (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    const photo = viewer.locator('[data-credit-viewer-photo]');
    await expect.poll(() => photo.evaluate((img) => img.complete && img.naturalWidth), LOADED).toBeGreaterThan(0);
    // Far bigger than in its tile (on a phone, where the tile is the screen's width since 25 Dec
    // 2026, the screen's whole width), never past twice its own size, and on black
    const shown = await photo.evaluate((img) => {
      const box = img.getBoundingClientRect();
      const scale = Math.min(box.width / img.naturalWidth, box.height / img.naturalHeight);
      return { width: img.naturalWidth * scale, scale };
    });
    const screenWidth = page.viewportSize().width;
    if (screenWidth >= 640) expect(shown.width).toBeGreaterThan(thumb.width * 3);
    else expect(shown.width).toBeGreaterThan(screenWidth * 0.9);
    expect(shown.scale).toBeLessThanOrEqual(2.01);
    expect(await viewer.evaluate((el) => getComputedStyle(el).backgroundColor)).toBe('rgb(0, 0, 0)');

    // Escape closes it, the focus back on the photo
    await page.keyboard.press('Escape');
    await expect(viewer).toHaveCount(0);
    await expect(open).toBeFocused();
    // So does a press on the photo
    await open.click();
    await viewer.locator('[data-credit-viewer-photo]').click();
    await expect(viewer).toHaveCount(0);
  });

  test('a section’s link at the top takes you to it', async ({ page }) => {
    await openCredits(page);
    await page.getByRole('navigation', { name: 'Sections of the credits' }).getByRole('link', { name: 'Festivals' }).click();
    await expect(page).toHaveURL(/\/credits#credits-festivals$/);
    await expect(page.locator('#credits-festivals')).toBeInViewport();
  });

  for (const colorScheme of ['light', 'dark']) {
    test(`in ${colorScheme} mode its cards are ${colorScheme === 'light' ? 'navy' : 'cream'}, with no WCAG AA problems`, { tag: '@phone' }, async ({ page }) => {
      await page.emulateMedia({ colorScheme });
      await openCredits(page);
      // A short list, so axe reads every row of it
      await searchFor(page, 'france');
      await expect(credit(page, 'festival:fr-festival-d-avignon')).toBeVisible();
      const looksRight = colorScheme === 'light' ? isNavy : isCream;
      await expect.poll(async () => looksRight(await fill(page.locator('[data-credit-section="landmarks"]')))).toBe(true);
      await page.waitForLoadState('networkidle');
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    });
  }
});
