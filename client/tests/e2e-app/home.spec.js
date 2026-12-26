import { test, expect, signOut, HOME_MAP, HOME_TITLE } from './fixtures.js';

// The home page (components/home/). Its top since 24 Dec 2026 is from the hero lab (the
// user's pick: "thats perfect lets use it on the home page"): the title, the tag line, three slim
// navy tickets and two buttons, beside a photo spread of the world map's screenshot and three travel
// photos with stamps round them, over a faint world map on the navy; the screen's height under
// the bar on a desktop, no more. The globe that turned there before is gone (the user's answer, the
// same day). Mock mode is signed in as the test user.
const HOME = '/';

async function openHome(page) {
  await page.goto(HOME);
  await expect(page.getByRole('heading', { level: 1, name: HOME_TITLE })).toBeVisible();
}

// The top of the page's one main (since 21 Dec 2026 everything else is under it)
const hero = (page) => page.locator('[data-home-hero]');

// Every picture in the photo spread loaded
const spreadLoaded = (page) =>
  page.locator('[data-home-spread] img').evaluateAll((imgs) => imgs.length === 4 && imgs.every((img) => img.complete && img.naturalWidth > 0));

// How many lines the title's big words take
const titleLines = (page) =>
  page.locator('#home-heading > span').first().evaluate((span) => {
    const range = document.createRange();
    range.selectNodeContents(span);
    return new Set([...range.getClientRects()].filter((rect) => rect.width > 1).map((rect) => Math.round(rect.top))).size;
  });

test.describe('The home page', () => {
  test('shows the title, its three tickets and the photo spread of the map and three photos on one screen, indexed', async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await openHome(page);
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'index,follow,max-image-preview:large');
    await expect(hero(page).getByText('Picture your travel.')).toBeVisible();
    const tickets = hero(page).locator('[data-home-ticket]');
    await expect(tickets).toHaveCount(3);
    await expect(tickets.nth(0)).toContainText('Every photo on its country and trip');
    await expect(tickets.nth(1)).toContainText('Privately, with the people you choose');
    await expect(tickets.nth(2)).toContainText('Free for as long as you like');
    // Nothing under the buttons (24 Dec 2026, the user's word: "this text wasnt in the mock up")
    await expect(hero(page).locator('blockquote, figure, [data-community-count]')).toHaveCount(0);
    // The world map's screenshot and three photos, loaded, and nine stamps round them (Hakone's
    // since 24 Dec 2026)
    await expect(hero(page).locator('[data-home-photo]')).toHaveCount(4);
    await expect.poll(() => spreadLoaded(page)).toBe(true);
    await expect(hero(page).locator('[data-home-stamp]')).toHaveCount(9);
    // No globe, destination cards, photo dialog or picture behind
    await expect(page.locator('[data-home-page] canvas, [data-destination], [data-hero-picture], [role="dialog"]')).toHaveCount(0);
    // A desktop: the screen's height under the bar exactly, "YOUR TRAVEL PHOTO ALBUM" on two
    // lines, the photo spread beside the words, and nothing past the screen's edge
    await page.evaluate(() => document.fonts.ready);
    const heroBox = await hero(page).boundingBox();
    expect(Math.round(heroBox.y + heroBox.height)).toBe(page.viewportSize().height);
    expect(await titleLines(page)).toBe(2);
    const [title, spread] = [await page.locator('#home-heading').boundingBox(), await hero(page).locator('[data-home-spread]').boundingBox()];
    expect(spread.x).toBeGreaterThan(title.x + title.width);
    expect(spread.y + spread.height).toBeLessThanOrEqual(heroBox.y + heroBox.height);
    for (const box of await tickets.evaluateAll((all) => all.map((ticket) => ticket.getBoundingClientRect().toJSON()))) {
      expect(box.right).toBeLessThanOrEqual(spread.x);
    }
    expect(errors).toEqual([]);
  });

  test('stays the screen’s height on a short laptop screen, the title still on two lines', async ({ page }) => {
    await page.setViewportSize({ width: 1366, height: 657 });
    await openHome(page);
    await page.evaluate(() => document.fonts.ready);
    const heroBox = await hero(page).boundingBox();
    expect(Math.round(heroBox.y + heroBox.height)).toBe(657);
    expect(await titleLines(page)).toBe(2);
    const button = await hero(page).getByRole('link', { name: /Open Your Travel Map/ }).boundingBox();
    expect(button.y + button.height).toBeLessThanOrEqual(657);
  });

  test('has the site’s real links, and its button opens the map', async ({ page }) => {
    await openHome(page);
    const nav = page.getByRole('navigation', { name: 'Main' });
    // Signed in, Passport in Pricing's place (3 Dec 2026, the user's wish)
    for (const name of ['Home', 'My Map', 'Challenges', 'About', 'FAQ', 'Passport', 'Scrapbook', 'Contact', 'Account']) {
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

  test('signed out, the top’s buttons start a free map and show how it works', async ({ page }) => {
    await signOut(page);
    await expect(hero(page).getByRole('link', { name: /Start Your Free Map/ })).toHaveAttribute('href', '/sign-up');
    await expect(hero(page).getByRole('link', { name: 'See how it works', exact: true })).toHaveAttribute('href', '/about');
    // Both with the plane arrow after their words (24 Dec 2026, the user's wish)
    await expect(hero(page).locator('a.btn-atlas svg[data-plane-arrow="right"], a.btn-paper svg[data-plane-arrow="right"]')).toHaveCount(2);
    await expect(hero(page).getByRole('link', { name: /Open Your Travel Map/ })).toHaveCount(0);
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
      // 26 Dec 2026, the user's wish: the badges picture is the share card's look with the badges on
      // it, in one piece that fits the frame
      await expect(sections(page).locator('[data-home-shot="badges"] img')).toHaveAttribute('alt', /^The Ten countries badge’s share card/);
      // The collecting pictures in the user's order (26 Dec 2026, "swap these two around", twice)
      const keys = await sections(page).locator('[data-home-shot]').evaluateAll((all) => all.map((shot) => shot.getAttribute('data-home-shot')));
      expect(keys.slice(keys.indexOf('passport'), keys.indexOf('starry') + 1)).toEqual(['passport', 'countrymap', 'stats', 'flights', 'badges', 'starry']);
      // The plans in the visitor's currency (pounds here), the yearly price as its month
      await expect(page.locator('[data-home-plan="REGULAR"] [data-home-plan-price]')).toHaveText('£4.00 a month, paid yearly');
      await expect(page.locator('[data-home-plan="PREMIUM"] [data-home-plan-price]')).toHaveText('£5.34 a month, paid yearly');
      await expect(page.locator('[data-home-plan="FREE"] [data-home-plan-price]')).toHaveText('Free for good');
      await expect(page.locator('[data-home-plans-buttons]').getByRole('link', { name: 'Compare the plans' })).toHaveAttribute('href', '/pricing');
      await expect(page.locator('[data-home-plans-buttons] a svg[data-plane-arrow="right"]')).toHaveCount(2);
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

      // 24 Dec 2026, the user's wish: "a big smart stamp like this on the left of the founders
      // member info component": the passport office's stamp, inside the banner on its left, clear
      // of its words; on a phone the words fill the banner, so none
      test('the founders’ banner has the passport office’s stamp on its left, clear of its words', async ({ page }) => {
        await openHome(page);
        const banner = page.locator('[data-home-plans] [data-founding-offer]');
        await banner.scrollIntoViewIfNeeded();
        const stamp = banner.locator('[data-founding-stamp] [data-passport-office-stamp]');
        if (page.viewportSize().width < 768) {
          await expect(stamp).toBeHidden();
          return;
        }
        await expect(stamp).toBeVisible();
        const box = await banner.boundingBox();
        const mark = await stamp.boundingBox();
        const words = await banner.locator('p').boundingBox();
        expect(mark.width).toBeGreaterThanOrEqual(120);
        expect(mark.x).toBeGreaterThan(box.x);
        expect(mark.x + mark.width).toBeLessThan(words.x);
        expect(mark.y).toBeGreaterThanOrEqual(box.y);
        expect(mark.y + mark.height).toBeLessThanOrEqual(box.y + box.height);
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

    // 25 Dec 2026, the user: "make the text in these containers on the home page 1px smaller for
    // all page sizes"
    test('the features’ tickets’ words are 1px under the page’s size at every width', async ({ page }) => {
      await openHome(page);
      const words = page.locator('[data-home-point-words]').first();
      await words.scrollIntoViewIfNeeded();
      for (const width of [390, 820, 1100, 1440]) {
        await page.setViewportSize({ width, height: 900 });
        const sizes = await words.evaluate((el) => [parseFloat(getComputedStyle(el).fontSize), parseFloat(getComputedStyle(el.parentElement).fontSize)]);
        expect(sizes[1] - sizes[0], `${width}px`).toBeCloseTo(1, 1);
      }
    });

    test('is the cream paper with navy tickets in light mode, the navy with cream tickets in dark', async ({ page }) => {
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
        const arrow = link.locator('[data-inline-plane-arrow]');
        await expect(arrow).toHaveCSS('display', 'inline');
        // The plane arrow (24 Dec 2026, the user's wish), drawn inside the link's box, over the
        // spaces its underline runs under
        const plane = await arrow.locator('svg[data-plane-arrow="right"]').boundingBox();
        const box = await link.boundingBox();
        expect(plane.width).toBeGreaterThan(8);
        expect(plane.x + plane.width).toBeLessThanOrEqual(box.x + box.width + 1);
      }
    });
  });

  test('puts the links behind a menu and the photo spread under the words on a phone', { tag: '@phone' }, async ({ page }) => {
    test.skip(page.viewportSize().width > 760, 'phone only');
    await openHome(page);
    const button = await hero(page).getByRole('link', { name: /Open Your Travel Map/ }).boundingBox();
    const spread = await hero(page).locator('[data-home-spread]').boundingBox();
    expect(spread.y).toBeGreaterThanOrEqual(button.y + button.height);
    await expect.poll(() => spreadLoaded(page)).toBe(true);
    // The title, the tickets and the buttons inside the screen
    const width = page.viewportSize().width;
    const boxes = await hero(page)
      .locator('#home-heading, [data-home-ticket], a')
      .evaluateAll((all) => all.map((el) => el.getBoundingClientRect().toJSON()));
    expect(boxes.length).toBe(6);
    for (const box of boxes) {
      expect(box.left).toBeGreaterThanOrEqual(0);
      expect(box.right).toBeLessThanOrEqual(width);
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

  // 24 Dec 2026, the user's wishes: city stamps and postmarks where the user marked them, the hero's
  // Hakone over Fuji's photo
  // 25 Dec 2026, the user's wishes on a phone: "The map just gets bunched up at the top of the
  // page. I want it to come down further", and "these buttons should be centered on phones and the
  // plane needs to be in the same place on both and the text start from the same position"
  test('on a phone the faint world comes down behind the words, and the buttons are centred and lined up', { tag: '@phone' }, async ({ page }) => {
    await openHome(page);
    const width = page.viewportSize().width;
    const world = await hero(page).locator('[data-home-world]').boundingBox();
    const top = await hero(page).boundingBox();
    expect(Math.round(world.y)).toBe(Math.round(top.y));
    if (width >= 1024) {
      // A wide screen keeps the whole map across its width
      expect(Math.round(world.x)).toBe(0);
      expect(Math.round(world.width)).toBe(width);
      return;
    }
    // Bigger than the screen, its middle in the middle, the sides cut, the page never wider
    expect(world.width).toBeGreaterThan(width * 1.5);
    expect(Math.abs(world.x + world.width / 2 - width / 2)).toBeLessThan(2);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    if (width >= 640) return;
    // On a phone, down past the title to the tagline
    const tagline = await hero(page).locator('[data-home-tagline]').boundingBox();
    expect(world.y + world.height).toBeGreaterThan(tagline.y);
    // The buttons one above the other, as wide as each other, centred under the tickets, their
    // words starting at one place and their planes in line
    const tickets = await hero(page).locator('ul').first().boundingBox();
    const parts = await hero(page)
      .locator('[data-home-buttons] a')
      .evaluateAll((links) => links.map((a) => ({ box: a.getBoundingClientRect().toJSON(), words: a.querySelector('span').getBoundingClientRect().left, plane: a.querySelector('[data-plane-arrow]').getBoundingClientRect().left })));
    expect(parts).toHaveLength(2);
    const [first, second] = parts;
    expect(second.box.top).toBeGreaterThan(first.box.bottom);
    expect(Math.abs(first.box.width - second.box.width)).toBeLessThan(1);
    expect(Math.abs(first.box.left + first.box.width / 2 - (tickets.x + tickets.width / 2))).toBeLessThan(2);
    expect(Math.abs(first.words - second.words)).toBeLessThan(1);
    expect(Math.abs(first.plane - second.plane)).toBeLessThan(1);
  });

  // 25 Dec 2026, the user's report at about 1090 wide, "on this size screen there are no plane
  // icons on hte buttons they seem to grow bigger as i widen the page": from lg to xl the two stack
  // at one width, words at one start and planes in line; side by side from xl; at every width each
  // plane its full size and the buttons inside the words' column
  test('the top’s two buttons keep their planes at full size at every desktop width', async ({ page }) => {
    await openHome(page);
    for (const width of [1024, 1090, 1180, 1279, 1280, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      const parts = await hero(page)
        .locator('[data-home-buttons]')
        .evaluate((group) => ({
          room: group.parentElement.getBoundingClientRect().right,
          links: [...group.querySelectorAll('a')].map((a) => {
            const plane = a.querySelector('[data-plane-arrow]').getBoundingClientRect();
            return { box: a.getBoundingClientRect().toJSON(), words: a.querySelector('span').getBoundingClientRect().left, plane: plane.width, planeLeft: plane.left, em: parseFloat(getComputedStyle(a).fontSize), scroll: a.scrollWidth - a.clientWidth };
          }),
        }));
      expect(parts.links).toHaveLength(2);
      for (const link of parts.links) {
        expect(link.plane, `${width}: the plane's width`).toBeCloseTo(link.em * 1.3, 0);
        expect(link.scroll, `${width}: nothing spills`).toBeLessThanOrEqual(0);
        expect(link.box.right, `${width}: inside the words' column`).toBeLessThanOrEqual(parts.room + 0.5);
      }
      const [first, second] = parts.links;
      if (width < 1280) {
        expect(second.box.top, `${width}: stacked`).toBeGreaterThan(first.box.bottom);
        expect(Math.abs(first.box.width - second.box.width)).toBeLessThan(1);
        expect(Math.abs(first.words - second.words)).toBeLessThan(1);
        expect(Math.abs(first.planeLeft - second.planeLeft)).toBeLessThan(1);
      } else {
        expect(Math.abs(first.box.top - second.box.top), `${width}: side by side`).toBeLessThan(1);
      }
    }
  });

  // 25 Dec 2026, the user's pick of Claude's ideas for the phone's first screen: "A photo beside
  // the title", in the navy its set lines leave; then "its covering the text and missing from some
  // sizes where its needed. i think we need it on tablets as well", and "i want the two images you
  // just mocked up": clear of every word at every width from phones to tablets, none on desktops
  test('two travel prints sit beside the title on phones and tablets, clear of every word', { tag: '@phone' }, async ({ page }) => {
    await openHome(page);
    const prints = hero(page).locator('[data-home-title-print]');
    const sizes = page.viewportSize().width < 640 ? [null, 360, 390, 540] : [null, 640, 768, 1000];
    for (const size of sizes) {
      if (size) await page.setViewportSize({ width: size, height: 900 });
      const width = page.viewportSize().width;
      if (width >= 1024) {
        await expect(prints.first()).toBeHidden();
        await expect(prints.last()).toBeHidden();
        continue;
      }
      // Bangkok always; the Iguaçu Falls from 390px, with no stamp (the user: "remove the stamp
      // over the image"); Bangkok's only where Bangkok is alone
      const both = width >= 390;
      await expect(hero(page).locator('[data-home-title-print="bangkok"]')).toBeVisible();
      await expect(hero(page).locator('[data-home-title-print="076"]')).toBeVisible({ visible: both });
      await expect(hero(page).locator('[data-home-title-stamp="bangkok"]')).toBeVisible({ visible: !both });
      await expect(hero(page).locator('[data-home-title-print="076"] [data-home-title-stamp]')).toHaveCount(0);
      await expect
        .poll(() => prints.evaluateAll((all) => all.filter((el) => el.getClientRects().length).every((el) => el.querySelector('img').complete && el.querySelector('img').naturalWidth > 0)))
        .toBe(true);
      const found = await hero(page).evaluate((top) => {
        const lines = (el) => {
          const range = document.createRange();
          range.selectNodeContents(el);
          return [...range.getClientRects()].filter((rect) => rect.width > 2);
        };
        const words = top.querySelector('[data-home-title-words]');
        const texts = [top.querySelector('#home-heading'), top.querySelector('[data-home-tagline]'), top.querySelector('p')].flatMap(lines);
        const boxes = [...top.querySelectorAll('[data-home-ticket], [data-home-buttons] a')].map((el) => el.getBoundingClientRect());
        const shown = [...top.querySelectorAll('[data-home-title-print] .deckle-shadow, [data-home-title-stamp]')].filter((el) => el.getClientRects().length);
        const parts = shown.map((el) => el.getBoundingClientRect());
        const hit = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
        return {
          titleLines: lines(words).length,
          widest: Math.max(...lines(words).map((rect) => rect.right)),
          left: Math.min(...parts.map((part) => part.left)),
          top: Math.min(...parts.map((part) => part.top)),
          right: Math.max(...parts.map((part) => part.right)),
          bottom: Math.max(...parts.map((part) => part.bottom)),
          hits: parts.filter((part) => [...texts, ...boxes].some((rect) => hit(part, rect))).length,
          headingTop: top.querySelector('#home-heading').getBoundingClientRect().top,
        };
      });
      // The title's lines set: a word a line on a phone, two on a tablet
      expect(found.titleLines).toBe(width < 640 ? 4 : 2);
      // Past its longest line, beside it, on the first screen, touching no word, ticket or button
      expect(found.left).toBeGreaterThan(found.widest);
      expect(found.top).toBeLessThan(found.headingTop + 40);
      expect(found.bottom).toBeLessThan(page.viewportSize().height);
      expect(found.hits).toBe(0);
      // Cut by the screen's edge on a narrow phone, the page never wider
      if (width <= 412) expect(found.right).toBeGreaterThan(width + 20);
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    }
    // None on a screen under 360px, where too little of them would show
    await page.setViewportSize({ width: 320, height: 640 });
    await expect(prints.first()).toBeHidden();
    await expect(prints.last()).toBeHidden();
  });

  // 26 Dec 2026, the user's wish: all the tickets' text one size smaller on phones
  test('the tickets’ words are a size smaller on a phone than from a tablet up', async ({ page }) => {
    const sizes = () =>
      hero(page).locator('[data-home-ticket]').evaluateAll((tickets) =>
        tickets.map((ticket) => {
          const stub = ticket.firstElementChild;
          const [line, small] = stub.nextElementSibling.children;
          return [stub, line, small].map((el) => getComputedStyle(el).fontSize);
        }),
      );
    await page.setViewportSize({ width: 390, height: 844 });
    await openHome(page);
    await expect.poll(sizes).toEqual(Array(3).fill(['14px', '14px', '10px']));
    await page.setViewportSize({ width: 768, height: 1024 });
    await expect.poll(sizes).toEqual(Array(3).fill(['18px', '16px', '11px']));
  });

  // 25 Dec 2026, the user's wish: "try colouring in a few countries" on the faint world: seven
  // groups of the page's own countries in the map's visited colours, over the land, under the edges
  test('the faint world has a few countries coloured in, in the map’s visited colours', { tag: '@phone' }, async ({ page }) => {
    await openHome(page);
    const layers = await hero(page)
      .locator('.home-world')
      .evaluateAll((all) =>
        all.map((el) => {
          const style = getComputedStyle(el);
          const probe = document.createElement('span');
          probe.style.color = el.dataset.homeWorldVisit ? `var(--map-visit-${el.dataset.homeWorldVisit})` : '';
          document.body.append(probe);
          const want = getComputedStyle(probe).color;
          probe.remove();
          return { visit: el.dataset.homeWorldVisit ?? null, mask: style.maskImage || style.webkitMaskImage, fill: style.backgroundColor, want, opacity: style.opacity, height: el.getBoundingClientRect().height };
        }),
      );
    // None in lavender (6) since the Dominican Republic went to Italy's coral
    expect(layers.map((layer) => layer.visit)).toEqual([null, '1', '2', '3', '4', '5', '7', null]);
    // Each its own picture (small ones come inlined, so by their contents, not their names)
    expect(new Set(layers.slice(1, 7).map((layer) => layer.mask)).size).toBe(6);
    for (const layer of layers.slice(1, 7)) {
      expect(layer.mask).toMatch(/^url\(/);
      expect(layer.fill).toBe(layer.want);
      expect(layer.opacity).toBe('0.45');
      expect(layer.height).toBeGreaterThan(100);
    }
  });

  test('the stamps the user placed all show, none past the page’s edge', async ({ page }) => {
    await page.setViewportSize({ width: 1400, height: 900 });
    await openHome(page);
    const marks = [
      page.locator('[data-home-stamp="hakone"]'),
      ...['NEW YORK', 'MARRAKESH', 'LA HABANA', 'ROME'].map((city) => page.locator(`[data-home-city-stamp="${city}"]`)),
      page.locator('[data-home-extra-postmark="keepsakes-2"]'),
    ];
    for (const mark of marks) {
      await mark.scrollIntoViewIfNeeded();
      await expect(mark).toBeVisible();
      const box = await mark.boundingBox();
      expect(box.width).toBeGreaterThan(40);
      expect(box.x).toBeGreaterThanOrEqual(0);
      expect(box.x + box.width).toBeLessThanOrEqual(1400);
    }
    // and the page never scrolls sideways for them
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(1400);
  });

  // 24 Dec 2026, the user: "wrong green colour for stamps in the hero, we have been using the same
  // colour throughout": the hero's Hakone and its site's-name postmark in the green of the page's
  // other green stamps (Rome's), never a green of their own
  test('the hero’s green stamps are the page’s one green', async ({ page }) => {
    await openHome(page);
    const ink = (selector, pick) => page.locator(selector).first().evaluate((el, which) => getComputedStyle(el)[which], pick);
    const rome = await ink('[data-home-city-stamp="ROME"] [class*="stroke-poster-green"]', 'stroke');
    expect(rome).toMatch(/^rgb/);
    expect(await ink('[data-home-stamp="hakone"] [class*="stroke-poster-green"]', 'stroke')).toBe(rome);
    expect(await ink('[data-home-stamp="name"]', 'color')).toBe(rome);
  });

  // 24 Dec 2026, the user's wish: "a row of 4 images just like this from the challenges page"
  // between the members' words and the questions
  test.describe('with members’ words to show', () => {
  test.use({ memberSamples: true });
  test('a row of four travel photos lies between the members’ words and the questions', async ({ page }) => {
    await page.setViewportSize({ width: 1400, height: 900 });
    await openHome(page);
    const row = page.locator('[data-home-row-prints]');
    await row.scrollIntoViewIfNeeded();
    const prints = row.locator('[data-home-row-print]');
    await expect(prints).toHaveCount(4);
    await expect.poll(() => prints.locator('img').evaluateAll((imgs) => imgs.every((img) => img.complete && img.naturalWidth > 0))).toBe(true);
    // Under the quotes, over the questions
    const [quotes, box, questions] = await Promise.all([
      page.locator('[data-home-quote]').first().boundingBox(),
      row.boundingBox(),
      page.getByRole('heading', { name: 'Questions, answered' }).boundingBox(),
    ]);
    expect(box.y).toBeGreaterThan(quotes.y + quotes.height);
    expect(box.y + box.height).toBeLessThan(questions.y);
    // half the sections' gap either side of it (the same day, the user's wish)
    const gapOf = (locator) => locator.evaluate((el) => parseFloat(getComputedStyle(el).rowGap));
    const [band, sections] = await Promise.all([gapOf(page.locator('[data-home-row-band]')), gapOf(page.locator('[data-home-row-band]').locator('..'))]);
    expect(band).toBe(sections / 2);
    await expect(row.locator('[data-home-row-stamp]')).toHaveCount(2);
    await expect(row.locator('[data-home-row-postmark]')).toHaveCount(3);
  });
  });

  // 24 Dec 2026, the user's wish: the Kyoto stamp down "so it overlaps the image below it and the
  // background map"
  test('the hero’s Kyoto stamp lies across the map and the beach photo’s corner', async ({ page }) => {
    await page.setViewportSize({ width: 1400, height: 900 });
    await openHome(page);
    const spread = page.locator('[data-home-spread]');
    const [kyoto, map, beach] = await Promise.all([
      spread.locator('[data-home-stamp="kyoto"]').boundingBox(),
      spread.locator('[data-home-photo="world"]').boundingBox(),
      spread.locator('[data-home-photo="764"]').boundingBox(),
    ]);
    const overlap = (a, b) => Math.max(0, Math.min(a.x + a.width, b.x + b.width) - Math.max(a.x, b.x)) * Math.max(0, Math.min(a.y + a.height, b.y + b.height) - Math.max(a.y, b.y));
    const area = kyoto.width * kyoto.height;
    expect(overlap(kyoto, beach)).toBeGreaterThan(area * 0.15);
    // and part of it on the map beside the photo
    expect(kyoto.x).toBeLessThan(beach.x);
    expect(overlap(kyoto, map)).toBeGreaterThan(area * 0.5);
  });

  // 24 Dec 2026, the user's wish: the album's postmark "right and up a bit", off its buttons (only
  // the album's; the other rows keep theirs)
  test('the album’s postmark sits past its bigger picture’s top corner, on the screen', async ({ page }) => {
    await page.setViewportSize({ width: 1400, height: 900 });
    await openHome(page);
    const shots = page.locator('[data-home-shots="album"]');
    await shots.scrollIntoViewIfNeeded();
    const [box, print, mark] = await Promise.all([
      shots.boundingBox(),
      shots.locator('[data-home-shot]').first().boundingBox(),
      shots.locator('[data-home-postmark]').boundingBox(),
    ]);
    const middle = mark.x + mark.width / 2;
    // Its middle at or past the picture's right edge, its top above the picture's
    expect(middle).toBeGreaterThan(print.x + print.width - mark.width * 0.25);
    expect(mark.y).toBeLessThan(print.y);
    expect(mark.x + mark.width).toBeLessThanOrEqual(Math.min(1400, box.x + box.width + mark.width * 0.1));
  });

  // 24 Dec 2026, the user's wishes: not a map (the planning row below shows one) but Thailand's
  // celebration, and no empty space below the buttons
  test('“Your map is free” shows Thailand’s celebration and is only as tall as its words', async ({ page }) => {
    await page.setViewportSize({ width: 1400, height: 900 });
    await openHome(page);
    const banner = page.locator('[data-home-free]');
    await banner.scrollIntoViewIfNeeded();
    const photo = banner.locator('[data-home-free-photo]');
    await expect(photo).toHaveAttribute('data-home-free-photo', 'celebrate');
    await expect.poll(() => photo.locator('img').evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
    const [ticket, words, picture] = await Promise.all([banner.boundingBox(), banner.locator(':scope > div').first().boundingBox(), photo.boundingBox()]);
    // The words set the height; the photo fills it, cropped, and runs to the ticket's foot (the
    // ticket's own border, a pixel each side, between them)
    expect(Math.abs(ticket.height - words.height)).toBeLessThanOrEqual(3);
    expect(Math.abs(picture.y + picture.height - (ticket.y + ticket.height))).toBeLessThanOrEqual(2);
    expect(picture.height).toBeGreaterThan(200);
  });

  // 26 Dec 2026, the user's wish: the celebration "bigger so we have less empty black space"
  test('“Your map is free” draws its celebration big on a wide screen, its photo still over the whole of its part', async ({ page }) => {
    await page.setViewportSize({ width: 1920, height: 1000 });
    await openHome(page);
    const photo = page.locator('[data-home-free-photo]');
    const img = photo.locator('img');
    // 1920 sets the photo's part wide, 1280 nearly square (the words take more lines)
    for (const width of [1920, 1280]) {
      await page.setViewportSize({ width, height: 1000 });
      await photo.scrollIntoViewIfNeeded();
      await expect(img).toHaveAttribute('data-photo-focused', '');
      const [part, drawn] = await Promise.all([photo.boundingBox(), img.boundingBox()]);
      expect(drawn.x).toBeLessThanOrEqual(part.x + 0.5);
      expect(drawn.y).toBeLessThanOrEqual(part.y + 0.5);
      expect(drawn.x + drawn.width).toBeGreaterThanOrEqual(part.x + part.width - 0.5);
      expect(drawn.y + drawn.height).toBeGreaterThanOrEqual(part.y + part.height - 0.5);
      // The celebration is 360 of the screenshot's 640px across: four fifths of the wide part
      if (width === 1920) expect((drawn.width * 360) / 640 / part.width).toBeCloseTo(0.8, 2);
    }
  });
});
