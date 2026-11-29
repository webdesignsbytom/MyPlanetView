import { test, expect } from './fixtures.js';

// The draft of a new home page (dev server only, /dev/home; components/homeDraft/): the Earth
// turning on a canvas with three destination cards, the site's real links in its own bar.
// The tests' browsers ask for reduced motion, so the globe stands still unless a test says
// otherwise. Mock mode is signed in as the test user.
const DRAFT = '/dev/home';

// A fingerprint of a band across the globe's middle, to tell whether it has moved
const globeBand = (page) =>
  page.locator('[data-home-draft] canvas').evaluate((canvas) => {
    const y = Math.floor(canvas.height * 0.49);
    const x = Math.floor(canvas.width * 0.55);
    const { data } = canvas.getContext('2d').getImageData(x, y - 20, canvas.width - x, 40);
    let sum = 0;
    for (let i = 0; i < data.length; i += 3) sum = (sum * 31 + data[i]) % 1000000007;
    return sum;
  });

async function openDraft(page) {
  await page.goto(DRAFT);
  await expect(page.getByRole('heading', { level: 1, name: 'Picture Your Travel' })).toBeVisible();
  await expect(page.locator('[data-globe-drawn]')).toBeAttached({ timeout: 30000 });
}

const cardIds = (page) => page.locator('[data-destination]').evaluateAll((cards) => cards.map((card) => card.getAttribute('data-destination')));

test.describe('The home page draft', () => {
  test('draws the globe with three destination cards, on one screen, and is never indexed', async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await openDraft(page);
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,nofollow');
    await expect(page.getByText('One map for a lifetime of travel: every country, photo and trip, kept private.')).toBeVisible();
    expect(await cardIds(page)).toEqual(['392', '764', '036']);
    await expect(page.getByRole('button', { name: /Japan\s*Mount Fuji/ })).toBeVisible();
    // The Earth is painted at the right-hand side of the canvas
    const alpha = await page.locator('[data-home-draft] canvas').evaluate((canvas) => {
      const pixel = canvas.getContext('2d').getImageData(Math.floor(canvas.width * 0.9), Math.floor(canvas.height * 0.49), 1, 1);
      return pixel.data[3];
    });
    expect(alpha).toBe(255);
    // A wide screen shows the hero exactly, the picker of background pictures under it (27 Nov
    // 2026), "TRAVEL" on one line, no pause button
    const heroBox = await page.locator('[data-home-draft] main').boundingBox();
    expect(Math.round(heroBox.y + heroBox.height)).toBe(page.viewportSize().height);
    expect((await page.locator('[data-background-picker]').boundingBox()).y).toBeGreaterThanOrEqual(heroBox.y + heroBox.height);
    const travel = page.locator('[data-home-draft] h1 strong');
    expect(await travel.evaluate((word) => word.getClientRects().length)).toBe(1);
    await expect(page.getByRole('button', { name: /rotation/ })).toHaveCount(0);
    // The button a quarter smaller than the design's (27 Nov 2026, the user's wish): 1.46vw
    const ctaSize = await page.locator('[data-home-draft] .cta').evaluate((el) => parseFloat(getComputedStyle(el).fontSize));
    expect(ctaSize).toBeCloseTo(page.viewportSize().width * 0.0146, 0);
    // The features a fifth shorter than the design's (27 Nov 2026, the user's wish), every word
    // still in its cell: 86 pixels tall on a 1280 screen, 106 before
    const features = page.locator('[data-home-draft] .features');
    const featuresBox = await features.boundingBox();
    expect(featuresBox.height).toBeLessThan(page.viewportSize().width * 0.07);
    // ...and a little wider than the introduction's column, with more room round each feature
    // (the same day): 451 pixels on a 1280 screen, 403 before, still clear of the cards
    expect(featuresBox.width).toBeGreaterThan(page.viewportSize().width * 0.34);
    const cardsLeft = await page.locator('[data-destination]').evaluateAll((cards) => Math.min(...cards.map((c) => c.getBoundingClientRect().left)));
    expect(featuresBox.x + featuresBox.width).toBeLessThan(cardsLeft);
    // Each destination card 14.5% narrower than the design's, and the three together (27 Nov
    // 2026, the user's wishes: 10%, then another 5%): the block 20% of the screen's width, 23%
    // in the design
    const slots = await page.locator('[data-home-draft] .slot').evaluateAll((all) => all.map((slot) => slot.getBoundingClientRect().toJSON()));
    const width = page.viewportSize().width;
    const block = Math.max(...slots.map((r) => r.right)) - Math.min(...slots.map((r) => r.left));
    expect(block / width).toBeCloseTo(0.199, 2);
    expect(slots[1].width / width).toBeCloseTo(0.1436, 2);
    expect(await features.locator('li').evaluateAll((items) => items.filter((li) => li.scrollWidth > li.clientWidth + 1).length)).toBe(0);
    expect(errors).toEqual([]);
  });

  test('has the site’s real links, and its button opens the map', async ({ page }) => {
    await openDraft(page);
    const nav = page.getByRole('navigation', { name: 'Main' });
    for (const name of ['My map', 'Challenges', 'Home', 'About', 'FAQ', 'Pricing', 'Contact', 'Account']) {
      await expect(nav.getByRole('link', { name, exact: true })).toBeVisible();
    }
    await expect(nav.getByRole('button', { name: /^Log out/ })).toBeVisible();
    await nav.getByRole('link', { name: 'Pricing' }).click();
    await expect(page).toHaveURL(/\/pricing$/);

    // Signed in, the button opens the map (its address checked: the map page is the heaviest)
    await openDraft(page);
    await expect(page.getByRole('link', { name: /Open Your Travel Map/ })).toHaveAttribute('href', '/map');
  });

  test('opens a destination from its card, and Escape closes it', async ({ page }) => {
    await openDraft(page);
    await page.getByRole('button', { name: /Australia\s*Uluru/ }).click();
    const dialog = page.getByRole('dialog', { name: 'Australia' });
    await expect(dialog).toBeVisible();
    await expect(dialog.getByRole('heading', { level: 3, name: 'Uluru' })).toBeVisible();
    await expect(dialog.getByRole('img', { name: 'Uluru' })).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(dialog).toBeHidden();
  });

  test.describe('with motion', () => {
    test.use({ contextOptions: { reducedMotion: 'no-preference' } });

    test('turns by itself, and changes a card every few seconds', async ({ page }) => {
      await openDraft(page);
      const start = await globeBand(page);
      await expect.poll(() => globeBand(page)).not.toBe(start);
      await expect.poll(() => cardIds(page), { timeout: 15000 }).not.toEqual(['392', '764', '036']);
    });
  });

  // 27 Nov 2026, the user's wish: "under the hero add some buttons so i can swap between all these
  // images and not have the buttons in the way on the hero"
  test('tries the background pictures from under the hero, and the arrow keys flick through them', async ({ page }) => {
    await openDraft(page);
    const hero = page.locator('[data-home-draft] main');
    const pictureOf = () => hero.evaluate((el) => getComputedStyle(el).backgroundImage);
    // The first picture to start with: the design's own explorer's desk is no longer offered
    // (27 Nov 2026, the user's wish), its picture kept under the hero
    expect(await pictureOf()).toContain('picture-01');
    const picker = page.getByRole('region', { name: 'Background picture' });
    await expect(picker.locator('[data-background-choice]')).toHaveCount(21);
    await expect(picker).not.toContainText('explorer');
    // The sixteen the user took off the list aren't there
    await expect(
      picker.getByRole('button', { name: /Turquoise Fjord|Red canoe|Penang market|Travel Journal|journeys with a smiling|Morocco, dunes|Indigo Travel|Red Mountain Train|ribbon collage$/ }),
    ).toHaveCount(0);
    // Choosing one shows it behind the hero, and goes back up to it
    const denim = picker.getByRole('button', { name: /Travel ribbon on dusty denim paper/ });
    await denim.scrollIntoViewIfNeeded();
    await denim.click();
    await expect(denim).toHaveAttribute('aria-pressed', 'true');
    await expect.poll(pictureOf).toContain('picture-20');
    await expect.poll(() => page.evaluate(() => scrollY)).toBe(0);
    await expect(page.locator('[data-background-current]')).toHaveText('20 of 21: Travel ribbon on dusty denim paper');
    // The fade the explorer's desk needs isn't drawn over a picture; the words get a soft shade
    // behind them, feathered to nothing (never a box), and a halo round each letter
    const shade = () => page.locator('[data-home-draft] .intro').evaluate((el) => getComputedStyle(el, '::before').backgroundImage);
    expect(await hero.evaluate((el) => getComputedStyle(el, '::before').content)).toBe('none');
    expect(await shade()).toMatch(/^radial-gradient\(closest-side, .*(transparent|rgba\(0, 0, 0, 0\))\)$/);
    expect(await page.locator('[data-home-draft] .lede').evaluate((el) => getComputedStyle(el).textShadow.split('px,').length)).toBeGreaterThan(3);
    // The arrow keys, with the hero filling the screen, round from the last to the first
    await page.keyboard.press('ArrowRight');
    await expect.poll(pictureOf).toContain('picture-21');
    await page.keyboard.press('ArrowRight');
    await expect.poll(pictureOf).toContain('picture-01');
    await page.keyboard.press('ArrowLeft');
    await page.keyboard.press('ArrowLeft');
    await expect.poll(pictureOf).toContain('picture-20');
    // Kept for the next visit
    await page.reload();
    await expect.poll(pictureOf).toContain('picture-20');
    await expect(page.locator('[data-background-choice="picture-20"]')).toHaveAttribute('aria-pressed', 'true');
  });

  test('stands still for a viewer who asked for less motion', async ({ page }) => {
    await openDraft(page);
    const still = await globeBand(page);
    await page.waitForTimeout(1000);
    expect(await globeBand(page)).toBe(still);
  });

  test('puts the links behind a menu and the globe under the introduction on a phone', { tag: '@phone' }, async ({ page }) => {
    // The draft stacks below 761px (and on upright tablets)
    test.skip(page.viewportSize().width > 760, 'phone only');
    await openDraft(page);
    const button = await page.getByRole('link', { name: /Open Your Travel Map/ }).boundingBox();
    const globe = await page.getByRole('region', { name: 'Rotating Earth with highlighted countries' }).boundingBox();
    expect(globe.y).toBeGreaterThanOrEqual(button.y + button.height);

    const nav = page.getByRole('navigation', { name: 'Main' });
    await expect(nav).toBeHidden();
    const menu = page.getByRole('button', { name: 'Menu' });
    await menu.click();
    await expect(nav.getByRole('link', { name: 'About' })).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(nav).toBeHidden();
    await expect(menu).toBeFocused();
  });
});
