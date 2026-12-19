import { test, expect } from './fixtures.js';

// The public pages no other test opens: About, the country guides' index, the terms and
// privacy page (and its two anchors), the maintenance page and the 404. Mock mode signs the
// test user in, so the calls to action say "Open your map".

test.describe('Public pages', () => {
  // 17 Dec 2026, the user's design and wish: the bucket list's cream paper, two prints under the
  // title, a good amount of words for search engines, then who it's for, how it works, privacy,
  // who runs it and a way to start
  test('About tells the story, what you can keep, who it is for and how it works, and opens your map', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/about');
    await expect(page.getByRole('heading', { level: 1, name: 'About us' })).toBeVisible();
    const main = page.locator('#main-content');
    await expect(main).toHaveAttribute('aria-labelledby', 'about-title');
    await expect(page.locator('[data-site-page]')).toHaveCSS('background-color', 'rgb(251, 237, 216)'); // --atlas-paper, light mode

    // Two prints and two postmarks, all inside the hero
    const hero = page.locator('[data-about-hero]');
    await expect(hero.locator('[data-about-print] img')).toHaveCount(2);
    const prints = await hero.locator('[data-about-prints]').boundingBox();
    for (const name of ['name', 'stories']) {
      const mark = await hero.locator(`[data-about-postmark="${name}"]`).boundingBox();
      expect(mark.x).toBeGreaterThanOrEqual(prints.x - 1);
      expect(mark.y).toBeGreaterThanOrEqual(prints.y - 1);
      expect(mark.x + mark.width).toBeLessThanOrEqual(prints.x + prints.width + 1);
      expect(mark.y + mark.height).toBeLessThanOrEqual(prints.y + prints.height + 1);
    }

    // Every part, each named by its heading
    for (const name of [
      'Why My Planet View exists',
      'Everything your travels leave behind, on one map',
      'One map for one traveller, two, or the whole family',
      'How it works',
      'Private until you share it',
      'Who runs it',
    ]) {
      await expect(page.getByRole('region', { name, exact: true })).toBeVisible();
    }
    await expect(page.locator('[data-about-feature]')).toHaveCount(9);
    // Who it's for: a photo each, loaded once scrolled to
    for (const id of ['solo', 'couple', 'family']) {
      const photo = page.locator(`[data-about-group="${id}"] img`);
      await photo.scrollIntoViewIfNeeded();
      await expect.poll(() => photo.evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
    }
    // How it works, four steps, under its anchor
    await expect(page.locator('#how-it-works ol > li')).toHaveCount(4);
    // The words on the paper are navy, its links too
    await expect(page.getByRole('heading', { name: 'Why My Planet View exists' })).toHaveCSS('color', 'rgb(3, 29, 55)'); // --atlas-deep
    const policy = page.getByRole('link', { name: 'Read the privacy policy' });
    await expect(policy).toHaveCSS('color', 'rgb(3, 29, 55)');
    await expect(page.getByRole('link', { name: 'Play the daily landmark' })).toHaveAttribute('href', '/daily-landmark-game');

    // Signed in, the call to action opens the map
    const cta = page.getByRole('region', { name: 'Back to your map' });
    const open = cta.getByRole('link', { name: /your My Planet View map/ });
    await expect(open).toHaveText('Open your map');
    await expect(open).toHaveAttribute('href', '/map');
    await open.click();
    await expect(page).toHaveURL(/\/map$/);
  });

  // 23 Nov 2026, the user's wish: a shared map takes nothing to see, said wherever sharing is
  test('every page that explains sharing says a link needs no app and no account', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/about');
    const share = page.locator('[data-about-feature="share"]');
    await expect(share.getByRole('heading', { name: 'Share it, or keep it to yourself' })).toBeVisible();
    await expect(share).toContainText('no app to download and no account to make');
    await expect(page.getByRole('region', { name: 'Private until you share it' })).toContainText('with no app and no account');

    await page.goto('/faq');
    await expect(page.locator('#main-content')).toContainText('Not if you send them the link.');
    await expect(page.locator('#main-content')).toContainText('no app to download, no account and no signing in');

    await page.goto('/pricing');
    await expect(page.getByText('Share links anyone can open in their browser, with no app to download and no account to make.')).toBeVisible();

    await page.goto('/');
    await expect(page.locator('meta[name="description"]').first()).toHaveAttribute('content', /Anyone you send the link to can see it, no app or account needed\./);
  });

  // 3 Dec 2026, the user's wish: the questions in groups, and signing up or the plans at the foot;
  // 17 Dec 2026, the user's design: the bucket list's top and cream paper, three prints of the
  // site, the topics beside one group's questions
  test('the FAQ: its top, topics that show their group, links and a call to action', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/faq');
    await expect(page.getByRole('heading', { level: 1, name: 'FAQ' })).toBeVisible();

    // On the bucket list's cream paper, three prints of the site under a postmark that stays
    // inside the hero (the user's report: over the top print it ran out over the bar)
    await expect(page.locator('[data-site-page]')).toHaveCSS('background-color', 'rgb(251, 237, 216)'); // --atlas-paper, light mode
    const hero = page.locator('[data-faq-hero]');
    await expect(hero.locator('[data-faq-print] img')).toHaveCount(3);
    const postmark = hero.locator('[data-faq-postmark]');
    await expect(postmark).toBeVisible();
    const heroBox = await hero.boundingBox();
    const markBox = await postmark.boundingBox();
    expect(markBox.y).toBeGreaterThanOrEqual(heroBox.y);
    expect(markBox.y + markBox.height).toBeLessThanOrEqual(heroBox.y + heroBox.height + 1);
    expect(markBox.x + markBox.width).toBeLessThanOrEqual(heroBox.x + heroBox.width + 1);

    // One group shows, the first, its topic marked
    const topics = page.getByRole('navigation', { name: 'Browse topics' });
    await expect(topics.locator('a[aria-current="true"]')).toHaveText('Your map');
    await expect(page.getByRole('main').getByRole('heading', { level: 2, name: 'Your map', exact: true })).toBeVisible();
    await expect(page.locator('#faq-cost-question')).toBeHidden();

    // The cards are navy, the cream only on the topics and the questions (the user's wish), the
    // topic showing the site's burgundy chosen tab
    // A fill as red, green and blue, painted on a canvas: a colour mix comes back as color(srgb …)
    const fill = (locator) =>
      locator.evaluate((element) => {
        const context = document.createElement('canvas').getContext('2d');
        context.fillStyle = getComputedStyle(element).backgroundColor;
        context.fillRect(0, 0, 1, 1);
        return [...context.getImageData(0, 0, 1, 1).data.slice(0, 3)];
      });
    const isNavy = ([red, , blue]) => blue > red + 30 && red < 40;
    const isCream = ([red, green, blue]) => red > 200 && green > 180 && blue > 140;
    expect(isNavy(await fill(topics))).toBe(true);
    expect(isNavy(await fill(page.locator('[data-faq-group="faq-your-map"]')))).toBe(true);
    expect(isCream(await fill(topics.getByRole('link', { name: 'Photos' })))).toBe(true);
    expect(isCream(await fill(page.locator('#faq-your-map .faq-question').first()))).toBe(true);
    const [red, green] = await fill(topics.locator('a[aria-current="true"]'));
    expect(red).toBeGreaterThan(green + 20);

    // A topic shows its group, its heading in view and focused
    await topics.getByRole('link', { name: 'Plans and prices' }).click();
    await expect(page).toHaveURL(/\/faq#faq-plans$/);
    const plans = page.getByRole('main').getByRole('heading', { level: 2, name: 'Plans and prices', exact: true });
    await expect(plans).toBeInViewport();
    await expect(plans).toBeFocused();
    await expect(topics.locator('a[aria-current="true"]')).toHaveText('Plans and prices');
    await expect(page.getByRole('main').getByRole('heading', { level: 2, name: 'Your map', exact: true })).toBeHidden();

    // An answer's link sits under its words
    await page.locator('#faq-cost-question').click();
    await expect(page.locator('#faq-cost-question')).toHaveAttribute('aria-expanded', 'true');
    await expect(page.locator('#faq-cost').getByRole('link', { name: 'Compare the plans' })).toHaveAttribute('href', '/pricing');

    // The foot: signed in (mock mode), back to the map or the plans
    const cta = page.getByRole('region', { name: 'Back to your map' });
    await expect(cta.getByRole('link')).toHaveText(['Open your map', 'Compare the plans']);
    await expect(cta.getByRole('link', { name: 'Compare the plans' })).toHaveAttribute('href', '/pricing');

    // Still have a question? To the contact page
    await page.getByRole('region', { name: 'Still have a question?' }).getByRole('link', { name: 'Contact us' }).click();
    await expect(page).toHaveURL(/\/contact$/);

    // Opened at a question in another group, it shows that group and opens there
    await page.goto('/faq#faq-gifts');
    const gifts = page.locator('#faq-gifts-question');
    await expect(gifts).toHaveAttribute('aria-expanded', 'true');
    await expect(gifts).toBeInViewport();
    await expect(page.getByRole('navigation', { name: 'Browse topics' }).locator('a[aria-current="true"]')).toHaveText('Plans and prices');
    await expect(page.locator('#faq-gifts').getByRole('link', { name: 'Give a year of travel' })).toHaveAttribute('href', '/gifts');
  });

  test('the country guides are listed by continent, each linking to its guide', async ({ page }) => {
    await page.goto('/countries');
    await expect(page.getByRole('heading', { level: 1, name: 'Countries' })).toBeVisible();
    const europe = page.getByRole('region', { name: 'Europe', exact: true });
    await expect(europe).toBeVisible();
    const france = europe.getByRole('link', { name: 'France', exact: true });
    await expect(france).toHaveAttribute('href', '/countries/france');
    // On the dev server the guides are drafts, and say so
    await expect(europe.getByText('Draft', { exact: true }).first()).toBeVisible();
    await expect(page.getByRole('region', { name: 'Asia', exact: true }).getByRole('link', { name: 'Japan', exact: true })).toBeVisible();

    // Signed in, the foot of the page goes back to the map
    const start = page.getByRole('region', { name: 'Back to your map' });
    await expect(start.getByRole('link', { name: 'Open your map' })).toHaveAttribute('href', '/map');

    await france.click();
    await expect(page).toHaveURL(/\/countries\/france$/);
    // France is France in French too: its title says it once
    await expect(page.getByRole('heading', { level: 1, name: 'France', exact: true })).toBeVisible();
  });

  // 13 Dec 2026, the user's wishes: a guide's title gives the country's own name after the
  // English, on a row of its own
  test('a country guide’s title gives the English name, then the country’s own on a second row, in its language', async ({ page }) => {
    await page.goto('/countries/germany');
    const title = page.getByRole('heading', { level: 1, name: 'Germany – Deutschland', exact: true });
    await expect(title).toBeVisible();
    await expect(title.locator('bdi')).toHaveAttribute('lang', 'de');
    // Two rows, though one would hold both on this wide screen
    const rows = await title.evaluate((h1) => [...h1.children].map((row) => Math.round(row.getBoundingClientRect().top)));
    expect(rows).toHaveLength(2);
    expect(rows[1]).toBeGreaterThan(rows[0]);
    // The trail keeps the English
    await expect(page.getByRole('navigation', { name: 'Breadcrumb' }).locator('[aria-current="page"]')).toHaveText('Germany');

    await page.goto('/countries/japan');
    const japan = page.getByRole('heading', { level: 1, name: 'Japan – 日本', exact: true });
    await expect(japan).toBeVisible();
    await expect(japan.locator('bdi')).toHaveAttribute('lang', 'ja');
  });

  // The user's wish: "dont split any word mid word". DEUTSCHLAND was split on a phone, and FRANCE
  // in a tablet's narrow column: the title is drawn at each width small enough for its widest
  // word (utils/countries/guideTitle.js)
  test('no word of a guide’s title is split across lines or sticks out, at any width', async ({ page }) => {
    // 36 pages (six guides at six widths): over a minute on CI's runners (14 Dec 2026, both tries)
    test.slow();
    const badWords = (title) =>
      title.evaluate((h1) => {
        const bad = [];
        const box = h1.getBoundingClientRect();
        const walker = document.createTreeWalker(h1, NodeFilter.SHOW_TEXT);
        for (let node = walker.nextNode(); node; node = walker.nextNode()) {
          // Words, cut after a hyphen (where a line may break)
          const word = /[^\s\-‐]+[-‐]?/gu;
          for (let found = word.exec(node.data); found; found = word.exec(node.data)) {
            const range = document.createRange();
            range.setStart(node, found.index);
            range.setEnd(node, found.index + found[0].length);
            const rects = [...range.getClientRects()];
            if (new Set(rects.map((rect) => Math.round(rect.top / 4))).size > 1) bad.push(`split: ${found[0]}`);
            if (rects.some((rect) => rect.right > box.right + 1 || rect.left < box.left - 1)) bad.push(`sticks out: ${found[0]}`);
          }
        }
        return bad;
      });
    // A small phone to a wide screen, the narrowest column of each layout among them (640 and
    // 768: the poster, then the stamp, beside the title)
    for (const width of [320, 412, 640, 768, 1024, 1280]) {
      await page.setViewportSize({ width, height: 800 });
      for (const slug of ['germany', 'hungary', 'kyrgyzstan', 'switzerland', 'liechtenstein', 'france']) {
        await page.goto(`/countries/${slug}`);
        const title = page.locator('#country-title');
        await expect(title).toBeVisible();
        await page.evaluate(() => document.fonts.ready);
        expect(await badWords(title), `${slug} at ${width}px`).toEqual([]);
      }
    }
  });

  // 3 Dec 2026, the user's wish: a search, the first letter and when to go (CountryFinder)
  test('the country guides are found by name, first letter and when they’re good to visit', async ({ page }) => {
    await page.clock.setFixedTime(new Date(2027, 0, 15, 12));
    await page.goto('/countries');
    const finder = page.getByRole('search', { name: 'Find a country guide' });
    const count = finder.locator('[data-country-finder-count]');
    await expect(count).toHaveText(/^Showing all \d+ countries$/);
    const link = (name) => page.getByRole('link', { name, exact: true });

    // By name: anywhere in it, and the continents with none go
    await finder.getByLabel('Search by name').fill('guinea');
    await expect(link('Papua New Guinea')).toBeVisible();
    await expect(link('Guinea-Bissau')).toBeVisible();
    await expect(link('France')).toHaveCount(0);
    await expect(page.getByRole('region', { name: 'Europe', exact: true })).toHaveCount(0);
    await expect(count).toHaveText(/^Showing 4 of \d+ countries$/);
    await finder.getByLabel('Search by name').fill('');

    // At their best this month (January here), then by letter
    await finder.getByLabel('At their best in January').check();
    await finder.locator('[data-letter="M"]').click();
    await expect(finder.locator('[data-letter="M"]')).toHaveAttribute('aria-pressed', 'true');
    await expect(link('Mexico')).toBeVisible();
    await expect(link('Malta')).toHaveCount(0);
    await expect(link('Mongolia')).toHaveCount(0);
    // Good to visit takes in the good months too
    await finder.getByLabel('Good to visit in January').check();
    await expect(link('Malta')).toBeVisible();
    await expect(link('Mongolia')).toHaveCount(0);

    // Z leaves Zimbabwe, good in January, not Zambia
    await finder.locator('[data-letter="Z"]').click();
    await expect(link('Zimbabwe')).toBeVisible();
    await expect(link('Zambia')).toHaveCount(0);
    await expect(count).toHaveText(/^Showing 1 of \d+ countries$/);

    await finder.getByRole('button', { name: 'Clear the filters' }).click();
    await expect(count).toHaveText(/^Showing all \d+ countries$/);
    await expect(link('France')).toBeVisible();
    await expect(finder.getByLabel('Any month')).toBeChecked();
  });

  // 26 Nov 2026, the user's wish: the published guides' festivals with no photo were found one
  // by hand on Commons (images/src/tools/festival-photos.mjs OVERRIDES)
  test('a guide’s festivals show their photos, credited', async ({ page }) => {
    await page.goto('/countries/mexico');
    const festivals = page.locator('section[aria-labelledby="country-festivals-heading"]');
    const carnaval = festivals.locator('li').filter({ hasText: 'Carnaval' }).first();
    await carnaval.scrollIntoViewIfNeeded();
    const photo = carnaval.locator('img');
    await expect(photo).toHaveAttribute('src', /mx-carnaval-\d+\.webp/);
    await expect.poll(() => photo.evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
    await expect(carnaval.locator('figcaption')).toContainText('Photo: ANGELOUX');

    await page.goto('/countries/portugal');
    const saoJoao = page.locator('section[aria-labelledby="country-festivals-heading"] li').filter({ hasText: 'São João' }).first();
    await saoJoao.scrollIntoViewIfNeeded();
    await expect(saoJoao.locator('img')).toHaveAttribute('src', /pt-sao-joao-\d+\.webp/);
  });

  test('the terms and the privacy policy, with a contents card that jumps to each', async ({ page }) => {
    await page.goto('/user-agreements');
    await expect(page.getByRole('heading', { level: 1, name: 'Terms and privacy' })).toBeVisible();
    await expect(page.locator('#legal-version')).toContainText(/Version \d+\.\d+\.\d+, last updated/);
    const terms = page.getByRole('region', { name: 'Terms & Conditions' });
    const privacy = page.getByRole('region', { name: 'Privacy & Data' });
    await expect(terms).toContainText('Plans and prices');
    await expect(privacy).toContainText('Location data in your photos');

    const contents = page.getByRole('navigation', { name: 'Contents' });
    const toPrivacy = contents.getByRole('link', { name: 'Privacy & Data', exact: true }).first();
    await toPrivacy.click();
    await expect(page).toHaveURL(/\/user-agreements#privacy-policy$/);
    await expect(toPrivacy).toHaveAttribute('aria-current', 'true');
    await expect(page.locator('#privacy-policy')).toBeFocused();
    await expect(page.locator('#privacy-policy')).toBeInViewport();
  });

  for (const [anchor, name] of [
    ['terms-and-conditions', 'Terms & Conditions'],
    ['privacy-policy', 'Privacy & Data'],
  ]) {
    test(`a link to #${anchor} opens the page there`, async ({ page }) => {
      await page.goto(`/user-agreements#${anchor}`);
      const card = page.getByRole('region', { name, exact: true });
      await expect(card).toBeVisible();
      // Scrolled to once the lazy page has drawn it (hooks/FocusMainOnRouteChange.js)
      await expect(card.getByRole('heading', { level: 2, name, exact: true })).toBeInViewport();
      await expect(
        page.getByRole('navigation', { name: 'Contents' }).getByRole('link', { name, exact: true }).first(),
      ).toHaveAttribute('aria-current', 'true');
    });
  }

  test('the maintenance page says the site is closed for repairs, with no footer', async ({ page }) => {
    await page.goto('/down-for-maintenance');
    await expect(page.getByRole('heading', { level: 1, name: "We'll be back soon!" })).toBeVisible();
    await expect(page.getByText('Our site is currently undergoing scheduled maintenance.')).toBeVisible();
    await expect(page.getByText('Thank you for your patience.')).toBeVisible();
    await expect(page.getByRole('contentinfo')).toHaveCount(0);
  });

  // 16 Dec 2026, the user's wish: the site's own stamp in the middle of the room under the
  // contact page's "Get in touch" card, beside the postcard; under the card, at the right, and
  // in the middle on a phone (17 Dec 2026, the user's wish)
  test('the contact page has the site’s own stamp under “Get in touch”', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/contact');
    const stamp = page.locator('[data-contact-side] [data-passport-office-stamp]');
    await expect(stamp).toBeVisible({ timeout: 30_000 });
    await expect(stamp).toHaveCSS('color', 'rgb(237, 189, 100)'); // --atlas-gold
    const ticket = await page.locator('[data-boarding-pass]').boundingBox();
    const card = await page.locator('article:has(#contact-blurb-title)').boundingBox();
    const box = await stamp.boundingBox();
    expect(box.y).toBeGreaterThan(card.y + card.height);
    if (page.viewportSize().width >= 1280) {
      // Beside the postcard, in the middle of the room between the card and the postcard's foot
      expect(box.x).toBeGreaterThan(ticket.x + ticket.width);
      expect(box.y + box.height).toBeLessThan(ticket.y + ticket.height);
      const roomMiddle = (card.y + card.height + ticket.y + ticket.height) / 2;
      expect(Math.abs(box.y + box.height / 2 - roomMiddle)).toBeLessThan(12);
      expect(Math.abs(box.x + box.width / 2 - (card.x + card.width / 2))).toBeLessThan(4);
    } else if (page.viewportSize().width < 640) {
      // A phone: below everything, in the middle
      expect(box.y).toBeGreaterThan(ticket.y + ticket.height);
      expect(Math.abs(box.x + box.width / 2 - (card.x + card.width / 2))).toBeLessThan(4);
    } else {
      // Below everything, at the right
      expect(box.y).toBeGreaterThan(ticket.y + ticket.height);
      expect(Math.abs(box.x + box.width - (card.x + card.width))).toBeLessThan(20);
    }
  });

  // 19 Dec 2026, the user's wish: the 404 in the look of the map's "can't be opened" screens
  test('an address that is no page shows the wrong-gate 404, with the ways back', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/no-such-page-here');
    await expect(page.getByRole('heading', { level: 1, name: 'Wrong gate' })).toBeVisible();
    await expect(page.locator('[data-not-found]')).toContainText('Error 404');
    await expect(page.getByRole('main')).toHaveAccessibleDescription('This page has gone missing in transit.');
    await expect(page.locator('meta[name="robots"]').first()).toHaveAttribute('content', /noindex/);
    const sign = page.locator('[data-gate-sign]');
    await expect(sign).toBeVisible();
    await expect(sign.locator('[data-gate-number]')).toContainText('404');
    await expect(sign.locator('[data-gate-stamp]')).toHaveText('No such gate');
    await expect(page.locator('main img')).toHaveCount(0);

    const ways = page.getByRole('navigation', { name: 'Ways back' });
    await expect(ways.getByRole('link')).toHaveText(['Back to the home page', 'Read the FAQ', 'Contact us']);
    await ways.getByRole('link', { name: 'Read the FAQ' }).click();
    await expect(page).toHaveURL(/\/faq$/);
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  });

  test('the 404’s card is navy in light mode and cream in dark, its gate sign navy in both', async ({ page }) => {
    // A fill as red, green and blue, painted on a canvas: a colour mix comes back as color(srgb …)
    const fill = (locator) =>
      locator.evaluate((element) => {
        const context = document.createElement('canvas').getContext('2d');
        context.fillStyle = getComputedStyle(element).backgroundColor;
        context.fillRect(0, 0, 1, 1);
        return [...context.getImageData(0, 0, 1, 1).data.slice(0, 3)];
      });
    const isNavy = ([red, , blue]) => blue > red + 20 && red < 40;
    const isCream = ([red, green, blue]) => red > 200 && green > 180 && blue > 140;
    await page.emulateMedia({ colorScheme: 'light' });
    await page.goto('/no-such-page-here');
    const card = page.locator('[data-not-found]');
    const sign = page.locator('[data-gate-sign]');
    await expect(sign).toBeVisible();
    for (const [colorScheme, cardLooksRight] of [
      ['light', isNavy],
      ['dark', isCream],
    ]) {
      await page.emulateMedia({ colorScheme });
      // The browser restyles a moment after the switch
      await expect.poll(async () => cardLooksRight(await fill(card)), { message: colorScheme }).toBe(true);
      expect(isNavy(await fill(sign)), colorScheme).toBe(true);
    }
  });
});

// The atlas look on every public page (3 Dec 2026, the user's wish: the home page's style for
// them all): the site's bar, the navy page, cards edged in gold and the book serif; what's drawn
// outside the page (the cookie pop-up, a dialog) takes it too; the map keeps its own
test.describe('The atlas look', () => {
  const PAGES = ['/about', '/faq', '/pricing', '/contact', '/user-agreements', '/countries', '/countries/france', '/where-to-go/january', '/no-such-page-here'];
  const NAVY_PANEL = 'rgb(5, 35, 63)'; // --atlas-panel
  const RAISED = 'rgb(10, 44, 80)'; // --atlas-raised, the poster look's parchment there

  test('every public page is an atlas page: the bar, one main, the footer band and the serif', { tag: '@phone' }, async ({ page }) => {
    for (const address of PAGES) {
      await page.goto(address);
      await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
      const sitePage = page.locator('[data-site-page]');
      await expect(sitePage.locator('[data-site-bar]'), address).toHaveCount(1);
      await expect(sitePage.locator('main#main-content'), address).toHaveCount(1);
      await expect(page.locator('footer[data-atlas-footer]'), address).toHaveCount(1);
      await expect(page.locator('html'), address).toHaveAttribute('data-site-look', 'atlas');
      // Gelasio, the same on every device (3 Dec 2026, the user's decision), its file loaded
      const font = await page.getByRole('heading', { level: 1 }).evaluate((h1) => getComputedStyle(h1).fontFamily);
      expect(font, address).toMatch(/^"?Gelasio"?, Georgia/);
      await expect
        .poll(() => page.evaluate(() => [...document.fonts].some((face) => face.family.replace(/"/g, '') === 'Gelasio' && face.status === 'loaded')), { message: address })
        .toBe(true);
    }
  });

  test('the cards are navy, and the cookie choice and a dialog opened on the page take the look', async ({ page }) => {
    await page.goto('/countries/france');
    const overview = page.locator('[data-atlas-card]').first();
    await expect(overview).toHaveCSS('background-color', NAVY_PANEL);

    await page.getByRole('contentinfo').getByRole('button', { name: 'Cookie settings' }).click();
    const cookies = page.getByRole('dialog', { name: 'Cookie choices' });
    await expect(cookies).toBeVisible();
    await expect(cookies).toHaveCSS('background-color', RAISED);
    await page.keyboard.press('Escape');
    await expect(cookies).toHaveCount(0);

    await page.getByRole('button', { name: /Travel Desk/ }).first().click();
    const desk = page.getByRole('dialog', { name: /Travel Desk/ });
    await expect(desk).toBeVisible();
    await expect(desk).toHaveCSS('background-color', NAVY_PANEL);
  });

  // 3 Dec 2026, the user's wish: every page but the map in the atlas look, the signed-in ones,
  // the trip page and the share pages too; the passport's book keeps the poster look. A test
  // a page: each loads its own code, slow the first time on the dev server
  const OTHERS = ['/account', '/challenges', '/vs', '/gifts', '/compare', '/import', '/trips/trip-usa', '/guess/GWHR-2WAS-7MAP', '/postcard/PST2-CRD8-FRNC', '/maps/map-home/passport'];
  for (const address of OTHERS) {
    test(`${address} is an atlas page too`, { tag: '@phone' }, async ({ page }) => {
      await page.goto(address);
      const sitePage = page.locator('[data-site-page]');
      // The page itself, not the loading screen while its code downloads
      const heading = sitePage.locator('main h1').first();
      await expect(heading).toBeAttached({ timeout: 30_000 });
      await expect(sitePage.locator('[data-site-bar]')).toHaveCount(1);
      await expect(sitePage.locator('main#main-content')).toHaveCount(1);
      await expect(page.locator('footer[data-atlas-footer]')).toHaveCount(1);
      await expect(page.locator('html')).toHaveAttribute('data-site-look', 'atlas');
      // Retried: a page's loading heading ("Opening the trip") can give way to its own just as
      // it's read, and a heading taken off the page has no style ("")
      await expect(heading).toHaveCSS('font-family', /^"?Gelasio"?, Georgia/);
    });
  }

  test('the passport’s book keeps its own look on its atlas page', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/maps/map-home/passport');
    // A poster-look island, its titles in its own type, while the page around it is the atlas's;
    // its text in the site's Gelasio, as the map's (4 Dec 2026, the user's wish: it was Poppins)
    const book = page.getByRole('region', { name: 'Passport book' }).locator('.poster-look');
    await expect(book).toHaveCount(1, { timeout: 30_000 });
    expect(await book.evaluate((el) => getComputedStyle(el).fontFamily)).toMatch(/^"?Gelasio"?, Georgia/);
    expect(await book.evaluate((el) => getComputedStyle(el).getPropertyValue('--font-travel').trim())).toMatch(/^'?"?TravelFont/);
    const bar = page.getByRole('navigation', { name: 'Passport pages' });
    expect(await bar.evaluate((el) => el.closest('.poster-look'))).toBeNull();
  });

  // 17 Dec 2026, the user's wish: the bucket list page is how every page but the map looks in
  // light mode (the cream paper, navy cards), its navy copy how they look in dark mode (the dark
  // leather, 3 Dec 2026, and cream cards), by the device's setting; the bar and footer navy in
  // both, and what's drawn outside the page (the cookie pop-up, a dialog) follows the cards
  test('light mode is the cream paper and navy cards, dark mode the dark leather and cream cards', async ({ page }) => {
    // A fill as red, green and blue, painted on a canvas: a colour mix comes back as color(srgb …)
    const fill = (locator) =>
      locator.evaluate((element) => {
        const context = document.createElement('canvas').getContext('2d');
        context.fillStyle = getComputedStyle(element).backgroundColor;
        context.fillRect(0, 0, 1, 1);
        return [...context.getImageData(0, 0, 1, 1).data.slice(0, 3)];
      });
    const isNavy = ([red, , blue]) => blue > red + 30 && red < 40;
    const isCream = ([red, green, blue]) => red > 200 && green > 180 && blue > 140;
    const groundOf = () =>
      page.locator('[data-site-page]').evaluate((el) => {
        const style = getComputedStyle(el);
        return { colour: style.backgroundColor, image: style.backgroundImage, repeat: style.backgroundRepeat };
      });

    for (const address of ['/contact', '/about', '/account']) {
      await page.emulateMedia({ colorScheme: 'light' });
      await page.goto(address);
      const sitePage = page.locator('[data-site-page]');
      await expect(sitePage.locator('main h1').first()).toBeAttached({ timeout: 30_000 });
      const light = await groundOf();
      expect(light.colour, address).toBe('rgb(251, 237, 216)'); // --atlas-paper
      expect(light.image, address).toBe('none');
      // Its title over the gold swash
      await expect(sitePage.locator('main h1 + [data-gold-swash], main h1 ~ [data-gold-swash]').first(), address).toBeAttached();
      expect(isNavy(await fill(page.locator('[data-site-bar]'))), address).toBe(true);

      await page.emulateMedia({ colorScheme: 'dark' });
      // The browser restyles a moment after the switch
      await expect(sitePage).toHaveCSS('background-color', 'rgb(4, 41, 91)'); // --atlas-night
      const dark = await groundOf();
      expect(dark.colour, address).toBe('rgb(4, 41, 91)'); // --atlas-night
      expect(dark.image, address).toMatch(/^url\(".*dark-leather[^"]*\.png[^"]*"\)$/);
      expect(dark.repeat, address).toBe('repeat');
      expect(isNavy(await fill(page.locator('[data-site-bar]'))), address).toBe(true);
      expect(isNavy(await fill(page.locator('footer[data-atlas-footer]'))), address).toBe(true);
      const tile = await page.evaluate(async (url) => {
        const reply = await fetch(url);
        return { ok: reply.ok, type: reply.headers.get('content-type') };
      }, dark.image.slice(5, -2));
      expect(tile.ok, address).toBe(true);
      expect(tile.type, address).toContain('image/png');
    }

    // On a guide: the overview card, the cookie choice and the Travel Desk navy in light mode, cream in dark
    await page.emulateMedia({ colorScheme: 'light' });
    await page.goto('/countries/france');
    await expect(page.locator('main h1').first()).toBeVisible({ timeout: 30_000 });
    const overview = page.locator('[data-atlas-card]').first();
    const cookies = page.getByRole('dialog', { name: 'Cookie choices' });
    const desk = page.getByRole('dialog', { name: /Travel Desk/ });
    for (const [colorScheme, looksRight] of [
      ['light', isNavy],
      ['dark', isCream],
    ]) {
      await page.emulateMedia({ colorScheme });
      await expect.poll(async () => looksRight(await fill(overview)), { message: colorScheme }).toBe(true);
      await page.getByRole('contentinfo').getByRole('button', { name: 'Cookie settings' }).click();
      await expect(cookies).toBeVisible();
      expect(looksRight(await fill(cookies)), colorScheme).toBe(true);
      await page.keyboard.press('Escape');
      await expect(cookies).toHaveCount(0);
      await page.getByRole('button', { name: /Travel Desk/ }).first().click();
      await expect(desk).toBeVisible();
      expect(looksRight(await fill(desk)), colorScheme).toBe(true);
      await page.keyboard.press('Escape');
      await expect(desk).toHaveCount(0);
    }
  });

  // The slideshow and the album's photo viewer stay navy in dark mode: photos on the dark
  test('a slideshow keeps its navy in dark mode', async ({ page }) => {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.goto('/show/SPN2-SHW8-TRP5');
    const show = page.locator('[data-keep-navy]').first();
    await expect(show).toBeVisible({ timeout: 30_000 });
    // The navy set's words cream, where the page's cards (the cream set) have navy
    const words = await show.evaluate((el) => {
      const style = getComputedStyle(el);
      return { ink: style.getPropertyValue('--set-ink').trim(), cream: style.getPropertyValue('--atlas-cream').trim() };
    });
    expect(words.ink).toBe(words.cream);
  });

  // 14 Dec 2026, the user's pick of six button ideas, "option 2", for every quiet button:
  // raised navy, where it was a see-through pill with a gold edge ("plain blue buttons")
  test('a quiet button is raised navy, on a page and on the map, and its edge turns gold under the pointer', async ({ page }) => {
    const lookOf = (button) =>
      button.evaluate((el) => {
        const style = getComputedStyle(el);
        return { fill: style.backgroundColor, image: style.backgroundImage, edge: style.borderTopColor, ink: style.color, radius: style.borderTopLeftRadius };
      });
    const expectRaised = (look, where) => {
      expect(look.fill, where).toBe('rgb(10, 44, 80)'); // --atlas-raised
      expect(look.image, where).toBe('linear-gradient(rgb(12, 55, 98), rgb(10, 44, 80))'); // --atlas-field to --atlas-raised
      expect(look.edge, where).toBe('rgb(185, 148, 79)'); // --atlas-gold-muted
      expect(look.ink, where).toBe('rgb(255, 237, 201)'); // --atlas-cream
      expect(look.radius, where).toBe('999px');
    };

    // The FAQ's "Compare the plans", beside its call to action
    await page.goto('/faq');
    const compare = page.locator('a.btn-paper', { hasText: 'Compare the plans' });
    await expect(compare).toBeVisible({ timeout: 30_000 });
    expectRaised(await lookOf(compare), '/faq');

    // Settings' "Show the tips", on the map
    await page.goto('/map');
    await expect(page.locator('[data-map-loading]')).toHaveCount(0, { timeout: 30_000 });
    await page.getByRole('navigation', { name: 'Map tools' }).getByRole('button', { name: 'Map settings', exact: true }).click();
    // In Settings' Preferences (18 Dec 2026, the user's redesign of Settings)
    await page.locator('[data-settings-nav]').getByRole('button', { name: 'Preferences', exact: true }).click();
    const tips = page.getByRole('button', { name: 'Show the tips', exact: true });
    await tips.scrollIntoViewIfNeeded();
    await page.mouse.move(0, 0);
    expectRaised(await lookOf(tips), '/map');
    await tips.hover();
    await expect.poll(async () => (await lookOf(tips)).edge).toBe('rgb(237, 189, 100)'); // --atlas-gold
  });

  // 4 Dec 2026, the user's wish: "the map itself is fine but all the containers need to match
  // the rest of the site". The map page (and a shared map) is in the atlas look, with the map's
  // drawing a poster-look island: its tokens the poster's, the page's the atlas's
  for (const address of ['/map', '/shared/K7QX-M2PA-9RTW']) {
    test(`${address}: the containers are the atlas’s, the map keeps its own look`, async ({ page }) => {
      await page.goto(address);
      const map = page.getByRole('application', { name: /: world map$/ });
      await expect(map).toBeVisible({ timeout: 30_000 });
      await expect(page.locator('[data-map-loading]')).toHaveCount(0);
      await expect(page.locator('html')).toHaveAttribute('data-site-look', 'atlas');
      await expect(page.locator('html')).not.toHaveAttribute('data-map-theme', /.*/);
      expect(await map.evaluate((el) => el.classList.contains('poster-look'))).toBe(true);
      const tokens = await map.evaluate((el) => {
        const read = (node, name) => getComputedStyle(node).getPropertyValue(name).trim();
        return {
          map: read(el, '--poster-red'),
          page: read(document.body, '--poster-red'),
          mapCorner: read(el, '--radius-lg'),
          pageCorner: read(document.body, '--radius-lg'),
        };
      });
      expect(tokens.map).toBe('#ef4444');
      expect(tokens.page).toBe('#ffda84');
      expect(tokens.mapCorner).toBe('0');
      expect(tokens.pageCorner).toBe('12px');

      // A panel over it is an atlas card
      const toolbar = page.getByRole('navigation', { name: 'Map tools' });
      await toolbar.getByRole('button', { name: 'Travel statistics', exact: true }).click();
      const stats = page.locator('[data-map-panels] [data-atlas-card]').first();
      await expect(stats).toBeVisible({ timeout: 30_000 });
      await expect(stats.locator('.atlas-rule').first()).toBeAttached();
    });
  }
});
