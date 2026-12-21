import { test, expect, signOut, HOME_MAP } from './fixtures.js';

// The home page (29 Nov 2026, the user's wish: the draft at /dev/home with its picture 19 made the
// real one; components/home/): the user's travel collage behind the title, the Earth turning on a
// canvas with three destination cards, the site's real links in its own bar. The tests' browsers
// ask for reduced motion, so the globe stands still unless a test says otherwise. Mock mode is
// signed in as the test user.
const HOME = '/';

// A fingerprint of a band across the globe's middle, to tell whether it has moved
const globeBand = (page) =>
  page.locator('[data-home-page] canvas').evaluate((canvas) => {
    const y = Math.floor(canvas.height * 0.49);
    const x = Math.floor(canvas.width * 0.55);
    const { data } = canvas.getContext('2d').getImageData(x, y - 20, canvas.width - x, 40);
    let sum = 0;
    for (let i = 0; i < data.length; i += 3) sum = (sum * 31 + data[i]) % 1000000007;
    return sum;
  });

async function openHome(page) {
  await page.goto(HOME);
  await expect(page.getByRole('heading', { level: 1, name: 'Picture Your Travel' })).toBeVisible();
  await expect(page.locator('[data-globe-drawn]')).toBeAttached({ timeout: 30000 });
}

const cardIds = (page) => page.locator('[data-destination]').evaluateAll((cards) => cards.map((card) => card.getAttribute('data-destination')));

test.describe('The home page', () => {
  test('draws the travel collage and the globe with three destination cards, on one screen, indexed', async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await openHome(page);
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'index,follow');
    // Picture 19, the user's choice (29 Nov 2026), loaded, covering the hero; no picker of others
    const picture = page.locator('[data-hero-picture="home"]');
    await expect.poll(() => picture.evaluate((img) => img.complete && img.naturalWidth)).toBe(1683);
    expect(await picture.evaluate((img) => img.currentSrc)).toMatch(/hero-1683.(avif|webp)/);
    expect(await picture.evaluate((img) => getComputedStyle(img).objectFit)).toBe('cover');
    await expect(page.locator('[data-background-picker]')).toHaveCount(0);
    await expect(page.getByText('Photo credits')).toHaveCount(0);
    await expect(page.getByText('One map for a lifetime of travel: every country, photo and trip, kept private.')).toBeVisible();
    expect(await cardIds(page)).toEqual(['392', '764', '036']);
    await expect(page.getByRole('button', { name: /Japan\s*Mount Fuji/ })).toBeVisible();
    // The Earth is painted at the right-hand side of the canvas
    const alpha = await page.locator('[data-home-page] canvas').evaluate((canvas) => {
      const pixel = canvas.getContext('2d').getImageData(Math.floor(canvas.width * 0.9), Math.floor(canvas.height * 0.49), 1, 1);
      return pixel.data[3];
    });
    expect(alpha).toBe(255);
    // A wide screen shows the hero exactly, the picture covering it, "TRAVEL" on one line, no
    // pause button
    const heroBox = await page.locator('[data-home-page] main').boundingBox();
    expect(Math.round(heroBox.y + heroBox.height)).toBe(page.viewportSize().height);
    expect(await picture.boundingBox()).toEqual(heroBox);
    const travel = page.locator('[data-home-page] h1 strong');
    expect(await travel.evaluate((word) => word.getClientRects().length)).toBe(1);
    await expect(page.getByRole('button', { name: /rotation/ })).toHaveCount(0);
    // The button a quarter smaller than the design's (27 Nov 2026, the user's wish): 1.46vw
    const ctaSize = await page.locator('[data-home-page] .cta').evaluate((el) => parseFloat(getComputedStyle(el).fontSize));
    expect(ctaSize).toBeCloseTo(page.viewportSize().width * 0.0146, 0);
    // The features a fifth shorter than the design's (27 Nov 2026, the user's wish), every word
    // still in its cell: 86 pixels tall on a 1280 screen, 106 before
    const features = page.locator('[data-home-page] .features');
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
    const slots = await page.locator('[data-home-page] .slot').evaluateAll((all) => all.map((slot) => slot.getBoundingClientRect().toJSON()));
    const width = page.viewportSize().width;
    const block = Math.max(...slots.map((r) => r.right)) - Math.min(...slots.map((r) => r.left));
    expect(block / width).toBeCloseTo(0.199, 2);
    expect(slots[1].width / width).toBeCloseTo(0.1436, 2);
    expect(await features.locator('li').evaluateAll((items) => items.filter((li) => li.scrollWidth > li.clientWidth + 1).length)).toBe(0);
    expect(errors).toEqual([]);
  });

  test('has the site’s real links, and its button opens the map', async ({ page }) => {
    await openHome(page);
    const nav = page.getByRole('navigation', { name: 'Main' });
    // Signed in, Passport in Pricing's place (3 Dec 2026, the user's wish)
    for (const name of ['Home', 'My Map', 'Challenges', 'About', 'FAQ', 'Passport', 'Contact', 'Account']) {
      await expect(nav.getByRole('link', { name, exact: true })).toBeVisible();
    }
    await expect(nav.getByRole('link', { name: 'Pricing', exact: true })).toHaveCount(0);
    await expect(nav.getByRole('button', { name: /^Log out/ })).toBeVisible();
    // It opens your own map's passport
    await nav.getByRole('link', { name: 'Passport', exact: true }).click();
    await expect(page).toHaveURL(/\/passport$/);
    await expect(page.getByRole('heading', { level: 1, name: HOME_MAP })).toBeVisible();
    await expect(page.getByRole('navigation', { name: 'Main' }).getByRole('link', { name: 'Passport', exact: true })).toHaveClass(/current/);

    // Signed in, the button opens the map (its address checked: the map page is the heaviest)
    await openHome(page);
    await expect(page.getByRole('link', { name: /Open Your Travel Map/ })).toHaveAttribute('href', '/map');
  });

  test('signed out, the bar’s Sign Up is a small solid gold pill as tall as its other links', async ({ page }) => {
    // 3 Dec 2026: named `cta`, it took the home page's own big button style. 20 Dec 2026, the
    // user's pick from the design lab: solid gold with bold navy words, lighter under the pointer
    await page.setViewportSize({ width: 1400, height: 900 });
    await signOut(page);
    const nav = page.getByRole('navigation', { name: 'Main' });
    const [login, signUp] = [nav.getByRole('link', { name: 'Login', exact: true }), nav.getByRole('link', { name: 'Sign Up', exact: true })];
    await expect(signUp).toBeVisible();
    // Pricing for a visitor, no Passport
    await expect(nav.getByRole('link', { name: 'Pricing', exact: true })).toBeVisible();
    await expect(nav.getByRole('link', { name: 'Passport', exact: true })).toHaveCount(0);
    const [loginBox, signUpBox] = [await login.boundingBox(), await signUp.boundingBox()];
    expect(Math.abs(signUpBox.height - loginBox.height)).toBeLessThanOrEqual(1);
    expect(Math.abs(signUpBox.y - loginBox.y)).toBeLessThanOrEqual(1);
    expect(await signUp.evaluate((el) => getComputedStyle(el).fontSize)).toBe(await login.evaluate((el) => getComputedStyle(el).fontSize));
    // Solid gold with bold navy words, no ring; a lighter gold under the pointer
    const look = (locator) =>
      locator.evaluate((el) => {
        const style = getComputedStyle(el);
        const colourOf = (token) => {
          const probe = document.createElement('span');
          probe.style.color = `var(${token})`;
          document.body.append(probe);
          const colour = getComputedStyle(probe).color;
          probe.remove();
          return colour;
        };
        return {
          fill: style.backgroundColor,
          colour: style.color,
          weight: style.fontWeight,
          shadow: style.boxShadow,
          gold: colourOf('--atlas-gold'),
          bright: colourOf('--atlas-gold-bright'),
          navy: colourOf('--atlas-deep'),
        };
      });
    await page.mouse.move(2, 890);
    const still = await look(signUp);
    expect(still.fill).toBe(still.gold);
    expect(still.colour).toBe(still.navy);
    expect(still.weight).toBe('700');
    expect(still.shadow).toBe('none');
    await signUp.hover();
    await expect.poll(async () => (await look(signUp)).fill).toBe(still.bright);
    // Login stays plain words
    expect(await login.evaluate((el) => getComputedStyle(el).backgroundColor)).toBe('rgba(0, 0, 0, 0)');
  });

  test('opens a destination from its card, its photo credited, and Escape closes it', async ({ page }) => {
    await openHome(page);
    await page.getByRole('button', { name: /Australia\s*Uluru/ }).click();
    const dialog = page.getByRole('dialog', { name: 'Australia' });
    await expect(dialog).toBeVisible();
    await expect(dialog.getByRole('heading', { level: 3, name: 'Uluru' })).toBeVisible();
    await expect(dialog.getByRole('img', { name: 'Uluru' })).toBeVisible();
    await expect(dialog.locator('[data-photo-credit]')).toHaveText('Photo: Ek2030372672, CC BY-SA 4.0');
    await page.keyboard.press('Escape');
    await expect(dialog).toBeHidden();
  });

  test.describe('with motion', () => {
    test.use({ contextOptions: { reducedMotion: 'no-preference' } });

    test('turns by itself, and changes a card every few seconds', async ({ page }) => {
      await openHome(page);
      const start = await globeBand(page);
      await expect.poll(() => globeBand(page)).not.toBe(start);
      await expect.poll(() => cardIds(page), { timeout: 15000 }).not.toEqual(['392', '764', '036']);
    });
  });

  test('stands still for a viewer who asked for less motion', async ({ page }) => {
    await openHome(page);
    const still = await globeBand(page);
    await page.waitForTimeout(1000);
    expect(await globeBand(page)).toBe(still);
  });

  test('puts the links behind a menu and the globe under the introduction on a phone', { tag: '@phone' }, async ({ page }) => {
    // The page stacks below 761px (and on upright tablets), the picture behind both
    test.skip(page.viewportSize().width > 760, 'phone only');
    await openHome(page);
    const button = await page.getByRole('link', { name: /Open Your Travel Map/ }).boundingBox();
    const globe = await page.getByRole('region', { name: 'Rotating Earth with highlighted countries' }).boundingBox();
    expect(globe.y).toBeGreaterThanOrEqual(button.y + button.height);
    const hero = await page.locator('[data-home-page] main').boundingBox();
    expect(await page.locator('[data-hero-picture="home"]').boundingBox()).toEqual(hero);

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
