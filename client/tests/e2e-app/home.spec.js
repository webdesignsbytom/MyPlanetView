import { test, expect, signOut, HOME_MAP, HOME_TITLE } from './fixtures.js';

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
  await expect(page.getByRole('heading', { level: 1, name: HOME_TITLE })).toBeVisible();
  await expect(page.locator('[data-globe-drawn]')).toBeAttached({ timeout: 30000 });
}

// The hero, the top of the page's one main (since 21 Dec 2026 everything else is under it)
const hero = (page) => page.locator('[data-home-page] .hero');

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
    await expect(page.getByText('Every photo sorted by country and trip, and shared privately with the people you choose.')).toBeVisible();
    expect(await cardIds(page)).toEqual(['392', '764', '036']);
    await expect(page.getByRole('button', { name: /Japan\s*Mount Fuji/ })).toBeVisible();
    // The Earth is painted at the right-hand side of the canvas
    const alpha = await page.locator('[data-home-page] canvas').evaluate((canvas) => {
      const pixel = canvas.getContext('2d').getImageData(Math.floor(canvas.width * 0.9), Math.floor(canvas.height * 0.49), 1, 1);
      return pixel.data[3];
    });
    expect(alpha).toBe(255);
    // A wide screen shows the hero exactly, the picture covering it, "PHOTO ALBUM" ("TRAVEL" until
    // 21 Dec 2026) on one line, and "on your own world map" too, no pause button
    const heroBox = await hero(page).boundingBox();
    expect(Math.round(heroBox.y + heroBox.height)).toBe(page.viewportSize().height);
    expect(await picture.boundingBox()).toEqual(heroBox);
    for (const part of ['h1 strong', 'h1 .h1-under']) {
      const line = page.locator(`[data-home-page] ${part}`);
      expect(await line.evaluate((words) => words.getClientRects().length)).toBe(1);
      // ...inside the introduction's column
      const [lineBox, introBox] = [await line.boundingBox(), await page.locator('[data-home-page] .intro').boundingBox()];
      expect(lineBox.x).toBeGreaterThanOrEqual(introBox.x - 1);
      expect(lineBox.x + lineBox.width).toBeLessThanOrEqual(introBox.x + introBox.width + 1);
    }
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
    await expect(hero(page).getByRole('link', { name: /Open Your Travel Map/ })).toHaveAttribute('href', '/map');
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

  // 21 Dec 2026, the user's wish: the home page "made for perfect seo", showing off the features
  // with lots of pictures, the reasons to use it, the plans, a few questions, and the footer back
  test.describe('under the hero', () => {
    const sections = (page) => page.locator('[data-home-sections]');
    // Every picture under the hero loaded: they're fetched as they near the screen, so the page is
    // scrolled to each first
    async function loadEveryPicture(page) {
      for (const shot of await page.locator('[data-home-shot]').all()) {
        await shot.scrollIntoViewIfNeeded();
        await expect.poll(() => shot.locator('img').evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
      }
    }

    test('says what the site is, shows each feature beside pictures of the site, then the plans, questions and footer', async ({ page }) => {
      const errors = [];
      page.on('pageerror', (error) => errors.push(String(error)));
      await openHome(page);
      // The one main holds it all, after the hero
      const main = page.locator('main#main-content');
      await expect(main.locator('[data-home-sections]')).toHaveCount(1);
      expect(
        await sections(page)
          .locator('h2')
          .evaluateAll((all) => all.map((h2) => h2.textContent.trim())),
      ).toEqual([
        'A travel photo album for everyone',
        'Your travel album, organised by your map',
        'Share it privately, with the people you choose',
        'Your map is free',
        'Plan your next adventure',
        'The moments you only get once',
        'Collect the world as you go',
        'Turn your travels into keepsakes',
        'Start free. Keep everything when you are ready.',
        'Questions, answered',
        'Back to your travels',
      ]);
      // Every picture of the site says what it shows, and loads
      const alts = await sections(page).locator('[data-home-shot] img').evaluateAll((imgs) => imgs.map((img) => img.alt));
      expect(alts.length).toBeGreaterThanOrEqual(16);
      for (const alt of alts) expect(alt.length).toBeGreaterThan(10);
      await loadEveryPicture(page);
      // The plans in the visitor's currency (pounds here), the yearly price as its month
      await expect(page.locator('[data-home-plan="REGULAR"] [data-home-plan-price]')).toHaveText('£4.00 a month, paid yearly');
      await expect(page.locator('[data-home-plan="PREMIUM"] [data-home-plan-price]')).toHaveText('£5.34 a month, paid yearly');
      await expect(page.locator('[data-home-plan="FREE"] [data-home-plan-price]')).toHaveText('Free for good');
      await expect(page.locator('[data-home-plans-buttons]').getByRole('link', { name: 'Compare the plans' })).toHaveAttribute('href', '/pricing');
      // The passport office stamp under "What it is"'s heading, on its left (the user's wish, 21 Dec 2026)
      const heading = await page.locator('#home-introduction-heading').boundingBox();
      const stamp = await page.locator('[data-home-introduction] [data-passport-office-stamp]').boundingBox();
      expect(stamp.y).toBeGreaterThan(heading.y + heading.height);
      const words = await page.locator('[data-home-introduction]').getByText(/is a travel photo album organised/).boundingBox();
      expect(stamp.x + stamp.width).toBeLessThan(words.x);
      // The daily game, from collecting
      await expect(page.getByRole('link', { name: /Guess today’s landmark/ })).toHaveAttribute('href', '/daily-landmark-game');
      // The footer is back (it went with the hero-only page, 27 Nov 2026)
      await expect(page.locator('footer[data-atlas-footer]')).toBeVisible();
      expect(errors).toEqual([]);
    });

    // 21 Dec 2026, the user's wish: "this section should have the banner for founders offer while its available"
    test.describe('while founding places are left', () => {
      test.use({ foundingTaken: 137 });

      test('the plans have the Pricing page’s founders’ banner and their founding prices, the tear lines level', async ({ page }) => {
        await openHome(page);
        const plans = page.locator('[data-home-plans]');
        await plans.scrollIntoViewIfNeeded();
        const banner = plans.locator('[data-founding-offer]');
        await expect(banner).toHaveAttribute('data-founding-offer', '113');
        await expect(banner).toContainText('113 of 250 places left');
        // Over the tickets
        const bannerBox = await banner.boundingBox();
        expect((await plans.locator('[data-home-plan="FREE"]').boundingBox()).y).toBeGreaterThan(bannerBox.y + bannerBox.height);
        // The paid tickets' founding prices, the usual one struck through
        await expect(plans.locator('[data-home-plan="REGULAR"] [data-home-plan-price]')).toHaveText('£3.00 a month, paid yearly');
        await expect(plans.locator('[data-home-plan="REGULAR"] s')).toHaveText('£4.00');
        await expect(plans.locator('[data-home-founding-price="PREMIUM"]')).toBeVisible();
        // Side by side, the three tickets' tear lines level (their notches at one height)
        const notchTops = await plans.locator('[data-home-plan] > div + div').evaluateAll((parts) => parts.map((part) => Math.round(part.getBoundingClientRect().top)));
        expect(new Set(notchTops).size).toBe(1);
        // No price runs out of its ticket (the struck one did, beside the price, on a wide screen):
        // each price line's words end inside the ticket's padding
        for (const ticket of await plans.locator('[data-home-plan]').all()) {
          const ends = await ticket.evaluate((el) => {
            const range = document.createRange();
            range.selectNodeContents(el.querySelector('[data-home-plan-price]').parentElement);
            return { words: range.getBoundingClientRect().right, ticket: el.getBoundingClientRect().right };
          });
          expect(ends.words).toBeLessThan(ends.ticket - 16);
        }
      });
    });

    test('opens one question at a time', async ({ page }) => {
      await openHome(page);
      const questions = page.locator('[data-home-questions]');
      await questions.scrollIntoViewIfNeeded();
      const free = questions.getByRole('button', { name: 'Is it free?' });
      const install = questions.getByRole('button', { name: 'Do I need to download anything?' });
      await free.click();
      await expect(free).toHaveAttribute('aria-expanded', 'true');
      await expect(questions.getByText(/Your map is free for as long as you like/)).toBeVisible();
      await install.click();
      await expect(install).toHaveAttribute('aria-expanded', 'true');
      await expect(free).toHaveAttribute('aria-expanded', 'false');
      await expect(questions.getByText(/where it opens full screen with its own icon/)).toBeVisible();
    });

    test('is the cream paper with navy tickets in light mode, the leather with cream tickets in dark', async ({ page }) => {
      const fill = (locator) =>
        locator.evaluate((element) => {
          const context = document.createElement('canvas').getContext('2d');
          context.fillStyle = getComputedStyle(element).backgroundColor;
          context.fillRect(0, 0, 1, 1);
          return [...context.getImageData(0, 0, 1, 1).data.slice(0, 3)];
        });
      const isNavy = ([red, , blue]) => blue > red + 30 && red < 40;
      const isCream = ([red, green, blue]) => red > 200 && green > 180 && blue > 140;
      await page.emulateMedia({ colorScheme: 'light' });
      await openHome(page);
      await expect(sections(page)).toHaveCSS('background-color', 'rgb(250, 245, 238)'); // --atlas-ground
      const ticket = page.locator('[data-home-plan="FREE"]');
      expect(isNavy(await fill(ticket))).toBe(true);
      expect(isNavy(await fill(page.locator('footer[data-atlas-footer]')))).toBe(true);

      await page.emulateMedia({ colorScheme: 'dark' });
      await expect(sections(page)).toHaveCSS('background-color', 'rgb(4, 41, 91)'); // --atlas-night
      expect(isCream(await fill(ticket))).toBe(true);
      // The bar and the footer stay navy bands
      expect(isNavy(await fill(page.locator('footer[data-atlas-footer]')))).toBe(true);
    });

    test('lays the words over each feature’s pictures on a phone, none wider than the screen', { tag: '@phone' }, async ({ page }) => {
      test.skip(page.viewportSize().width > 760, 'phone only');
      await openHome(page);
      await loadEveryPicture(page);
      // The page never scrolls sideways
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(page.viewportSize().width);
      // Each feature's words come before its pictures
      for (const id of ['album', 'share', 'plan', 'moments', 'keepsakes']) {
        const feature = page.locator(`[data-home-feature="${id}"]`);
        const words = await feature.locator('h2').boundingBox();
        const shots = await feature.locator('[data-home-shots]').boundingBox();
        expect(shots.y, id).toBeGreaterThan(words.y);
      }
    });

    // 23 Dec 2026, the user's wishes: the guides' link and the line under the questions centred on
    // a phone, and each link's underline running on under its arrow with no break
    test('centres the guides’ link and the line under the questions on a phone, each link underlined in one piece', { tag: '@phone' }, async ({ page }) => {
      test.skip(page.viewportSize().width > 760, 'phone only');
      await openHome(page);
      // How far a box's middle is from the middle of its parent's content
      const offCentre = (locator) =>
        locator.evaluate((element) => {
          const box = element.getBoundingClientRect();
          const parent = element.parentElement;
          const outer = parent.getBoundingClientRect();
          const style = getComputedStyle(parent);
          const left = outer.left + parseFloat(style.paddingLeft);
          const right = outer.right - parseFloat(style.paddingRight);
          return Math.abs((box.left + box.right) / 2 - (left + right) / 2);
        });
      const guides = sections(page).locator('[data-home-feature="plan"] [data-home-text-link]');
      if (await guides.count()) {
        await guides.scrollIntoViewIfNeeded();
        expect(await offCentre(guides)).toBeLessThanOrEqual(2);
        await expect(guides).toHaveCSS('text-align', 'center');
      }
      const footer = sections(page).locator('[data-home-questions] [data-faq-card-footer]');
      await footer.scrollIntoViewIfNeeded();
      await expect(footer).toHaveCSS('text-align', 'center');
      // The arrow starts where the words end: the no-break space before it is underlined with them
      for (const link of await sections(page).locator('[data-home-text-link]').all()) {
        const gap = await link.evaluate((element) => {
          const range = document.createRange();
          range.selectNodeContents(element.firstChild);
          const words = [...range.getClientRects()].at(-1);
          const arrow = element.lastElementChild.getBoundingClientRect();
          return Math.abs(arrow.left - words.right);
        });
        expect(gap).toBeLessThanOrEqual(1);
        await expect(link.locator('[aria-hidden="true"]')).toHaveCSS('display', 'inline');
      }
    });
  });

  test('puts the links behind a menu and the globe under the introduction on a phone', { tag: '@phone' }, async ({ page }) => {
    // The page stacks below 761px (and on upright tablets), the picture behind both
    test.skip(page.viewportSize().width > 760, 'phone only');
    await openHome(page);
    const button = await hero(page).getByRole('link', { name: /Open Your Travel Map/ }).boundingBox();
    const globe = await page.getByRole('region', { name: 'Rotating Earth with highlighted countries' }).boundingBox();
    expect(globe.y).toBeGreaterThanOrEqual(button.y + button.height);
    const heroBox = await hero(page).boundingBox();
    expect(await page.locator('[data-hero-picture="home"]').boundingBox()).toEqual(heroBox);
    // The title's two long lines each on one line, inside the screen
    for (const part of ['h1 strong', 'h1 .h1-under']) {
      const line = page.locator(`[data-home-page] ${part}`);
      expect(await line.evaluate((words) => words.getClientRects().length)).toBe(1);
      const box = await line.boundingBox();
      expect(box.x).toBeGreaterThanOrEqual(0);
      expect(box.x + box.width).toBeLessThanOrEqual(page.viewportSize().width);
    }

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
