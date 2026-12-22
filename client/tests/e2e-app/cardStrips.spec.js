import { test, expect } from './fixtures.js';

// Card headers on the lighter strip (21 Dec 2026, the user's wish: headers with a title and the
// gold pointy line under it "are supposed to be a lighter blue colour", as the map's panels'
// are, but not those that are part of a ticket design; the user chose the cards, from a check of
// every page): each title here is on the lighter paper with the gold rule under it, and no card
// on these pages keeps a title on its own navy over a gold rule, tickets and boarding passes
// aside. Admin pages aren't checked (the user: not for now).

// Pages whose cards load after the page draws (the shop's catalogue, the credits' lists)
const LOADED = { timeout: 30_000 };

async function expectStrips(page, names) {
  for (const name of names) {
    // A card's title (the user agreements' Contents lists the sections again as smaller headings)
    const heading = page.getByRole('heading', { level: 2, name, exact: true }).first();
    await expect(heading).toBeVisible(LOADED);
    const strip = await heading.evaluate((h) => {
      const header = h.closest('[data-card-strip]');
      if (!header) return null;
      return { paper: Boolean(h.closest('.paper-aged')), rule: header.lastElementChild.classList.contains('atlas-rule') };
    });
    expect(strip, `${name} is on the lighter strip`).toEqual({ paper: true, rule: true });
  }
  const plain = await page.evaluate(() =>
    [...document.querySelectorAll('[data-atlas-card] .atlas-rule')]
      .filter((rule) => rule.getBoundingClientRect().width > 1)
      .filter((rule) => !rule.closest('[data-card-strip], .paper-aged, [data-boarding-pass], .stub-ticket'))
      .map((rule) => rule.parentElement.textContent.trim().slice(0, 40)),
  );
  expect(plain, 'no title left on the card’s own navy').toEqual([]);
}

// The room above a title's capitals (from the card's inner gold line, 7px in from its edge) and
// under them (from their foot to the gold rule), measured from the font's own figures
const capitalsRoom = (heading) =>
  heading.evaluate((h) => {
    const cs = getComputedStyle(h);
    const context = document.createElement('canvas').getContext('2d');
    context.font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const m = context.measureText(h.textContent);
    const box = h.getBoundingClientRect();
    const baseline = box.top + (parseFloat(cs.lineHeight) - (m.fontBoundingBoxAscent + m.fontBoundingBoxDescent)) / 2 + m.fontBoundingBoxAscent;
    const innerLine = h.closest('[data-atlas-card]').getBoundingClientRect().top + 7;
    const rule = h.closest('[data-card-strip]').querySelector('.atlas-rule').getBoundingClientRect().top;
    return { above: baseline - m.actualBoundingBoxAscent - innerLine, below: rule - baseline };
  });

test.describe('card titles on the lighter strip', () => {
  // ("How to play" is drawn on the page itself, not in a card, since 21 Dec 2026, the user's wish)
  test('the daily landmark: today’s game and its history', async ({ page }) => {
    await page.goto('/daily-landmark-game');
    await expectStrips(page, ['Today’s landmark', 'Your game history']);
    // The game's own top keeps its two parts, centred on the strip
    await expect(page.locator('[data-daily-header] .paper-aged')).toHaveText('Guess the countryToday’s landmark');
    // The capitals in the middle of the strip, between the card's inner line and the rule (21 Dec
    // 2026, the user's report: with the same padding above and below they sat high)
    await page.evaluate(() => document.fonts.ready);
    // ("Your game history" has its kicker, "Past landmarks", above its title, so only the plain title is measured)
    for (const name of ['Today’s landmark']) {
      const { above, below } = await capitalsRoom(page.getByRole('heading', { level: 2, name, exact: true }));
      expect(Math.abs(above - below), `${name}: ${above.toFixed(1)}px above, ${below.toFixed(1)}px below`).toBeLessThanOrEqual(2.5);
    }
  });

  test('contact, the user agreements and the credits', async ({ page }) => {
    await page.goto('/contact');
    await expectStrips(page, ['Get in touch']);
    await page.goto('/user-agreements');
    await expectStrips(page, ['Contents', 'Terms & Conditions', 'Privacy & Data']);
    await page.goto('/credits');
    await expect(page.locator('[data-credit]').first()).toBeVisible(LOADED);
    await expectStrips(page, ['About these credits', 'The home page', 'Landmarks', 'Words from Wikipedia']);
  });

  test('the shop: its products, a product’s page and the orders', async ({ page }) => {
    await page.goto('/shop');
    await expectStrips(page, ['Poster', 'Framed poster', 'How it works']);
    await page.locator('a[href^="/shop/"]:not([href^="/shop/orders"])').first().click();
    await expectStrips(page, ['Your photo', 'Sizes and prices', 'What you get']);
    await page.goto('/shop/orders');
    await expectStrips(page, ['Orders']);
    await page.locator('a[href^="/shop/orders/"]').first().click();
    await expect(page.locator('[data-shop-status] [data-card-strip] .paper-aged h2')).toBeVisible(LOADED);
    await expectStrips(page, []);
  });

  test('a friends challenge, gifts, importing, the photo scan, comparing maps and the guess game', async ({ page }) => {
    await page.goto('/challenges');
    await page.locator('a[href^="/challenges/"]:not([href*="/join/"])').first().click();
    await expectStrips(page, ['Leaderboard', 'Invite friends', 'Your map']);
    await page.goto('/gifts');
    await expectStrips(page, ['Choose the gift', 'Your gifts']);
    await page.goto('/import');
    await expectStrips(page, ['Your Polarsteps download']);
    // The photo scan's steps are one card of accordion sections (22 Dec 2026), not strips
    await page.goto('/scan');
    await expect(page.locator('[data-scan-steps]')).toBeVisible(LOADED);
    await page.goto('/compare');
    await expectStrips(page, ['Choose two maps']);
    await page.goto('/guess/GWHR-2WAS-7MAP');
    await expectStrips(page, ['How to play']);
  });
});
