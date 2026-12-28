import { test, expect, goInApp, signOut } from './fixtures.js';

// The public pages no other test opens: About, the country guides' index, the terms and
// privacy page (and its two anchors), the maintenance page and the 404. Mock mode signs the
// test user in, so the calls to action say "Open your map".

// A lined kicker's room from its left gold line to its words, and from its words' widest line to
// its right gold line, in pixels (each word measured on its own: a line's last letter's spacing is
// blank, so taken off)
function kickerGaps(kicker) {
  const [left, words, right] = kicker.children;
  const ends = new Map();
  const walker = document.createTreeWalker(words, NodeFilter.SHOW_TEXT);
  for (let text = walker.nextNode(); text; text = walker.nextNode()) {
    for (const word of text.data.matchAll(/\S+/g)) {
      const range = document.createRange();
      range.setStart(text, word.index);
      range.setEnd(text, word.index + word[0].length);
      for (const rect of range.getClientRects()) {
        const line = Math.round(rect.top);
        const at = ends.get(line) ?? { left: rect.left, right: rect.right };
        ends.set(line, { left: Math.min(at.left, rect.left), right: Math.max(at.right, rect.right) });
      }
    }
  }
  const lines = [...ends.values()];
  const spacing = parseFloat(getComputedStyle(words).letterSpacing) || 0;
  return {
    lines: lines.length,
    left: Math.min(...lines.map((line) => line.left)) - left.getBoundingClientRect().right,
    right: right.getBoundingClientRect().left - (Math.max(...lines.map((line) => line.right)) - spacing),
  };
}

test.describe('Public pages', () => {
  // 20 Dec 2026, the user's wish: the Pricing page's "photo on the right" for every banner back to
  // the map, "the same style of this choose your travel class container", with "a image of a map"
  test('every banner back to the map is the ticket with a compass on an old map, its photo on the right or on top', { tag: '@phone' }, async ({ page }) => {
    const wide = page.viewportSize().width >= 1024;
    // The daily landmark's is the United States' map with its landmarks (21 Dec 2026, the user's wish)
    const pictures = { '/about': 'world-map', '/faq': 'world-map', '/daily-landmark-game': 'united-states-landmarks-map' };
    for (const [path, picture] of Object.entries(pictures)) {
      await page.goto(path);
      const banner = page.locator('section[data-call-to-action]');
      await banner.scrollIntoViewIfNeeded();
      await expect(banner).toHaveClass(/stub-ticket/);
      const photo = banner.locator(`[data-call-to-action-photo="${picture}"] img`);
      await expect.poll(() => photo.evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
      // A link to the map (signed in, as mock mode is) and the dashed line under the title
      await expect(banner.locator('a').first()).toHaveAttribute('href', '/map');
      await expect(banner.locator('[data-call-to-action-line="across"]')).toHaveCSS('border-top-style', 'dashed');
      const title = await banner.getByRole('heading', { level: 2 }).boundingBox();
      const shown = await photo.boundingBox();
      const edge = await banner.boundingBox();
      // The photo runs out to the ticket's edge
      expect(Math.abs(shown.x + shown.width - (edge.x + edge.width))).toBeLessThanOrEqual(1.5);
      // and the ticket's dashed line runs over it, as on About's group cards (21 Dec 2026, the
      // user's report): drawn again over the whole ticket, above the photo, under the notches
      const line = banner.locator('[data-ticket-line]');
      await expect(line).toHaveCSS('outline-style', 'dashed');
      await expect(line).toHaveCSS('z-index', '1');
      const drawn = await line.boundingBox();
      expect(Math.abs(drawn.width - edge.width)).toBeLessThanOrEqual(2.5);
      expect(Math.abs(drawn.height - edge.height)).toBeLessThanOrEqual(2.5);
      await expect(banner.locator('[data-call-to-action-line="down"] .atlas-navy').first()).toHaveCSS('z-index', '2');
      if (wide) expect(shown.x).toBeGreaterThan(title.x + title.width);
      else expect(shown.y + shown.height).toBeLessThan(title.y);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
    }
  });

  // 17 Dec 2026, the user's design and wish: the bucket list's cream paper, two prints under the
  // title, a good amount of words for search engines, then who it's for, how it works, privacy,
  // who runs it and a way to start
  test('About tells the story, what you can keep, who it is for and how it works, and opens your map', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/about');
    await expect(page.getByRole('heading', { level: 1, name: 'About us' })).toBeVisible();
    const main = page.locator('#main-content');
    await expect(main).toHaveAttribute('aria-labelledby', 'about-title');
    await expect(page.locator('[data-site-page]')).toHaveCSS('background-color', 'rgb(250, 245, 238)'); // --atlas-ground, light mode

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
    // France's and Turkey's country stamps (22 Dec 2026, the user's wish: "a combination of these
    // country stamps and the little stamps"), inside the hero (on a phone France's pokes above the
    // prints, half over the left one's top edge): Turkey's in the middle, across the feet, and
    // France's half way across the left print
    const heroBox = await hero.boundingBox();
    for (const code of ['FR', 'TR']) {
      const mark = await hero.locator(`[data-about-stamp="${code}"]`).boundingBox();
      expect(mark.y).toBeGreaterThanOrEqual(heroBox.y);
      expect(mark.x).toBeGreaterThanOrEqual(heroBox.x - 1);
      expect(mark.x + mark.width).toBeLessThanOrEqual(heroBox.x + heroBox.width + 1);
    }
    const turkey = await hero.locator('[data-about-stamp="TR"]').boundingBox();
    expect(Math.abs(turkey.x + turkey.width / 2 - (prints.x + prints.width / 2))).toBeLessThan(prints.width * 0.04);
    const [france, sunset] = await Promise.all([hero.locator('[data-about-stamp="FR"]').boundingBox(), hero.locator('[data-about-print="friends-sunset"]').boundingBox()]);
    expect(Math.abs(france.x + france.width / 2 - (sunset.x + sunset.width / 2))).toBeLessThan(sunset.width * 0.08);
    // its middle on the print's top edge, not over the photo's dark figures (23 Dec 2026)
    expect(france.y + france.height / 2).toBeLessThan(sunset.y + sunset.height * 0.12);
    // The sunset, then the mountain river (20 Dec 2026, the user's wishes: in Neuschwanstein's and
    // Humayun's Tomb's places)
    await expect(hero.locator('[data-about-print]').first()).toHaveAttribute('data-about-print', 'friends-sunset');
    await expect(hero.locator('[data-about-print]').last()).toHaveAttribute('data-about-print', 'mountain-river');
    // On a phone each postmark is moved in diagonally, close to the prints (20 Dec 2026, the
    // user's wish): the brown one in from the left edge and just under the left print's foot, the
    // red one in from the right edge and over the right print's top
    if (page.viewportSize().width < 640) {
      const box = (selector) => hero.locator(selector).boundingBox();
      const [name, stories, left, right] = await Promise.all([
        box('[data-about-postmark="name"]'),
        box('[data-about-postmark="stories"]'),
        box('[data-about-print="friends-sunset"]'),
        box('[data-about-print="mountain-river"]'),
      ]);
      expect(name.x - prints.x).toBeGreaterThan(prints.width * 0.1);
      expect(name.y - (left.y + left.height)).toBeLessThan(prints.width * 0.03);
      expect(prints.x + prints.width - (stories.x + stories.width)).toBeGreaterThan(prints.width * 0.04);
      expect(stories.y + stories.height).toBeGreaterThan(right.y);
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
    // Each a ticket, its icon on a stub behind a dashed perforation (19 Dec 2026, the user's wish)
    const stub = page.locator('[data-about-feature="map"] [data-tear-off]');
    await expect(stub).toBeVisible();
    await expect(stub).toContainText('No. 01');
    await expect(stub).toHaveCSS(page.viewportSize().width < 640 ? 'border-bottom-style' : 'border-right-style', 'dashed');
    // The privacy promise's ticks in the site's burgundy (the same day, the user's wish)
    await expect(page.locator('[data-about-privacy] .about-tick').first()).toHaveCSS('color', 'rgb(116, 32, 21)'); // --atlas-red-top
    // Its two links one under the other in the middle on a phone, side by side from the left wider
    // (20 Dec 2026, the user's wish)
    const privacyLinks = page.locator('[data-about-privacy-links]');
    const linksBox = await privacyLinks.boundingBox();
    const linkBoxes = await privacyLinks.locator('a').evaluateAll((all) => all.map((a) => a.getBoundingClientRect().toJSON()));
    expect(linkBoxes).toHaveLength(2);
    if (page.viewportSize().width < 640) {
      for (const box of linkBoxes) expect(Math.abs(box.x + box.width / 2 - (linksBox.x + linksBox.width / 2))).toBeLessThanOrEqual(2);
      expect(linkBoxes[1].y).toBeGreaterThan(linkBoxes[0].y + linkBoxes[0].height - 1);
    } else {
      expect(Math.abs(linkBoxes[0].x - linksBox.x)).toBeLessThanOrEqual(2);
      expect(Math.abs(linkBoxes[1].y - linkBoxes[0].y)).toBeLessThanOrEqual(2);
    }
    // Who runs it: "Send us a message" in the middle on a phone, at the words' left wider (the same day)
    const whoRuns = page.locator('[data-about-who]');
    // The stage name, never the real one the legal pages give (26 Dec 2026, the user's choice)
    await expect(whoRuns).toContainText('My Planet View is built and run by Tom Harrison.');
    await expect(whoRuns).not.toContainText(/Brockington|Byte Toast/);
    const messageButton = whoRuns.locator('a.btn-poster', { hasText: 'Send us a message' });
    const whoWords = await whoRuns.locator('p').last().boundingBox();
    const messageBox = await messageButton.boundingBox();
    if (page.viewportSize().width < 640) {
      expect(Math.abs(messageBox.x + messageBox.width / 2 - (whoWords.x + whoWords.width / 2))).toBeLessThanOrEqual(2);
    } else {
      expect(Math.abs(messageBox.x - whoWords.x)).toBeLessThanOrEqual(2);
    }
    // Who it's for: a photo each, loaded once scrolled to
    for (const id of ['solo', 'couple', 'family']) {
      const photo = page.locator(`[data-about-group="${id}"] img`);
      await photo.scrollIntoViewIfNeeded();
      await expect.poll(() => photo.evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
    }
    // Each a ticket (20 Dec 2026, the user's wish): its photo above a dashed perforation, its
    // stamp below it with its title under it from its left edge (19 Dec 2026: no empty strip
    // down the left)
    for (const id of ['solo', 'couple', 'family']) {
      const card = page.locator(`[data-about-group="${id}"]`);
      await expect(card).toHaveCSS('outline-style', 'dashed');
      const perforation = card.locator('[data-about-group-perforation]');
      await expect(perforation).toHaveCSS('border-top-style', 'dashed');
      const photo = await card.locator('[data-about-group-photo]').boundingBox();
      const line = await perforation.boundingBox();
      const stamp = await card.locator('[data-about-group-stamp]').boundingBox();
      const title = await card.locator('h3').boundingBox();
      expect(photo.y + photo.height).toBeLessThanOrEqual(line.y);
      // The photo runs out to the ticket's edge, past its dashed line, so the ticket's own rounded
      // corners cut it (20 Dec 2026, the user's wish: set inside, its corners missed the line's)
      const edge = await card.boundingBox();
      expect(Math.abs(photo.x - edge.x)).toBeLessThanOrEqual(1.5);
      expect(Math.abs(photo.y - edge.y)).toBeLessThanOrEqual(1.5);
      expect(Math.abs(photo.x + photo.width - (edge.x + edge.width))).toBeLessThanOrEqual(1.5);
      expect(stamp.y).toBeGreaterThan(line.y);
      // The stamp is tilted, so its box is a few pixels wider than the stamp
      expect(Math.abs(title.x - stamp.x)).toBeLessThan(6);
      expect(title.y).toBeGreaterThan(stamp.y + stamp.height - 4);
      // At its foot its own gold trails to a drawing, no barcode (20 Dec 2026, the user's wish),
      // under the words and inside the ticket
      const trail = card.locator(`[data-about-group-trail="${id}"]`);
      await expect(trail).toBeVisible();
      await expect(card.locator('[data-barcode]')).toHaveCount(0);
      const trailBox = await trail.boundingBox();
      const words = await card.locator('[data-about-group-words] > p').boundingBox();
      const ticket = await card.boundingBox();
      expect(trailBox.y).toBeGreaterThanOrEqual(words.y + words.height);
      expect(trailBox.x + trailBox.width).toBeLessThanOrEqual(ticket.x + ticket.width);
      expect(trailBox.y + trailBox.height).toBeLessThanOrEqual(ticket.y + ticket.height);
    }
    // How it works: each step ticket's own mark beside "Step 01", no barcode (20 Dec 2026, the
    // user's wish), inside the ticket's top row
    const stepCards = page.locator('[data-about-step-card]');
    await expect(stepCards).toHaveCount(4);
    await expect(page.locator('#how-it-works [data-barcode]')).toHaveCount(0);
    for (const [index, step] of ['start', 'colour', 'photos', 'share'].entries()) {
      const card = stepCards.nth(index);
      const mark = card.locator(`[data-about-step-mark="${step}"]`);
      await mark.scrollIntoViewIfNeeded();
      await expect(mark).toBeVisible();
      const markBox = await mark.boundingBox();
      const line = await card.locator('[data-about-step-perforation]').boundingBox();
      const cardBox = await card.boundingBox();
      expect(markBox.y + markBox.height).toBeLessThanOrEqual(line.y);
      expect(markBox.x + markBox.width).toBeLessThanOrEqual(cardBox.x + cardBox.width);
    }
    // The banner to the plans, its photo loaded once scrolled to (19 Dec 2026, the user's wish)
    const plans = page.getByRole('region', { name: 'Choose your travel class' });
    await plans.scrollIntoViewIfNeeded();
    await expect(plans.getByRole('link', { name: 'Compare the plans' })).toHaveAttribute('href', '/pricing');
    await expect.poll(() => plans.locator('img').evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
    // A ticket (20 Dec 2026, the user's wish): the photo on the right behind a dashed perforation
    // from lg, across the top on a phone, its perforation under it
    const plansPhoto = await plans.locator('[data-about-plans-photo]').boundingBox();
    const plansTitle = await plans.getByRole('heading', { name: 'Choose your travel class' }).boundingBox();
    const down = plans.locator('[data-about-plans-line="down"]');
    // The photo runs out to the ticket's edge, past its dashed line, so the ticket's own rounded
    // corners cut it (20 Dec 2026, the user's wish): its top and right edges the ticket's
    const plansEdge = await plans.boundingBox();
    expect(Math.abs(plansPhoto.y - plansEdge.y)).toBeLessThanOrEqual(1.5);
    expect(Math.abs(plansPhoto.x + plansPhoto.width - (plansEdge.x + plansEdge.width))).toBeLessThanOrEqual(1.5);
    if (page.viewportSize().width >= 1024) {
      await expect(down).toHaveCSS('border-left-style', 'dashed');
      expect(plansPhoto.x).toBeGreaterThan(plansTitle.x + plansTitle.width);
      // and its foot the ticket's
      expect(Math.abs(plansPhoto.y + plansPhoto.height - (plansEdge.y + plansEdge.height))).toBeLessThanOrEqual(1.5);
    } else {
      await expect(down).toHaveCSS('border-bottom-style', 'dashed');
      expect(plansPhoto.y + plansPhoto.height).toBeLessThan(plansTitle.y);
      // and its left edge the ticket's
      expect(Math.abs(plansPhoto.x - plansEdge.x)).toBeLessThanOrEqual(1.5);
    }
    // How it works, four steps, under its anchor
    await expect(page.locator('#how-it-works ol > li')).toHaveCount(4);
    // Under it three prints of one size, scattered as the guides' index's (20 Dec 2026, the user's
    // wish), each photo loaded once scrolled to
    const band = page.locator('[data-about-band-prints]');
    await band.scrollIntoViewIfNeeded();
    const howBox = await page.locator('#how-it-works').boundingBox();
    expect((await band.boundingBox()).y).toBeGreaterThan(howBox.y + howBox.height);
    const bandPrints = band.locator('[data-about-band-print]');
    await expect(bandPrints).toHaveCount(3);
    const printWidths = await bandPrints.evaluateAll((prints) => prints.map((print) => print.offsetWidth));
    expect(Math.max(...printWidths) - Math.min(...printWidths)).toBeLessThanOrEqual(1);
    for (const img of await band.locator('img').all()) {
      await expect.poll(() => img.evaluate((el) => el.complete && el.naturalWidth > 0)).toBe(true);
    }
    // Two city stamps on any screen, the Maldives' on a phone too (23 Dec 2026), inside the band
    const bandBox = await band.boundingBox();
    for (const code of ['CH', 'MV']) {
      const stamp = band.locator(`[data-about-band-stamp="${code}"]`);
      await expect(stamp).toBeVisible();
      const box = await stamp.boundingBox();
      expect(box.x + box.width).toBeLessThanOrEqual(bandBox.x + bandBox.width + 1);
    }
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
    await expect(page.locator('meta[name="description"]').first()).toHaveAttribute('content', /shared privately with the people you choose\. Your map is free, with nothing to install\./);
  });

  // 3 Dec 2026, the user's wish: the questions in groups, and signing up or the plans at the foot;
  // 17 Dec 2026, the user's design: the bucket list's top and cream paper, three prints of the
  // site, the topics beside one group's questions
  test('the FAQ: its top, topics that show their group, links and a call to action', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/faq');
    await expect(page.getByRole('heading', { level: 1, name: 'My Planet View FAQ', exact: true })).toBeVisible();
    // Its title says what the answers cover (the SEO review of 26 Dec 2026, section 5)
    await expect(page).toHaveTitle('FAQ: privacy, sharing, photos and plans | My Planet View');

    // On the bucket list's cream paper, three prints of the site under a postmark that stays
    // inside the hero (the user's report: over the top print it ran out over the bar)
    await expect(page.locator('[data-site-page]')).toHaveCSS('background-color', 'rgb(250, 245, 238)'); // --atlas-ground, light mode
    const hero = page.locator('[data-faq-hero]');
    await expect(hero.locator('[data-faq-print] img')).toHaveCount(4);
    // Five stamps (19 Dec 2026, the user's wish: "add some more stamps"; the fifth, "Passport
    // control" on the passport, 20 Dec 2026), since 22 Dec 2026 four postmarks and the United
    // States' country stamp on its map's print, every one inside it
    // and since 23 Dec 2026 France's country stamp in "Questions answered"'s place
    await expect(hero.locator('[data-faq-postmark]')).toHaveCount(3);
    await expect(hero.locator('[data-faq-stamp="US"]')).toHaveCount(1);
    await expect(hero.locator('[data-faq-stamp="FR"]')).toHaveCount(1);
    const postmarks = hero.locator('[data-faq-postmark], [data-faq-stamp]');
    const heroBox = await hero.boundingBox();
    for (const postmark of await postmarks.all()) {
      await expect(postmark).toBeVisible();
      const markBox = await postmark.boundingBox();
      expect(markBox.y).toBeGreaterThanOrEqual(heroBox.y);
      expect(markBox.y + markBox.height).toBeLessThanOrEqual(heroBox.y + heroBox.height + 1);
      expect(markBox.x + markBox.width).toBeLessThanOrEqual(heroBox.x + heroBox.width + 1);
    }

    // The kicker's gold lines as far from its words on either side, its words wrapped on a phone
    // too (20 Dec 2026, the user's report: the right one sat far off past "ASKED")
    await page.evaluate(() => document.fonts.ready);
    const gaps = await hero.locator('p:has(> [data-kicker-words])').evaluate(kickerGaps);
    expect(gaps.lines).toBe(test.info().project.name === 'phone' ? 2 : 1);
    expect(gaps.left).toBeGreaterThan(8);
    expect(Math.abs(gaps.left - gaps.right)).toBeLessThanOrEqual(1.5);

    // On a phone the words are centred (20 Dec 2026, the user's wish), the title and the swash in
    // the middle of the column; beside the prints they start at its left
    const heroWords = hero.locator('[data-words-align]');
    const onPhone = test.info().project.name === 'phone';
    await expect(heroWords).toHaveCSS('text-align', onPhone ? 'center' : 'start');
    const column = await heroWords.boundingBox();
    const title = await hero.locator('h1').boundingBox();
    const swash = await hero.locator('[data-gold-swash]').boundingBox();
    const middleOf = (box) => box.x + box.width / 2;
    if (onPhone) {
      expect(Math.abs(middleOf(title) - middleOf(column))).toBeLessThanOrEqual(2);
      expect(Math.abs(middleOf(swash) - middleOf(column))).toBeLessThanOrEqual(2);
    } else {
      expect(Math.abs(swash.x - title.x)).toBeLessThanOrEqual(2);
    }

    // One group shows, the first, its topic marked
    const topics = page.getByRole('navigation', { name: 'Browse topics' });
    await expect(topics.locator('a[aria-current="true"]')).toHaveText('Your map');
    await expect(page.getByRole('main').getByRole('heading', { level: 2, name: 'Your map', exact: true })).toBeVisible();
    await expect(page.locator('#faq-cost-question')).toBeHidden();

    // The cards are navy, the cream only on the topics and the questions (the user's wish), the
    // topic showing the site's burgundy chosen tab
    // A fill as red, green and blue, painted on a canvas: a colour mix comes back as color(srgb …)
    // (the site bar's colour is on its ::before since 22 Dec 2026, so `pseudo` reads that)
    const fill = (locator, pseudo = null) =>
      locator.evaluate((element, pseudoElement) => {
        const context = document.createElement('canvas').getContext('2d');
        context.fillStyle = getComputedStyle(element, pseudoElement).backgroundColor;
        context.fillRect(0, 0, 1, 1);
        return [...context.getImageData(0, 0, 1, 1).data.slice(0, 3)];
      }, pseudo);
    const isNavy = ([red, , blue]) => blue > red + 30 && red < 40;
    const isCream = ([red, green, blue]) => red > 200 && green > 180 && blue > 140;
    expect(isNavy(await fill(topics))).toBe(true);
    expect(isNavy(await fill(page.locator('[data-faq-group="faq-your-map"]')))).toBe(true);
    expect(isCream(await fill(topics.getByRole('link', { name: 'Photos' })))).toBe(true);
    expect(isCream(await fill(page.locator('#faq-your-map .faq-question').first()))).toBe(true);
    const [red, green] = await fill(topics.locator('a[aria-current="true"]'));
    expect(red).toBeGreaterThan(green + 20);
    // No ring round its icon, just the gold icon on the burgundy (21 Dec 2026, the user's wish:
    // "remove the circle from around the selected icon on the faq page")
    const chosenIcon = topics.locator('a[aria-current="true"] .faq-topic-icon');
    await expect(chosenIcon).toHaveCSS('border-top-color', 'rgba(0, 0, 0, 0)');
    await expect(chosenIcon).toHaveCSS('background-color', 'rgba(0, 0, 0, 0)');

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
    await expect(cta.getByRole('link')).toHaveText(['Open map', 'Compare plans']);
    // Each on one line (21 Dec 2026, the user's wish: "Open your map" wrapped onto two)
    for (const link of await cta.getByRole('link').all()) expect(await link.locator('span').first().evaluate((words) => words.getClientRects().length)).toBe(1);
    await expect(cta.getByRole('link', { name: 'Compare plans' })).toHaveAttribute('href', '/pricing');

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

  // Audit 4, X1 (26 Dec 2026): a shut answer was only squeezed to no height, so Tab went onto its
  // links unseen. Shut, it's inert: Tab goes from one question to the next.
  test('the FAQ: Tab from a shut question goes on to the next question, not into its answer', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/faq');
    const question = page.locator('#faq-polarsteps-question');
    await expect(question).toHaveAttribute('aria-expanded', 'false');
    await question.focus();
    await page.keyboard.press('Tab');
    await expect(page.locator('#faq-couples-and-families-question')).toBeFocused();

    // Open, its link comes next
    await question.click();
    await expect(question).toHaveAttribute('aria-expanded', 'true');
    await question.focus();
    await page.keyboard.press('Tab');
    await expect(page.locator('#faq-polarsteps').getByRole('link', { name: 'Import from Polarsteps' })).toBeFocused();
  });

  // 26 Dec 2026, the user's wish: /travel shows the continents, each opening a page of its own
  // guides, so a visit draws seven shapes and loads no poster (it loaded all 220 as you scrolled)
  test('the travel page shows the continents, each opening its own guides, each linking to its guide', async ({ page }) => {
    await page.goto('/travel');
    await expect(page.getByRole('heading', { level: 1, name: 'Travel' })).toBeVisible();
    const continents = page.locator('[data-travel-continents]');
    await expect(continents.locator('[data-continent-card]')).toHaveCount(7);
    await expect(continents.locator('[data-continent-card="europe"] [data-continent-shape]')).toBeVisible();
    await expect(page.locator('[data-country-guide]')).toHaveCount(0);
    await expect(page.locator('[data-guide-poster]')).toHaveCount(0);

    // Signed in, the foot of the page goes back to the map
    const start = page.getByRole('region', { name: 'Back to your map' });
    await expect(start.getByRole('link', { name: 'Open your map' })).toHaveAttribute('href', '/map');

    await continents.getByRole('link', { name: 'Europe', exact: true }).click();
    await expect(page).toHaveURL(/\/travel\/europe$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Europe', exact: true })).toBeVisible();
    await expect(page.getByRole('navigation', { name: 'Breadcrumb' }).getByRole('link')).toHaveText(['Travel']);
    const europe = page.getByRole('region', { name: 'Countries in Europe', exact: true });
    const france = europe.getByRole('link', { name: 'France', exact: true });
    await expect(france).toHaveAttribute('href', '/travel/europe/france');
    // The guides are drafts on the dev server, but no card says so (the user's wish)
    await expect(europe.getByText('Draft', { exact: true })).toHaveCount(0);
    // Europe's guides only
    await expect(page.locator('[data-country-guide="japan"]')).toHaveCount(0);

    await france.click();
    await expect(page).toHaveURL(/\/travel\/europe\/france$/);
    // France is France in French too: its title says it once
    await expect(page.getByRole('heading', { level: 1, name: 'France', exact: true })).toBeVisible();
    // Its trail back: Travel › Europe › France
    await expect(page.getByRole('navigation', { name: 'Breadcrumb' }).getByRole('link')).toHaveText(['Travel', 'Europe']);
  });

  // 26 Dec 2026: the guides moved from /countries/<country> to /travel/<continent>/<country>
  test('the old countries addresses take you to their travel pages', async ({ page }) => {
    await page.goto('/countries');
    await expect(page).toHaveURL(/\/travel$/);
    await page.goto('/countries/japan');
    await expect(page).toHaveURL(/\/travel\/asia\/japan$/);
    await expect(page.getByRole('heading', { level: 1 })).toContainText('Japan');
  });

  test('Antarctica’s guide is its continent’s page, its trail straight back to /travel', async ({ page }) => {
    await page.goto('/travel');
    await page.locator('[data-continent-card="antarctica"] a').click();
    await expect(page).toHaveURL(/\/travel\/antarctica$/);
    await expect(page.getByRole('heading', { level: 1 })).toContainText('Antarctica');
    await expect(page.getByRole('navigation', { name: 'Breadcrumb' }).getByRole('link')).toHaveText(['Travel']);
  });

  test('a continent’s page: its shape drawn large, its own guides, a search among them, no sideways scroll', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/travel/south-america');
    await expect(page.getByRole('heading', { level: 1, name: 'South America' })).toBeVisible();
    await expect(page.locator('[data-continent-hero-shape]')).toBeVisible();
    const guides = page.locator('[data-country-guide]');
    await expect(page.locator('[data-country-guide="peru"]')).toBeVisible();
    const all = await guides.count();
    const finder = page.getByRole('search', { name: 'Find a country guide' });
    const count = finder.locator('[data-country-finder-count]');
    await expect(count).toHaveText(`Showing all ${all} countries`);
    await finder.getByLabel('Search by name').fill('peru');
    await expect(guides).toHaveCount(1);
    await expect(count).toHaveText(`Showing 1 of ${all} countries`);
    // Another continent's guide isn't found here
    await finder.getByLabel('Search by name').fill('france');
    await expect(guides).toHaveCount(0);
    await expect(page.locator('[data-country-finder-empty]')).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  });

  // 19 Dec 2026, the user's wish: "match the cool new style and probably needs some more text
  // info to help with seo"
  test('the travel page: About’s top, what a guide tells you, the continents, the questions; a continent’s months’ key and cards with posters; no sideways scroll', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/travel');
    await expect(page.getByRole('heading', { level: 1, name: 'Travel' })).toBeVisible();
    const hero = page.locator('[data-countries-hero]');
    await expect(hero.locator('[data-countries-print] img')).toHaveCount(3);
    await expect(hero.locator('[data-countries-postmark]')).toHaveCount(3);
    // Egypt's and Japan's country stamps, for Giza and Tokyo (22 Dec 2026, the user's wish)
    // and Bangladesh's Dhaka for Paharpur since 23 Dec 2026
    for (const code of ['EG', 'BD', 'JP']) await expect(hero.locator(`[data-countries-stamp="${code}"]`)).toBeVisible();
    // "All aboard" only where the prints are in a row (20 Dec 2026, the user's wish)
    const train = hero.locator('[data-countries-postmark="train"]');
    if (page.viewportSize().width < 640) await expect(train).toBeHidden();
    else await expect(train).toBeVisible();
    for (const img of await hero.locator('[data-countries-print] img').all()) {
      await expect.poll(() => img.evaluate((photo) => photo.complete && photo.naturalWidth > 0)).toBe(true);
    }
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);

    // What a guide tells you: six tickets, each with its stub
    const contents = page.getByRole('region', { name: 'What a guide tells you' });
    await expect(contents.locator('[data-countries-content-item]')).toHaveCount(6);
    const stub = contents.locator('[data-countries-content-item="when"] [data-tear-off]');
    await expect(stub).toContainText('No. 01');
    await expect(stub).toHaveCSS(page.viewportSize().width < 640 ? 'border-bottom-style' : 'border-right-style', 'dashed');

    // The continents' cards, no guide's (26 Dec 2026, the user's wish)
    const continents = page.locator('[data-travel-continents]');
    await continents.scrollIntoViewIfNeeded();
    await expect(continents.locator('[data-continent-card] [data-continent-shape]')).toHaveCount(7);
    await expect(page.locator('[data-countries-month-key]')).toHaveCount(0);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);

    // The questions, every answer in the page while closed
    const questions = page.getByRole('region', { name: 'Questions about the guides' });
    await questions.scrollIntoViewIfNeeded();
    await expect(questions.locator('[data-countries-question]').first()).toBeVisible();
    await expect(questions).toContainText(/\d+ are published so far/);
    await questions.getByRole('button', { name: 'Where do the practical facts come from?' }).click();
    await expect(questions.getByText(/^From Wikidata/)).toBeVisible();

    // The closing banner's photo of a map, then a press on France's summary opens its guide
    const closing = page.locator('[data-call-to-action-photo="world-map"] img');
    await closing.scrollIntoViewIfNeeded();
    await expect.poll(() => closing.evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);

    // A continent's page: the months' key, once, before its guides
    await page.goto('/travel/europe');
    const key = page.locator('[data-countries-month-key]');
    await expect(key.locator('[data-month-rating]')).toHaveText(['Best', 'Good', 'Avoid']);
    // Each guide a card with its poster, loaded as it nears the screen; a press on its words opens it
    const france = page.locator('[data-country-guide="france"]');
    await france.scrollIntoViewIfNeeded();
    await expect.poll(() => france.locator('[data-guide-poster] img').evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
    const summary = france.locator('p.text-sm').first();
    await summary.scrollIntoViewIfNeeded();
    const spot = await summary.boundingBox();
    await page.mouse.click(spot.x + spot.width / 2, spot.y + spot.height / 2);
    await expect(page).toHaveURL(/\/travel\/europe\/france$/);
  });

  // 19 Dec 2026, the user's wish: "these pages need a full on glow up and restyling. too much text
  // is in blue boxes. we need a cross between the about page and bucket list page"
  test('a country guide: the bucket list’s top, its words on the page, the months, food and facts on cards, no sideways scroll', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/travel/asia/cambodia');
    const hero = page.locator('header[data-guide-hero]');
    await expect(hero.getByRole('heading', { level: 1 })).toHaveText('Cambodia – កម្ពុជា');
    await expect(hero.locator('[data-guide-glance] dd').first()).toHaveText('Nov–Feb');
    // Who writes and checks the guides (19 Dec 2026, the user's wish), at the end of the practical
    // facts since 21 Dec 2026 (the user's wish: it was under the title), and the same in its
    // structured data
    await expect(hero.locator('[data-guide-byline]')).toHaveCount(0);
    await expect(page.locator('[data-guide-facts] [data-guide-byline]')).toHaveText('Written and checked by Tom Harrison.');
    const schema = await page.locator('script[type="application/ld+json"]').allTextContents();
    // With the About page's words on them as their address (the SEO review of 26 Dec 2026, 2.4)
    const writer = 'https://myplanetview.me/about#guide-writer';
    const nodes = schema.map((text) => JSON.parse(text)).flatMap((data) => data['@graph'] ?? [data]);
    expect(nodes.find((data) => data['@type'] === 'WebPage').author).toEqual({ '@type': 'Person', '@id': writer, name: 'Tom Harrison', url: writer });
    // The practical facts link the UK's and Canada's official travel advice (20 Dec 2026, the SEO review)
    await expect(page.locator('[data-guide-facts] [data-guide-advice] a').first()).toHaveAttribute('href', 'https://www.gov.uk/foreign-travel-advice/cambodia');
    await expect(page.locator('[data-guide-advice] a').nth(1)).toHaveAttribute('href', 'https://travel.gc.ca/destinations/cambodia');
    // The best months on the burgundy of the site's main buttons (the user's report: the red-brown
    // wasn't one of its colours)
    const ribbon = hero.locator('[data-guide-glance] dd').first();
    expect(await ribbon.evaluate((el) => getComputedStyle(el).backgroundImage)).toContain('linear-gradient');
    expect(await ribbon.evaluate((el) => getComputedStyle(el).backgroundColor)).toBe(await page.evaluate(() => {
      const probe = document.createElement('span');
      probe.style.color = 'var(--atlas-red)';
      document.body.append(probe);
      const colour = getComputedStyle(probe).color;
      probe.remove();
      return colour;
    }));
    // The poster and Angkor Wat as prints, both drawn; no entry stamp or credit there (the user's
    // wish: the entry stamp is under the Overview heading, the photo credited on the credits page)
    for (const print of ['poster', 'landmark']) {
      const img = hero.locator(`[data-guide-print="${print}"] img`);
      await expect.poll(() => img.evaluate((el) => el.complete && el.naturalWidth > 0)).toBe(true);
    }
    await expect(hero.locator('figcaption')).toHaveCount(0);
    await expect(hero.locator('[data-guide-stamp]')).toHaveCount(0);
    // A "Safe travels" postmark (21 Dec 2026, the user's wish: "a travel stamp here"), above the
    // landmark's photo and left of the poster, overlapping the photo's top
    const postmark = await hero.locator('[data-guide-postmark]').boundingBox();
    const photo = await hero.locator('[data-guide-print="landmark"]').boundingBox();
    const poster = await hero.locator('[data-guide-print="poster"]').boundingBox();
    expect(postmark.y).toBeLessThan(photo.y);
    expect(postmark.y + postmark.height).toBeGreaterThan(photo.y);
    expect(postmark.x + postmark.width).toBeLessThan(poster.x + poster.width / 2);
    // Two city stamps of Cambodia and the circle postmark (22 Dec 2026, the user's wish: "1 circle
    // one and 2 city stamps"): the map's Siem Reap stamp below the poster's middle, right of the
    // photo's middle; Phnom Penh on the photo's lower left corner; both inside the top
    await expect(hero.locator('[data-guide-hero-stamp]')).toHaveCount(2);
    await expect(hero.locator('[data-guide-postmark]')).toHaveCount(1);
    const stamp = await hero.locator('[data-guide-hero-stamp="SIEM REAP"]').boundingBox();
    const city = await hero.locator('[data-guide-hero-stamp="PHNOM PENH"]').boundingBox();
    const heroBox = await hero.boundingBox();
    expect(stamp.y + stamp.height / 2).toBeGreaterThan(poster.y + poster.height / 2);
    expect(stamp.x + stamp.width / 2).toBeGreaterThan(photo.x + photo.width / 2);
    expect(city.x + city.width / 2).toBeLessThan(photo.x + photo.width / 2);
    expect(city.y + city.height / 2).toBeGreaterThan(photo.y + photo.height / 2);
    for (const box of [stamp, city]) {
      expect(box.x).toBeGreaterThanOrEqual(heroBox.x - 1);
      expect(box.x + box.width).toBeLessThanOrEqual(heroBox.x + heroBox.width + 1);
    }
    await expect(page.locator('[data-guide-overview] [data-guide-stamp]')).toHaveText(/Chum reap suor/i);

    // The parts in order, the words straight on the page (mock mode signs the test user in, so
    // the closing banner adds the country to their map)
    const parts = page.locator('[data-guide-content] > section');
    await expect(parts.locator('h2')).toHaveText(['Overview', 'When to go', 'Culture and customs', 'Landmarks in Cambodia', 'Practical facts', 'Plan your trip', 'Add it to your map']);
    // Cards only for the months (a ticket, as the guides' index's key: 21 Dec 2026), what to eat
    // and the practical facts
    await expect(page.locator('[data-guide-content] .guide-card')).toHaveCount(2);
    await expect(page.locator('[data-guide-months].stub-ticket')).toHaveCount(1);
    await expect(page.locator('[data-guide-months] ol li')).toHaveCount(12);
    // A compass star between the parts, but none under the phrases' table (the user's wish), a
    // line above each subsection after the months' card
    await expect(page.locator('[data-guide-content] > [data-guide-divider]')).toHaveCount(3);
    await expect(page.locator('[data-guide-content] > [aria-labelledby="country-culture-heading"] + [data-guide-divider]')).toHaveCount(0);
    await expect(page.locator('[data-guide-content] .guide-subsection')).toHaveCount(5);
    // The months in the site's colours, never green: best the burgundy, avoid a dashed edge
    const best = page.locator('[data-guide-months] ol li[data-month="best"]').first();
    expect(await best.evaluate((el) => getComputedStyle(el).backgroundImage)).toContain('linear-gradient');
    // The trip planner a boarding pass, its stub with the country's code
    await expect(page.locator('[data-guide-plan-stub] [data-guide-plan-code]')).toHaveText('DestinationKH');
    await expect(page.locator('[data-guide-plan-field]')).toHaveCount(3);
    await expect(page.locator('[data-guide-menu] dt')).toHaveCount(6);
    await expect(page.locator('[data-guide-facts] [data-guide-fact]')).toHaveCount(7);
    // A festival's months on its ribbon, its day in words
    const equinox = page.locator('[data-guide-festival]').filter({ hasText: 'Equinox sunrise at Angkor Wat' });
    await expect(equinox.locator('.guide-ribbon')).toHaveText('Mar · Sep');
    await expect(equinox).toContainText('Around 20 March and 23 September · Angkor');

    // Nothing wider than the screen
    expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBeLessThanOrEqual(0);
  });

  // The SEO review of 26 Dec 2026: a published guide is shared as an article (2.3), and its byline
  // leads to the About page's words on who writes the guides (2.4), scrolled to
  test('a published guide is an article, and its byline leads to who writes the guides on About', async ({ page }) => {
    await page.goto('/travel/asia/japan');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article');
    await expect(page.locator('meta[property="article:published_time"]')).toHaveAttribute('content', /^\d{4}-\d{2}-\d{2}T/);
    await expect(page.locator('meta[property="og:image:alt"]')).toHaveAttribute('content', 'Travel poster of Japan');
    const schema = (await page.locator('script[type="application/ld+json"]').allTextContents()).map((text) => JSON.parse(text));
    const article = schema.flatMap((data) => data['@graph'] ?? [data]).find((data) => data['@type'] === 'Article');
    expect(article.headline).toBe((await page.getByRole('heading', { level: 1 }).textContent()).replace(/\s+/g, ' ').trim());
    // The poster, the largest thing drawn, isn't blurred while it loads
    await expect(page.locator('[data-guide-hero] img[fetchpriority="high"]').first()).not.toHaveClass(/blur-sm/);

    await page.locator('[data-guide-byline] a').click();
    await expect(page).toHaveURL(/\/about#guide-writer$/);
    const words = page.locator('#guide-writer');
    await expect(words).toContainText('Tom Harrison writes and checks the country guides');
    await expect(words).toBeInViewport();
    await words.getByRole('link', { name: 'country guides' }).click();
    await expect(page).toHaveURL(/\/travel$/);
  });

  // 13 Dec 2026, the user's wishes: a guide's title gives the country's own name after the
  // English, on a row of its own
  // 20 Dec 2026, the user's wish: these parts "need a bit better style and layout" on a phone
  test('a country guide’s months, menu and facts on a phone: four months a row, each rating and fact in a box, a dashed line between dishes', { tag: '@phone' }, async ({ page }) => {
    await page.setViewportSize({ width: 412, height: 915 });
    await page.goto('/travel/asia/turkey');
    await page.evaluate(() => document.fonts.ready);
    // The months four to a row, each name inside its tile, a best month with its star
    const months = page.locator('[data-guide-months] [data-month-strip] > li');
    await expect(months).toHaveCount(12);
    const tops = await months.evaluateAll((tiles) => tiles.map((tile) => Math.round(tile.getBoundingClientRect().top)));
    expect(new Set(tops).size).toBe(3);
    for (const tile of await months.all()) {
      expect(await tile.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(true);
    }
    await expect(page.locator('[data-guide-months] [data-month="best"] [data-best-star]').first()).toBeVisible();
    // The card a ticket as the guides' index's key (21 Dec 2026, the user's report: the ring and the
    // title didn't line up): the calendar stamp and the title on one centre line, the ratings behind
    // its perforation
    await expect(page.locator('[data-guide-months]')).toHaveClass(/stub-ticket/);
    await expect(page.locator('[data-guide-months] [data-month-key-rating]')).toHaveCount(3);
    const head = page.locator('[data-guide-months-head]');
    const [stamp, title] = await Promise.all([head.locator('[data-heading-stamp]').boundingBox(), head.locator('h3').boundingBox()]);
    expect(Math.abs(stamp.y + stamp.height / 2 - (title.y + title.height / 2))).toBeLessThanOrEqual(1);
    // Each fact in a box, the fact starting where its icon does (never indented); the voltage whole
    const facts = page.locator('[data-guide-facts] [data-guide-fact]');
    await expect(facts).toHaveCount(7);
    for (const fact of await facts.all()) {
      const [icon, value] = await Promise.all([fact.locator('.guide-ring').boundingBox(), fact.locator('dd').boundingBox()]);
      expect(Math.abs(value.x - icon.x)).toBeLessThanOrEqual(1);
    }
    const plugs = page.locator('[data-guide-fact="plugs"] dd');
    expect(await plugs.textContent()).toMatch(/230\u00a0V/);
    // The menu: each dish's name, a dotted leader and a star; a dashed line between dishes
    const dishes = page.locator('[data-guide-menu] [data-guide-dish]');
    await expect(dishes).toHaveCount(6);
    await expect(dishes.first()).toHaveCSS('border-top-width', '0px');
    await expect(dishes.nth(1)).toHaveCSS('border-top-style', 'dashed');
    const leader = await dishes.first().locator('[data-dish-leader]').boundingBox();
    expect(leader.width).toBeGreaterThan(20);
  });

  // Audit 2 (22 Dec 2026), D1: WCAG 2.2's 24 px target size, on a phone too
  test('the footer’s links and a guide’s trail are 24 px tall at least', { tag: '@phone' }, async ({ page }) => {
    const height = async (locator) => (await locator.boundingBox()).height;
    await page.goto('/travel/europe/germany');
    // Germany's top takes another arrangement of its stamps than Cambodia's (23 Dec 2026, the user's
    // wish: no pattern from guide to guide): the brown postmark on the photo's lower left corner
    await expect(page.locator('[data-guide-postmark]')).toHaveClass(/postmark-brown/);
    await expect(page.locator('[data-guide-postmark]')).toBeVisible();
    const footer = page.getByRole('contentinfo');
    expect(await height(footer.getByRole('button', { name: 'Cookie settings' }))).toBeGreaterThanOrEqual(24);
    expect(await height(footer.getByRole('link', { name: /^Email / }))).toBeGreaterThanOrEqual(24);
    expect(await height(footer.getByRole('navigation').getByRole('link').first())).toBeGreaterThanOrEqual(24);
    expect(await height(page.getByRole('navigation', { name: 'Breadcrumb' }).getByRole('link').first())).toBeGreaterThanOrEqual(24);
  });

  test('a country guide’s title gives the English name, then the country’s own on a second row, in its language', async ({ page }) => {
    await page.goto('/travel/europe/germany');
    const title = page.getByRole('heading', { level: 1, name: 'Germany – Deutschland', exact: true });
    await expect(title).toBeVisible();
    await expect(title.locator('bdi')).toHaveAttribute('lang', 'de');
    // Two rows, though one would hold both on this wide screen
    const rows = await title.evaluate((h1) => [...h1.children].map((row) => Math.round(row.getBoundingClientRect().top)));
    expect(rows).toHaveLength(2);
    expect(rows[1]).toBeGreaterThan(rows[0]);
    // The trail keeps the English
    await expect(page.getByRole('navigation', { name: 'Breadcrumb' }).locator('[aria-current="page"]')).toHaveText('Germany');

    await page.goto('/travel/asia/japan');
    const japan = page.getByRole('heading', { level: 1, name: 'Japan – 日本', exact: true });
    await expect(japan).toBeVisible();
    await expect(japan.locator('bdi')).toHaveAttribute('lang', 'ja');

    // 19 Dec 2026, the user's wish: where the main own name is spelt as in English (French
    // "Djibouti"), the next language's that isn't
    await page.goto('/travel/africa/djibouti');
    const djibouti = page.getByRole('heading', { level: 1, name: 'Djibouti – جيبوتي', exact: true });
    await expect(djibouti).toBeVisible();
    await expect(djibouti.locator('bdi')).toHaveAttribute('lang', 'ar');
  });

  // 26 Dec 2026, the user: "yes we need one for antartica": a guide for a place that isn't a
  // country, with no towns, no language of its own and no Wikidata for most of its facts
  test('Antarctica has a guide: its facts, the visitors’ rules and the words heard on board', async ({ page }) => {
    await page.goto('/travel/antarctica');
    await expect(page.getByRole('heading', { level: 1 })).toContainText('Antarctica', { timeout: 30_000 });
    await expect(page.locator('[data-guide-fact="currency"]')).toContainText('None of its own');
    await expect(page.locator('[data-guide-fact="callingCode"]')).toContainText('+672');
    await expect(page.getByText('Keep at least 5 m from penguins', { exact: false })).toBeVisible();
    await expect(page.getByText('A few words of expedition talk')).toBeVisible();
    await expect(page.getByText('Drake Shake', { exact: true })).toBeVisible();
  });

  // 26 Dec 2026, the user: "check the facts on the flagged 20 items. find multiple reputatable
  // sources for each fact": two of the corrections, as a visitor reads them; and the same day,
  // "say South Africa on the stamp, not Mzansi"
  test('the fact-checked guides say what the sources say: a Czech word, a Cypriot carnival and South Africa’s stamp', async ({ page }) => {
    await page.goto('/travel/europe/czechia');
    await expect(page.getByRole('heading', { level: 1 })).toContainText('Czechia', { timeout: 30_000 });
    await expect(page.getByText('PROH-mihny-teh', { exact: true })).toBeVisible();
    await page.goto('/travel/europe/cyprus');
    await expect(page.getByRole('heading', { level: 1 })).toContainText('Cyprus', { timeout: 30_000 });
    await expect(page.getByText('The ten days or so before Orthodox Lent, in February or March')).toBeVisible();
    await page.goto('/travel/africa/south-africa');
    await expect(page.getByRole('heading', { level: 1 })).toContainText('South Africa', { timeout: 30_000 });
    const stamp = page.locator('[data-guide-overview] [data-guide-stamp]');
    await expect(stamp.locator('[data-stamp-foot]')).toHaveText('SAWUBONA');
    await expect(stamp).not.toContainText(/mzansi/i);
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
  test('the country guides are found by name, first letter and when they’re good to visit', { tag: '@phone' }, async ({ page }) => {
    await page.clock.setFixedTime(new Date(2027, 0, 15, 12));
    await page.goto('/travel');
    const finder = page.getByRole('search', { name: 'Find a country guide' });
    const count = finder.locator('[data-country-finder-count]');
    // None listed until a filter finds some (26 Dec 2026: the continents' cards instead)
    await expect(count).toHaveText(/^\d+ countries to find$/);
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
    // A letter takes the page down to the guides it leaves, the focus on their first heading
    // (21 Dec 2026, the user's wish: on a phone the list was far below the letters)
    const results = page.locator('[data-country-results]');
    await expect(results.locator('h2').first()).toBeFocused();
    await expect.poll(() => results.evaluate((el) => Math.round(el.getBoundingClientRect().top))).toBeLessThanOrEqual(40);
    expect(await results.evaluate((el) => el.getBoundingClientRect().top)).toBeGreaterThanOrEqual(0);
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
    await expect(count).toHaveText(/^\d+ countries to find$/);
    await expect(page.locator('[data-country-guide]')).toHaveCount(0);
    await expect(page.locator('[data-continent-card]')).toHaveCount(7);
    await expect(finder.getByLabel('Any month')).toBeChecked();
  });

  // 26 Nov 2026, the user's wish: the published guides' festivals with no photo were found one
  // by hand on Commons (images/src/tools/festival-photos.mjs OVERRIDES)
  test('a guide’s festivals show their photos, credited', async ({ page }) => {
    await page.goto('/travel/north-america/mexico');
    const festivals = page.locator('section[aria-labelledby="country-festivals-heading"]');
    const carnaval = festivals.locator('li').filter({ hasText: 'Carnaval' }).first();
    await carnaval.scrollIntoViewIfNeeded();
    const photo = carnaval.locator('img');
    await expect(photo).toHaveAttribute('src', /mx-carnaval-\d+\.webp/);
    await expect.poll(() => photo.evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
    await expect(carnaval.locator('figcaption')).toContainText('Photo: ANGELOUX');

    await page.goto('/travel/europe/portugal');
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
    // Run by a sole trader under the site's own name (26 Dec 2026); the developer's studio isn't named
    await expect(terms).toContainText('My Planet View is the trading name of Tom Brockington, a sole trader in the United Kingdom.');
    await expect(terms).toContainText('Tom Brockington, trading as My Planet View, 70 Monksmead');
    await expect(privacy).toContainText('The data controller is Tom Brockington, trading as My Planet View.');
    // What Google Analytics counts names the page-speed reports too (audit 4, L1, 26 Dec 2026)
    await expect(privacy).toContainText('and how quickly each page loads and responds. Never your name');
    await expect(page.locator('main')).not.toContainText('Byte Toast');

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

  // 19 Dec 2026, the user's wishes: "The white border on the hero images on phones needs to be
  // thinner. On all pages", then "Need to make sure the photos overlap slightly" (Vs mode's sat
  // apart, and the lower print on the challenges and the guides' index hung clear of the others)
  test('a hero’s prints have a thinner white edge on a phone, and overlap there', { tag: '@phone' }, async ({ page }) => {
    const phone = page.viewportSize().width < 768 || page.viewportSize().height < 500;
    const pages = ['/faq', '/about', '/pricing', '/travel', '/travel/asia/cambodia', '/bucket-list', '/challenges', '/travel-showdown', '/passport'];
    for (const address of pages) {
      await page.goto(address);
      const prints = page.locator('.deckle-print-hero');
      await expect(prints.first()).toBeAttached({ timeout: 30_000 });
      const edges = await prints.evaluateAll((all) => all.map((print) => getComputedStyle(print).paddingTop));
      expect(edges.length, address).toBeGreaterThan(1);
      // The FAQ's from lg up: 10px, so its pictures are a little bigger (25 Dec 2026, the user's wish)
      const faqWide = address === '/faq' && page.viewportSize().width >= 1024 && page.viewportSize().height >= 500;
      for (const edge of edges) expect(edge, address).toBe(phone ? '7px' : faqWide ? '10px' : '14px');
      if (page.viewportSize().width >= 640) continue;
      // On a phone each print overlaps another of its group, all joined: the overlap of two prints as the tilted
      // rectangles they are (the smallest along any edge's normal), past the scallops' 3px
      const apart = await prints.evaluateAll((all) => {
        const corners = (el) => {
          const r = el.getBoundingClientRect();
          const [cx, cy] = [r.left + r.width / 2, r.top + r.height / 2];
          const rotate = getComputedStyle(el).rotate;
          const a = ((rotate && rotate !== 'none' ? parseFloat(rotate) : 0) * Math.PI) / 180;
          const [hw, hh] = [el.offsetWidth / 2, el.offsetHeight / 2];
          return [[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]].map(([x, y]) => [cx + x * Math.cos(a) - y * Math.sin(a), cy + x * Math.sin(a) + y * Math.cos(a)]);
        };
        const overlap = (p, q) => {
          let least = Infinity;
          for (const poly of [p, q]) {
            poly.forEach(([x1, y1], i) => {
              const [x2, y2] = poly[(i + 1) % 4];
              const length = Math.hypot(x2 - x1, y2 - y1);
              const [nx, ny] = [-(y2 - y1) / length, (x2 - x1) / length];
              const along = (points) => points.map(([x, y]) => x * nx + y * ny);
              const [a, b] = [along(p), along(q)];
              least = Math.min(least, Math.min(Math.max(...a), Math.max(...b)) - Math.max(Math.min(...a), Math.min(...b)));
            });
          }
          return least;
        };
        // Each group of prints (a hero's, the Pricing page's band) overlaps within itself: the box
        // marked data-<name>-prints round it
        const groupOf = (el) => {
          for (let up = el.parentElement; up; up = up.parentElement) {
            if ([...up.attributes].some(({ name }) => /^data-.+-prints$/.test(name))) return up;
          }
          return null;
        };
        const groups = new Map();
        for (const print of all) {
          const group = groupOf(print);
          groups.set(group, [...(groups.get(group) || []), corners(print.parentElement)]);
        }
        let apartCount = 0;
        for (const shapes of groups.values()) {
          const joined = new Set([0]);
          for (let grown = true; grown; ) {
            grown = false;
            shapes.forEach((shape, i) => {
              if (!joined.has(i) && [...joined].some((j) => overlap(shape, shapes[j]) >= 8)) {
                joined.add(i);
                grown = true;
              }
            });
          }
          apartCount += shapes.length - joined.size;
        }
        return apartCount;
      });
      expect(apart, `${address}: prints not overlapping the others`).toBe(0);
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

  // 20 Dec 2026: on a tall screen it sat at the top with the room below it
  test('the 404’s card is in the middle of the room between the bar and the footer, on a tall screen too', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 1500 });
    await page.goto('/no-such-page-here');
    const card = page.locator('[data-not-found]');
    await expect(card).toBeVisible();
    const room = await card.evaluate((element) => {
      const box = element.getBoundingClientRect();
      const main = element.closest('main').getBoundingClientRect();
      return { above: box.top - main.top, below: main.bottom - box.bottom };
    });
    expect(room.above).toBeGreaterThan(60);
    expect(Math.abs(room.above - room.below)).toBeLessThanOrEqual(2);
  });

  test('the 404’s card is navy in light mode and cream in dark, its gate sign navy in both', async ({ page }) => {
    // A fill as red, green and blue, painted on a canvas: a colour mix comes back as color(srgb …)
    // (the site bar's colour is on its ::before since 22 Dec 2026, so `pseudo` reads that)
    const fill = (locator, pseudo = null) =>
      locator.evaluate((element, pseudoElement) => {
        const context = document.createElement('canvas').getContext('2d');
        context.fillStyle = getComputedStyle(element, pseudoElement).backgroundColor;
        context.fillRect(0, 0, 1, 1);
        return [...context.getImageData(0, 0, 1, 1).data.slice(0, 3)];
      }, pseudo);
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
// 25 Dec 2026, the user: "on lg to xl screen sizes we need the home page content to take up all
// the space available", "add just a little more x padding", then "all the other pages need to match
// these width changes to the main content on the home page"
test.describe('The main content’s width', () => {
  for (const [path, content] of [
    ['/', '[data-home-width]'],
    ['/about', '[data-about-content]'],
  ]) {
    test(`${path}: all the page but 2rem a side from lg to xl, three quarters from xl`, async ({ page }) => {
      await page.setViewportSize({ width: 1100, height: 900 });
      await page.goto(path);
      const box = page.locator(content).first();
      await box.scrollIntoViewIfNeeded();
      const measure = () =>
        box.evaluate((el) => {
          const room = el.parentElement;
          const style = getComputedStyle(room);
          const inner = room.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
          return { width: el.getBoundingClientRect().width, inner };
        });
      const lg = await measure();
      expect(Math.abs(lg.width - (lg.inner - 64))).toBeLessThanOrEqual(1);
      await page.setViewportSize({ width: 1440, height: 900 });
      await expect.poll(async () => { const xl = await measure(); return Math.abs(xl.width - xl.inner * 0.75); }).toBeLessThanOrEqual(1);
    });
  }
});

// 25 Dec 2026, the user: "on lg to xl screen on all pages excluding the map page. i need a tiny bit
// less padding on the white border around images, so the image is a fraction bigger"
test('a photo’s white edge is a little thinner from lg to xl only', async ({ page }) => {
  await page.setViewportSize({ width: 1100, height: 900 });
  await page.goto('/about');
  const print = page.locator('.deckle-print:not(.deckle-print-aged)').first();
  await expect(print).toBeVisible();
  const edge = () => print.evaluate((el) => getComputedStyle(el).paddingLeft);
  await expect.poll(edge).toBe('11px');
  await page.setViewportSize({ width: 1440, height: 900 });
  await expect.poll(edge).toBe('14px');
  await page.setViewportSize({ width: 900, height: 900 });
  await expect.poll(edge).toBe('14px');
});

test.describe('The atlas look', () => {
  const PAGES = ['/about', '/faq', '/pricing', '/contact', '/user-agreements', '/travel', '/travel/europe/france', '/where-to-go/january', '/no-such-page-here'];
  const NAVY_PANEL = 'rgb(5, 35, 63)'; // --atlas-panel
  const RAISED = 'rgb(10, 44, 80)'; // --atlas-raised, the poster look's parchment there

  test('every public page is an atlas page: the bar, one main, the footer band and the serif', { tag: '@phone' }, async ({ page }) => {
    // Nine page loads, each its own code: past 60 s on a busy machine (19 Dec 2026)
    test.slow();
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
    // A guide's cards since its redesign (19 Dec 2026): the practical facts
    await page.goto('/travel/europe/france');
    const facts = page.locator('[data-guide-facts]');
    await expect(facts).toHaveCSS('background-color', NAVY_PANEL);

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
  const OTHERS = ['/account', '/challenges', '/travel-showdown', '/gifts', '/compare', '/import', '/trips/trip-usa', '/guess/GWHR-2WAS-7MAP', '/postcard/PST2-CRD8-FRNC', '/maps/map-home/passport'];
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
    // Watched from the start: the book's titles may fetch it as the page draws
    const travelFont = page.waitForResponse((res) => /SFComicScript-Bold\.woff2(\?|$)/.test(res.url()));
    await page.goto('/maps/map-home/passport');
    // A poster-look island, its titles in its own type, while the page around it is the atlas's;
    // its text in the site's Gelasio, as the map's (4 Dec 2026, the user's wish: it was Poppins)
    const book = page.getByRole('region', { name: 'Passport book' }).locator('.poster-look');
    await expect(book).toHaveCount(1, { timeout: 30_000 });
    expect(await book.evaluate((el) => getComputedStyle(el).fontFamily)).toMatch(/^"?Gelasio"?, Georgia/);
    expect(await book.evaluate((el) => getComputedStyle(el).getPropertyValue('--font-travel').trim())).toMatch(/^'?"?TravelFont/);
    // Its titles' face loads, from its woff2 (28 Dec 2026: the TTF it was is only the source now)
    const loaded = await page.evaluate(async () => (await document.fonts.load('20px TravelFont')).length);
    expect(loaded).toBe(1);
    expect((await travelFont).ok()).toBe(true);
    const bar = page.getByRole('navigation', { name: 'Passport pages' });
    expect(await bar.evaluate((el) => el.closest('.poster-look'))).toBeNull();
  });

  // 17 Dec 2026, the user's wish: the bucket list page is how every page but the map looks in
  // light mode (the cream paper, navy cards), its navy copy how they look in dark mode (the
  // navy, 3 Dec 2026, and cream cards), by the device's setting; the bar and footer navy in
  // both, and what's drawn outside the page (the cookie pop-up, a dialog) follows the cards
  // 19 Dec 2026, the user's design and wishes: About's top with two framed prints, the plans as
  // boarding passes side by side (none recommended), the plans compared, who each suits, the extra
  // maps and gifts as stamped banners, the questions in the FAQ page's rows, and the banner at the foot
  // 20 Dec 2026, the user's wish: "Center this button on phones"
  test('Pricing: the gift button is in the middle of its card on a phone, at its words’ left wider', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/pricing');
    const card = page.locator('[data-pricing-gifts]');
    const button = card.locator('[data-pricing-gifts-link]');
    await button.scrollIntoViewIfNeeded();
    await expect(button).toBeVisible();
    const words = await card.locator('p.max-w-prose').boundingBox();
    const box = await button.boundingBox();
    if (page.viewportSize().width < 640) {
      const cardBox = await card.boundingBox();
      expect(Math.abs(box.x + box.width / 2 - (cardBox.x + cardBox.width / 2))).toBeLessThanOrEqual(2);
    } else {
      expect(Math.abs(box.x - words.x)).toBeLessThanOrEqual(2);
    }
  });

  test('Pricing: on a phone its top’s postmarks are moved in diagonally, close to the prints', { tag: '@phone' }, async ({ page }) => {
    // 20 Dec 2026, the user's wish, as About's: the brown one in from the left edge and just under
    // the left print's foot, the red one in from the right edge and over the right print's top
    await page.setViewportSize({ width: 412, height: 915 });
    await page.goto('/pricing');
    const area = page.locator('[data-pricing-prints]');
    await expect(area.locator('[data-pricing-print] img')).toHaveCount(2);
    const box = (selector) => page.locator(selector).boundingBox();
    const [prints, pass, plans, left, right] = await Promise.all([
      area.boundingBox(),
      box('[data-pricing-postmark="pass"]'),
      box('[data-pricing-postmark="plans"]'),
      box('[data-pricing-print="fanjingshan"]'),
      box('[data-pricing-print="trunk-bay"]'),
    ]);
    expect(pass.x - prints.x).toBeGreaterThan(prints.width * 0.1);
    expect(pass.y - (left.y + left.height)).toBeLessThan(prints.width * 0.03);
    expect(prints.x + prints.width - (plans.x + plans.width)).toBeGreaterThan(prints.width * 0.04);
    expect(plans.y + plans.height).toBeGreaterThan(right.y);
    // Both still inside the prints' box
    for (const mark of [pass, plans]) {
      expect(mark.x).toBeGreaterThanOrEqual(prints.x - 1);
      expect(mark.y).toBeGreaterThanOrEqual(prints.y - 1);
      expect(mark.x + mark.width).toBeLessThanOrEqual(prints.x + prints.width + 1);
      expect(mark.y + mark.height).toBeLessThanOrEqual(prints.y + prints.height + 1);
    }
  });

  // 21 Dec 2026, the user's wish: "This button should just say start your free map" (it said
  // "Start your map, free"). Signed out: mock mode signs it back in on a page load, so move inside
  // the app
  test('the FAQ’s foot, signed out: “Start your free map” to sign up, each button on one line', { tag: '@phone' }, async ({ page }) => {
    await signOut(page);
    await goInApp(page, '/faq');
    const cta = page.getByRole('region', { name: 'Start your map' });
    await expect(cta.getByRole('link')).toHaveText(['Start your free map', 'Compare plans']);
    await expect(cta.getByRole('link', { name: 'Start your free map' })).toHaveAttribute('href', '/sign-up');
    for (const link of await cta.getByRole('link').all()) expect(await link.locator('span').first().evaluate((words) => words.getClientRects().length)).toBe(1);
  });

  // 25 Dec 2026, the user: "i need these buttons to fit on one line, start by moving the barcode
  // into the top part", then "the buttons might have to be in two rows": each button's words on
  // one line at every width, side by side where both fit, else stacked at one width
  test('a banner’s two buttons keep their words to one line, side by side or stacked, inside the banner', async ({ page }) => {
    await signOut(page);
    await goInApp(page, '/faq');
    const cta = page.getByRole('region', { name: 'Start your map' });
    await expect(cta.getByRole('link')).toHaveText(['Start your free map', 'Compare plans']);
    // The barcode in the top part, beside the title
    await expect(cta.locator('[data-barcode]')).toBeVisible();
    const [barcode, heading, text] = await Promise.all([cta.locator('[data-barcode]').boundingBox(), cta.locator('h2').boundingBox(), cta.locator('[data-cta-text]').boundingBox()]);
    expect(barcode.y + barcode.height).toBeLessThan(text.y);
    expect(barcode.x).toBeGreaterThan(heading.x);
    const seen = new Set();
    for (const width of [700, 1024, 1180, 1280, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      await expect.poll(() => cta.locator('[data-cta-buttons] a span').first().evaluate((words) => words.getClientRects().length)).toBe(1);
      const found = await cta.evaluate((section) => {
        const links = [...section.querySelectorAll('[data-cta-buttons] a')].map((a) => ({ box: a.getBoundingClientRect(), lines: a.querySelector('span').getClientRects().length, spill: a.scrollWidth > a.clientWidth + 1 }));
        return { links, right: section.querySelector('[data-cta-text]').parentElement.getBoundingClientRect().right };
      });
      const [first, second] = found.links;
      for (const link of found.links) {
        expect(link.lines, `${width}px`).toBe(1);
        expect(link.spill, `${width}px`).toBe(false);
        expect(link.box.right, `${width}px`).toBeLessThanOrEqual(found.right);
      }
      const row = Math.abs(first.box.top - second.box.top) <= 1;
      seen.add(row ? 'row' : 'stacked');
      // Side by side, or stacked at one width
      if (!row) {
        expect(Math.abs(first.box.left - second.box.left)).toBeLessThanOrEqual(1);
        expect(Math.abs(first.box.width - second.box.width)).toBeLessThanOrEqual(1);
      }
    }
    // Both, at these widths
    expect([...seen].sort()).toEqual(['row', 'stacked']);
  });

  // 23 Dec 2026, the user's report: stacked on a phone, the banner's two buttons' words started at
  // different points and their arrows sat in different places
  test('a banner’s two buttons on a phone: the words start at one point, the arrows line up', { tag: '@phone' }, async ({ page }) => {
    await page.setViewportSize({ width: 412, height: 915 });
    await signOut(page);
    await goInApp(page, '/faq');
    const cta = page.getByRole('region', { name: 'Start your map' });
    await expect(cta.getByRole('link')).toHaveText(['Start your free map', 'Compare plans']);
    const links = await cta.locator('[data-cta-buttons] a').all();
    const [first, second] = await Promise.all(
      links.map(async (link) => ({
        link: await link.boundingBox(),
        words: await link.locator('span').first().boundingBox(),
        arrow: await link.locator('svg').boundingBox(),
      })),
    );
    // Stacked at one width
    expect(Math.abs(first.link.x - second.link.x)).toBeLessThanOrEqual(1);
    expect(Math.abs(first.link.width - second.link.width)).toBeLessThanOrEqual(1);
    expect(Math.abs(first.words.x - second.words.x)).toBeLessThanOrEqual(1);
    expect(Math.abs(first.arrow.x - second.arrow.x)).toBeLessThanOrEqual(1);
  });

  test('Pricing: the currency dropdown shows each currency’s symbol alone', { tag: '@phone' }, async ({ page }) => {
    // 20 Dec 2026, the user's wish: "Make the drop down just show the price currency symbol".
    // Signed out: mock mode's test user pays in pounds, and an account billed in one has no
    // picker (mock mode signs it back in on a page load, so move inside the app)
    await signOut(page);
    await goInApp(page, '/pricing');
    const select = page.getByLabel('Prices in');
    await expect(select).toBeVisible();
    await expect(select.locator('option')).toHaveText(['£', '$', '€', 'C$', 'A$']);
    // A narrow box, its choice shown whole; choosing one prices the plans in it
    const box = await select.boundingBox();
    expect(box.width).toBeLessThanOrEqual(100);
    await select.selectOption('EUR');
    await expect(page.locator('[data-currency-picker]')).toHaveAttribute('data-currency-picker', 'EUR');
    await expect(page.locator('[data-plan-card]').nth(1)).toContainText('€');
  });

  test('Pricing: its top, the plans and their comparison, who each suits, the questions, on cream or navy', async ({ page }) => {
    const colourOf = (locator, property) =>
      locator.evaluate((element, name) => {
        const context = document.createElement('canvas').getContext('2d');
        context.fillStyle = getComputedStyle(element)[name];
        context.fillRect(0, 0, 1, 1);
        return [...context.getImageData(0, 0, 1, 1).data.slice(0, 3)];
      }, property);
    const isNavy = ([red, , blue]) => blue > red + 30 && red < 40;
    const isCream = ([red, green, blue]) => red > 200 && green > 180 && blue > 140;
    const loaded = (img) => img.evaluate((element) => element.complete && element.naturalWidth > 0);

    await page.emulateMedia({ colorScheme: 'light' });
    await page.goto('/pricing');
    await expect(page.getByRole('heading', { level: 1, name: 'Choose your travel plan' })).toBeVisible({ timeout: 30_000 });
    await expect(page.locator('[data-site-page]')).toHaveCSS('background-color', 'rgb(250, 245, 238)'); // --atlas-ground
    await expect(page.locator('main h1 ~ [data-gold-swash]')).toBeAttached();
    await expect(page.locator('[data-pricing-highlights] li')).toHaveCount(3);
    // Two framed prints, as About's, with their postmarks; never Cradle Mountain
    const prints = page.locator('[data-pricing-print]');
    await expect(prints).toHaveCount(2);
    for (const img of await prints.locator('img').all()) await expect.poll(() => loaded(img)).toBe(true);
    await expect(page.locator('[data-pricing-postmark]')).toHaveCount(2);
    // "Boarding pass" in blue, "Travel plans" in green (23 Dec 2026, the user's wish)
    const ink = (name) =>
      page.locator(`[data-pricing-postmark="${name}"]`).evaluate((mark) => {
        const parts = getComputedStyle(mark).color.match(/[\d.]+/g).map(Number);
        const [r, g, b] = getComputedStyle(mark).color.startsWith('color(') ? parts.map((part) => part * 255) : parts;
        return { r, g, b };
      });
    const [pass, plans] = await Promise.all([ink('pass'), ink('plans')]);
    expect(pass.b).toBeGreaterThan(Math.max(pass.r, pass.g));
    expect(plans.g).toBeGreaterThan(Math.max(plans.r, plans.b));
    await expect(page.locator('[data-pricing-hero-stamp]')).toHaveCount(2);
    // China's stamp, for Fanjingshan (22 Dec 2026, in "All aboard"'s place; 20 Dec 2026, the user's
    // wish: "center the one of the top left half way over the first image. center on the top of the
    // image"): its middle on the middle of the left print's top edge
    const [china, firstPrint] = await Promise.all([page.locator('[data-pricing-hero-stamp="CN"]').boundingBox(), prints.first().boundingBox()]);
    expect(Math.abs(china.x + china.width / 2 - (firstPrint.x + firstPrint.width / 2))).toBeLessThan(firstPrint.width * 0.08);
    expect(Math.abs(china.y + china.height / 2 - firstPrint.y)).toBeLessThan(firstPrint.height * 0.15);
    expect(await page.content()).not.toContain('tasmanian-wilderness');

    // The three plans as boarding passes, none marked over the others, side by side, their tear
    // lines level across the three and their stubs level at the foot
    const cards = page.locator('[data-plan-card]');
    await expect(cards).toHaveCount(3);
    await expect(page.locator('[data-recommended]')).toHaveCount(0);
    await expect(page.locator('[data-fare-class]')).toHaveText(['Fare class Y', 'Fare class J', 'Fare class F']);
    await expect(page.locator('[data-plan-card] [data-ticket-notch]')).toHaveCount(12);
    const boxes = await cards.evaluateAll((all) => all.map((card) => card.getBoundingClientRect().toJSON()));
    expect(boxes[1].x).toBeGreaterThan(boxes[0].x + boxes[0].width);
    expect(boxes[2].x).toBeGreaterThan(boxes[1].x + boxes[1].width);
    expect(new Set(boxes.map((box) => Math.round(box.height))).size).toBe(1);
    const stubTops = await page.locator('[data-ticket-stub]').evaluateAll((all) => all.map((stub) => Math.round(stub.getBoundingClientRect().top)));
    expect(new Set(stubTops).size).toBe(1);
    // Each ticket's fields on their own cream paper, level at their feet (the user's wishes)
    const fields = page.locator('[data-ticket-fields]');
    const fieldFeet = await fields.evaluateAll((all) => all.map((box) => Math.round(box.getBoundingClientRect().bottom)));
    expect(new Set(fieldFeet).size).toBe(1);
    expect(isCream(await colourOf(fields.first(), 'backgroundColor'))).toBe(true);
    // No line saying which currency the account pays in (the test account pays for Business), and
    // the line about ads has its icon
    await expect(page.locator('main').getByText(/Your account pays in/)).toHaveCount(0);
    await expect(page.locator('[data-pricing-ads-icon] svg')).toBeVisible();
    // ...and a stamp for each class with no ad cards, whole inside its ticket (20 Dec 2026, the user's wish)
    const adsCard = await page.locator('[data-pricing-ads]').boundingBox();
    const adStamps = page.locator('[data-pricing-ads-stamp]');
    await expect(adStamps).toHaveCount(2);
    for (const box of await adStamps.evaluateAll((all) => all.map((stamp) => stamp.getBoundingClientRect().toJSON()))) {
      expect(box.width).toBeGreaterThan(80);
      expect(box.x).toBeGreaterThanOrEqual(adsCard.x);
      expect(box.x + box.width).toBeLessThanOrEqual(adsCard.x + adsCard.width);
      expect(box.y).toBeGreaterThanOrEqual(adsCard.y);
      expect(box.y + box.height).toBeLessThanOrEqual(adsCard.y + adsCard.height);
    }

    // Every part, named by its heading, in the design's order
    const parts = [
      'Compare the plans at a glance',
      'Which plan is right for you?',
      'Create extra maps',
      'A year of travel',
      'What every plan includes',
      'Questions about the plans',
    ];
    for (const name of parts) await expect(page.getByRole('region', { name, exact: true })).toBeAttached();
    const order = await page
      .locator('main h2')
      .evaluateAll((all, names) => all.map((h) => h.textContent.trim()).filter((text) => names.includes(text)), parts);
    expect(order).toEqual(parts);
    // The comparison is a table: the plans across its head, a row per difference
    const table = page.getByRole('table', { name: 'What each plan gives, side by side' });
    await expect(table.locator('thead th[data-compare-plan]')).toHaveCount(3);
    await expect(table.locator('tbody tr[data-compare-row]')).toHaveCount(11);
    // The photo band's Germany a double rectangle and Spain a hexagon, so the two differ (23 Dec
    // 2026, the user's wish)
    await expect(page.locator('[data-pricing-band-stamp="DE"] rect')).toHaveCount(2);
    await expect(page.locator('[data-pricing-band-stamp="ES"] polygon')).toHaveCount(2);
    // and the top's Beijing a triangle beside San Francisco's oval (23 Dec 2026)
    await expect(page.locator('[data-pricing-hero-stamp="CN"] polygon[points="0,-92 106,76 -106,76"]')).toHaveCount(1);
    // The extra maps and gifts are tickets as Vs mode's card, each stamp whole inside its card
    // (19 Dec 2026, the user's wish: "these stamps need to be inside the container")
    await expect(page.locator('[data-pricing-hero-stamp]')).toHaveCount(2);
    for (const banner of ['[data-pricing-extra-maps]', '[data-pricing-gifts]']) {
      const card = await page.locator(banner).boundingBox();
      const stamp = await page.locator(`${banner} [data-pricing-stamp]`).boundingBox();
      expect(stamp.x).toBeGreaterThanOrEqual(card.x);
      expect(stamp.x + stamp.width).toBeLessThanOrEqual(card.x + card.width);
      expect(stamp.y).toBeGreaterThanOrEqual(card.y);
      expect(stamp.y + stamp.height).toBeLessThanOrEqual(card.y + card.height);
    }
    // The extra maps' prices on the tickets' lighter field paper (20 Dec 2026, the user's wish:
    // "these should be a lighter colour")
    await expect(page.locator('[data-extra-map-price]')).toHaveCount(2);
    for (const box of await page.locator('[data-extra-map-price]').all()) await expect(box).toHaveClass(/pricing-fields/);
    // Who each plan suits: the plans' own tickets (the same day, the user's wish: "these need
    // restyling as well"), their tear lines level across a wide screen
    await expect(page.locator('[data-choose-plan].pricing-ticket')).toHaveCount(3);
    await expect(page.locator('[data-choose-plan] [data-ticket-notch]')).toHaveCount(6);
    const chooseTears = await page.locator('[data-choose-words]').evaluateAll((all) => all.map((part) => Math.round(part.getBoundingClientRect().top)));
    if (page.viewportSize().width >= 1024) expect(new Set(chooseTears).size).toBe(1);
    // Three photos under the gifts, as the challenges pages' top lays them (20 Dec 2026, the
    // user's wish), each loaded once scrolled to
    const band = page.locator('[data-pricing-band-prints]');
    await band.scrollIntoViewIfNeeded();
    await expect(band.locator('[data-pricing-band-print] img')).toHaveCount(3);
    for (const img of await band.locator('img').all()) {
      await expect.poll(() => img.evaluate((photo) => photo.complete && photo.naturalWidth > 0)).toBe(true);
    }
    expect((await band.boundingBox()).y).toBeGreaterThan((await page.locator('[data-pricing-gifts]').boundingBox()).y);
    // The questions are the FAQ page's rows: one open at a time, every answer in the page
    const questions = page.locator('[data-pricing-questions]');
    await expect(questions.locator('article.faq-question')).toHaveCount(8);
    await expect(questions.locator('[data-faq-answer]')).toHaveCount(8);
    const buttons = questions.locator('h3 button');
    await buttons.nth(0).click();
    await expect(buttons.nth(0)).toHaveAttribute('aria-expanded', 'true');
    await buttons.nth(1).click();
    await expect(buttons.nth(0)).toHaveAttribute('aria-expanded', 'false');
    await expect(buttons.nth(1)).toHaveAttribute('aria-expanded', 'true');
    await expect(page.getByRole('link', { name: 'Read the FAQ on plans and prices' })).toHaveAttribute('href', '/faq#faq-plans');
    // The banner at the foot, its own photo on the right (the ticket every closing banner is since
    // 20 Dec 2026)
    const banner = page.locator('[data-call-to-action]');
    await banner.scrollIntoViewIfNeeded();
    await expect(banner.getByRole('heading', { name: 'Start mapping your world today' })).toBeVisible();
    await expect(banner.locator('[data-call-to-action-photo="ha-long-bay"] img')).toBeVisible();

    // Navy cards on the cream paper in light mode; cream cards on the navy in dark
    const plan = page.locator('[data-plan-card="FREE"]');
    expect(isNavy(await colourOf(questions, 'backgroundColor'))).toBe(true);
    expect(isCream(await colourOf(plan, 'color'))).toBe(true);
    await page.emulateMedia({ colorScheme: 'dark' });
    await expect(page.locator('[data-site-page]')).toHaveCSS('background-color', 'rgb(4, 41, 91)'); // --atlas-night
    await expect.poll(async () => isCream(await colourOf(questions, 'backgroundColor'))).toBe(true);
    expect(isNavy(await colourOf(plan, 'color'))).toBe(true);
  });

  test('light mode is the cream paper and navy cards, dark mode the navy and cream cards', async ({ page }) => {
    // A fill as red, green and blue, painted on a canvas: a colour mix comes back as color(srgb …)
    // (the site bar's colour is on its ::before since 22 Dec 2026, so `pseudo` reads that)
    const fill = (locator, pseudo = null) =>
      locator.evaluate((element, pseudoElement) => {
        const context = document.createElement('canvas').getContext('2d');
        context.fillStyle = getComputedStyle(element, pseudoElement).backgroundColor;
        context.fillRect(0, 0, 1, 1);
        return [...context.getImageData(0, 0, 1, 1).data.slice(0, 3)];
      }, pseudo);
    const isNavy = ([red, , blue]) => blue > red + 30 && red < 40;
    const isCream = ([red, green, blue]) => red > 200 && green > 180 && blue > 140;
    const groundOf = () =>
      page.locator('[data-site-page]').evaluate((el) => {
        const style = getComputedStyle(el);
        return { colour: style.backgroundColor, image: style.backgroundImage };
      });

    for (const address of ['/contact', '/about', '/account']) {
      await page.emulateMedia({ colorScheme: 'light' });
      await page.goto(address);
      const sitePage = page.locator('[data-site-page]');
      await expect(sitePage.locator('main h1').first()).toBeAttached({ timeout: 30_000 });
      const light = await groundOf();
      expect(light.colour, address).toBe('rgb(250, 245, 238)'); // --atlas-ground
      expect(light.image, address).toBe('none');
      // Its title over the gold swash
      await expect(sitePage.locator('main h1 + [data-gold-swash], main h1 ~ [data-gold-swash]').first(), address).toBeAttached();
      expect(isNavy(await fill(page.locator('[data-site-bar]'), '::before')), address).toBe(true);

      await page.emulateMedia({ colorScheme: 'dark' });
      // The browser restyles a moment after the switch
      await expect(sitePage).toHaveCSS('background-color', 'rgb(4, 41, 91)'); // --atlas-night
      const dark = await groundOf();
      expect(dark.colour, address).toBe('rgb(4, 41, 91)'); // --atlas-night
      expect(dark.image, address).toBe('none');
      expect(isNavy(await fill(page.locator('[data-site-bar]'), '::before')), address).toBe(true);
      expect(isNavy(await fill(page.locator('footer[data-atlas-footer]'))), address).toBe(true);
    }

    // On a guide: the facts card, the cookie choice and the Travel Desk navy in light mode, cream in dark
    await page.emulateMedia({ colorScheme: 'light' });
    await page.goto('/travel/europe/france');
    await expect(page.locator('main h1').first()).toBeVisible({ timeout: 30_000 });
    const overview = page.locator('[data-guide-facts]');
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

    // The FAQ's "Compare plans", beside its call to action
    await page.goto('/faq');
    const compare = page.locator('a.btn-paper', { hasText: 'Compare plans' });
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

// 20 Dec 2026, the user's wishes: "i dont want it to say menu or close. i want a burger icon and a
// cross icon" (and, a burgundy pill round them being "way too fat and ugly", just the icons),
// "remove the circle from around the icon on the selected item", "make the arrow the colour of
// the border and one size bigger", "logout doesnt need the cheveron on the right"
test.describe('The site bar’s menu', () => {
  test('a gold burger or cross alone; the page you’re on has no ring round its icon and a gold arrow', { tag: '@phone' }, async ({ page }) => {
    await page.setViewportSize({ width: 412, height: 915 });
    await page.goto('/about');
    const toggle = page.locator('[data-site-bar] .menu-toggle');
    await expect(toggle).toBeVisible();
    await expect(toggle).toHaveAccessibleName('Menu');
    await expect(toggle).toHaveText('');
    await expect(toggle).toHaveAttribute('data-menu-icon', 'burger');
    const look = (locator) =>
      locator.evaluate((el) => {
        const style = getComputedStyle(el);
        return { image: style.backgroundImage, border: style.borderTopColor, colour: style.color, width: style.width, ring: style.borderTopWidth, fill: style.backgroundColor };
      });
    await toggle.click();
    await expect(toggle).toHaveAttribute('data-menu-icon', 'cross');
    const nav = page.getByRole('navigation', { name: 'Main' });
    const about = nav.getByRole('link', { name: 'About' });
    await expect(about).toBeVisible();
    // The button is its icon alone, nothing behind or round it, in the chosen pill's gold (the
    // pointer off it, as it lightens under one)
    await page.mouse.move(2, 900);
    const [button, chosen] = await Promise.all([look(toggle), look(about)]);
    expect(button.image).toBe('none');
    expect(button.fill).toBe('rgba(0, 0, 0, 0)');
    expect(button.ring).toBe('0px');
    const [icon, arrow] = await Promise.all([look(about.locator('.nav-icon')), look(about.locator('.nav-arrow'))]);
    expect(button.colour).toBe(icon.colour);
    expect(button.colour).toBe(chosen.border);
    // No ring round the chosen pill's icon; its arrow its edge's gold, a size bigger (0.85rem)
    expect(icon.fill).toBe('rgba(0, 0, 0, 0)');
    expect(icon.border).toBe('rgba(0, 0, 0, 0)');
    expect(arrow.colour).toBe(chosen.border);
    expect(parseFloat(arrow.width)).toBeCloseTo(13.6, 1);
    // The words' box trimmed to their capitals and baseline, in the middle of each pill as the
    // icon is (the user's report: "the icons and text dont seem to be centered vertically")
    const middles = await nav.locator(':scope > ul > li > :is(a, button)').evaluateAll((pills) =>
      pills.map((pill) => {
        const middle = (el) => {
          const r = el.getBoundingClientRect();
          return (r.top + r.bottom) / 2;
        };
        const words = pill.querySelector('.nav-words').getBoundingClientRect();
        return { pill: middle(pill), icon: middle(pill.querySelector('.nav-icon svg')), words: middle(pill.querySelector('.nav-words')), height: words.height };
      }),
    );
    expect(middles.length).toBeGreaterThan(5);
    for (const { pill, icon, words, height } of middles) {
      expect(Math.abs(icon - pill)).toBeLessThanOrEqual(0.5);
      expect(Math.abs(words - pill)).toBeLessThanOrEqual(0.5);
      // Cap height to baseline, not the whole line
      expect(height).toBeLessThan(14);
    }
    // Logout, signed in as mock mode is, has no arrow
    await expect(nav.getByRole('button', { name: /^Log out / })).toBeVisible();
    await expect(nav.getByRole('button', { name: /^Log out / }).locator('.nav-arrow')).toHaveCount(0);
    // Shut it with the cross, back to the burger
    await toggle.click();
    await expect(nav).toBeHidden();
    await expect(toggle).toHaveAttribute('data-menu-icon', 'burger');
  });

  // 20 Dec 2026, the user's wish: "dont like the ring around the selected page on the navbar. can
  // we just have it as plain text in a differnet colour"
  test('on a wide screen the page you’re on is gold words alone, no pill or ring', async ({ page }) => {
    await page.setViewportSize({ width: 1400, height: 900 });
    await page.goto('/about');
    const nav = page.getByRole('navigation', { name: 'Main' });
    const about = nav.getByRole('link', { name: 'About' });
    const faq = nav.getByRole('link', { name: 'FAQ' });
    await expect(about).toBeVisible();
    await expect(about).toHaveAttribute('aria-current', 'page');
    await page.mouse.move(2, 890);
    const look = (locator) =>
      locator.evaluate((el) => {
        const style = getComputedStyle(el);
        return { colour: style.color, fill: style.backgroundColor, image: style.backgroundImage, shadow: style.boxShadow, ring: style.borderTopWidth };
      });
    const [chosen, other] = await Promise.all([look(about), look(faq)]);
    expect(chosen.fill).toBe('rgba(0, 0, 0, 0)');
    expect(chosen.image).toBe('none');
    expect(chosen.shadow).toBe('none');
    expect(chosen.ring).toBe('0px');
    expect(chosen.colour).not.toBe(other.colour);
  });
});

// 21 Dec 2026, the user's wishes: "styling the navbar more like our theme", then "move the nav
// items further right so it only has about pr-4", and no marks between the links (gold diamonds
// were tried). The bar a ticket: the name's stamp on a stub behind a dashed perforation punched top
// and bottom, a dashed line inside its edges, a flight path with a plane where there's room, the
// last link 1rem from the edge (styles/siteBar.css)
test.describe('The site bar as a ticket', () => {
  // The bar's drawing, the perforation's place (read by a probe placed at it), the name's and the
  // route's edges, any mark drawn before a link and the room after the last link
  const barLook = (page) =>
    page.evaluate(() => {
      const bar = document.querySelector('[data-site-bar]');
      const drawn = getComputedStyle(bar, '::before');
      const probe = document.createElement('span');
      probe.style.cssText = 'position:absolute;left:var(--perforation);top:0;width:0;height:0';
      bar.append(probe);
      const perforation = probe.getBoundingClientRect().left;
      probe.remove();
      const box = bar.getBoundingClientRect();
      const route = bar.querySelector('[data-bar-route]').getBoundingClientRect();
      const items = [...bar.querySelectorAll('#site-nav > ul > li')];
      const last = items.at(-1);
      const lastWords = (last.querySelector('a.sign-up') ?? last.querySelector('.nav-words')).getBoundingClientRect();
      const markBefore = (li) => {
        const style = getComputedStyle(li, '::before');
        return style.content === 'none' || style.display === 'none' ? null : { width: style.width, rotate: style.rotate };
      };
      return {
        mask: drawn.maskImage,
        image: drawn.backgroundImage,
        perforation: perforation - box.left,
        nameRight: bar.querySelector('.wordmark').getBoundingClientRect().right - box.left,
        route: route.width ? { left: route.left - box.left, right: route.right - box.left } : null,
        marks: items.map(markBefore),
        lastGap: box.right - lastWords.right,
        navLeft: Math.min(...items.map((li) => li.getBoundingClientRect().left)) - box.left,
      };
    });

  test('the name on a punched stub, dashed lines inside the edges, a route; nothing between the links, the last 1rem from the edge', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto('/about');
    await expect(page.getByRole('navigation', { name: 'Main' }).getByRole('link', { name: 'About' })).toBeVisible();
    const look = await barLook(page);
    // Two holes punched out of the bar (a mask), the perforation and the dashed lines drawn over
    // the navy, and no picture
    expect(look.mask.match(/radial-gradient/g)).toHaveLength(2);
    expect(look.image).toContain('repeating-linear-gradient');
    expect(look.image).not.toContain('url(');
    // The perforation 20px after the name, the route 20px after it, ending before the links
    expect(look.perforation - look.nameRight).toBeCloseTo(20, 0);
    expect(look.route).not.toBeNull();
    expect(look.route.left - look.perforation).toBeGreaterThanOrEqual(19);
    expect(look.route.right).toBeLessThan(look.navLeft);
    // Plain words, no mark between them
    expect(look.marks.length).toBeGreaterThan(5);
    for (const mark of look.marks) expect(mark).toBeNull();
    // Logout's words 1rem from the bar's right edge
    expect(look.lastGap).toBeCloseTo(16, 0);
  });

  test('from 1200px to 1439px the links fill the bar, so no route; still 1rem after the last', async ({ page }) => {
    await page.setViewportSize({ width: 1300, height: 900 });
    await page.goto('/about');
    await expect(page.getByRole('navigation', { name: 'Main' }).getByRole('link', { name: 'About' })).toBeVisible();
    const look = await barLook(page);
    expect(look.route).toBeNull();
    expect(look.lastGap).toBeCloseTo(16, 0);
  });

  test('signed out, Sign Up’s pill is 1rem from the edge', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await signOut(page);
    const nav = page.getByRole('navigation', { name: 'Main' });
    await expect(nav.getByRole('link', { name: 'Sign Up' })).toBeVisible();
    const look = await barLook(page);
    for (const mark of look.marks) expect(mark).toBeNull();
    expect(look.lastGap).toBeCloseTo(16, 0);
  });

  test('beside the menu button the route crosses the room; on a phone there’s none', { tag: '@phone' }, async ({ page }) => {
    await page.setViewportSize({ width: 800, height: 900 });
    await page.goto('/about');
    const toggle = page.locator('[data-site-bar] .menu-toggle');
    await expect(toggle).toBeVisible();
    let look = await barLook(page);
    expect(look.route).not.toBeNull();
    expect(look.route.left).toBeGreaterThan(look.perforation);
    expect(look.route.right).toBeLessThan((await toggle.boundingBox()).x);
    await page.setViewportSize({ width: 412, height: 915 });
    await expect(page.locator('[data-bar-route]')).toBeHidden();
    look = await barLook(page);
    expect(look.perforation).toBeGreaterThan(look.nameRight);
  });
});
