import { test, expect, HOME_TITLE } from './fixtures.js';

// The home page with other pictures to try behind its hero (dev server only, /dev/home): the
// draft the home page was made from (29 Nov 2026), now sharing its components, so home.spec.js
// tests the page itself; this tests the picker under the hero. Mock mode is signed in.
const DRAFT = '/dev/home';

async function openDraft(page) {
  await page.goto(DRAFT);
  await expect(page.getByRole('heading', { level: 1, name: HOME_TITLE })).toBeVisible();
  await expect(page.locator('[data-globe-drawn]')).toBeAttached({ timeout: 30000 });
}

test.describe('The home page’s dev copy', () => {
  test('is the home page, never indexed, with the picker under the hero', async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await openDraft(page);
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,nofollow');
    await expect(page.locator('[data-destination]')).toHaveCount(3);
    // The picture tried isn't preloaded: that's the real page's own
    await expect(page.locator('link[rel="preload"][as="image"]')).toHaveCount(0);
    const heroBox = await page.locator('[data-home-page] .hero').boundingBox();
    expect(Math.round(heroBox.y + heroBox.height)).toBe(page.viewportSize().height);
    expect((await page.locator('[data-background-picker]').boundingBox()).y).toBeGreaterThanOrEqual(heroBox.y + heroBox.height);
    expect(errors).toEqual([]);
  });

  // 27 Nov 2026, the user's wish: "under the hero add some buttons so i can swap between all these
  // images and not have the buttons in the way on the hero"
  test('tries the background pictures from under the hero, and the arrow keys flick through them', async ({ page }) => {
    await openDraft(page);
    const pictureOf = () => page.locator('[data-home-page] .hero [data-hero-picture]').getAttribute('src');
    // The first picture to start with: the design's own explorer's desk is no longer offered
    // (27 Nov 2026, the user's wish)
    expect(await pictureOf()).toContain('picture-01');
    const picker = page.getByRole('region', { name: 'Background picture' });
    await expect(picker.locator('[data-background-choice]')).toHaveCount(21);
    await expect(picker).not.toContainText('explorer');
    // The sixteen the user took off the list aren't there
    await expect(
      picker.getByRole('button', { name: /Turquoise Fjord|Red canoe|Penang market|Travel Journal|journeys with a smiling|Morocco, dunes|Indigo Travel|Red Mountain Train|ribbon collage$/ }),
    ).toHaveCount(0);
    // Choosing one shows it behind the hero, covering it, and goes back up to it
    const denim = picker.getByRole('button', { name: /Travel ribbon on dusty denim paper/ });
    await denim.scrollIntoViewIfNeeded();
    await denim.click();
    await expect(denim).toHaveAttribute('aria-pressed', 'true');
    await expect.poll(pictureOf).toContain('picture-20');
    await expect.poll(() => page.evaluate(() => scrollY)).toBe(0);
    await expect(page.locator('[data-background-current]')).toHaveText('20 of 21: Travel ribbon on dusty denim paper');
    expect(await page.locator('[data-hero-picture]').boundingBox()).toEqual(await page.locator('[data-home-page] .hero').boundingBox());
    // The words get a soft shade behind them, feathered to nothing (never a box), and a halo round
    // each letter, over every picture
    const shade = () => page.locator('[data-home-page] .intro').evaluate((el) => getComputedStyle(el, '::before').backgroundImage);
    expect(await shade()).toMatch(/^radial-gradient\(closest-side, .*(transparent|rgba\(0, 0, 0, 0\))\)$/);
    expect(await page.locator('[data-home-page] .lede').evaluate((el) => getComputedStyle(el).textShadow.split('px,').length)).toBeGreaterThan(3);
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
});
