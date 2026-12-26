import { test, expect } from './fixtures.js';

// 19 Dec 2026, the user's wish: "All these plain text sections on any page need ... more padding
// ... Not on large screens. But on all below. So the text start and ends at the same line
// position as the text in the blue areas" (ground-inset in index.css). And the footer: "Put the
// company stamp in the top center of the footer. The stamp from the contact page", "Add a dashed
// thin border all around the outside of the footer. Like with px-1 from the sides".

// Where a block's own words start and end: its content box, inside its padding
async function wordsBox(locator) {
  return locator.evaluate((el) => {
    const rect = el.getBoundingClientRect();
    const style = getComputedStyle(el);
    return { left: rect.left + parseFloat(style.paddingLeft), right: rect.right - parseFloat(style.paddingRight) };
  });
}

// A card's words: inside its edge and padding
async function cardWordsBox(locator) {
  return locator.evaluate((el) => {
    const rect = el.getBoundingClientRect();
    const style = getComputedStyle(el);
    const left = rect.left + parseFloat(style.borderLeftWidth) + parseFloat(style.paddingLeft);
    const right = rect.right - parseFloat(style.borderRightWidth) - parseFloat(style.paddingRight);
    return { left, right };
  });
}

const lineUp = (a, b) => {
  expect(Math.abs(a.left - b.left)).toBeLessThanOrEqual(1.5);
  expect(Math.abs(a.right - b.right)).toBeLessThanOrEqual(1.5);
};

test.describe('Words on the page’s ground', () => {
  test('line up with the words in the cards on a phone and a tablet, and keep the page’s edge from lg', { tag: '@phone' }, async ({ page, isMobile }) => {
    // A country guide: its Practical facts heading over the facts' card
    await page.goto('/travel/oceania/australia');
    const heading = page.locator('section[aria-labelledby="country-facts-heading"] > header');
    const facts = page.locator('[data-guide-facts]');
    await expect(facts).toBeVisible();
    if (!isMobile) {
      // From lg as the page lays them out: the heading at the card's edge
      const box = await facts.boundingBox();
      expect(Math.abs((await wordsBox(heading)).left - box.x)).toBeLessThanOrEqual(1);
      return;
    }
    lineUp(await wordsBox(heading), await cardWordsBox(facts));
    // About: its story beside its first ticket's words
    await page.goto('/about');
    const story = page.locator('[data-about-story]');
    await expect(story).toBeVisible();
    const ticket = page.locator('[data-about-feature]').first();
    const card = await ticket.boundingBox();
    const storyBox = await wordsBox(story);
    expect(storyBox.left - card.x).toBeGreaterThan(20);
    expect(Math.abs(storyBox.left - (await ticket.locator('h3').boundingBox()).x)).toBeLessThanOrEqual(2);

    // On a tablet too, the facts' card being in as far
    await page.setViewportSize({ width: 768, height: 1000 });
    await page.goto('/travel/oceania/australia');
    await expect(facts).toBeVisible();
    lineUp(await wordsBox(heading), await cardWordsBox(facts));
  });
});

test.describe('The footer', () => {
  test('on a wide screen has the company’s stamp in the left column under the name and tagline', async ({ page }) => {
    // 20 Dec 2026, the user's wish: "the logo on large screens is supposed to go on the left hand
    // column under the text"
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto('/about');
    const footer = page.locator('footer[data-atlas-footer]');
    const stamp = footer.locator('[data-footer-stamp] [data-passport-office-stamp]');
    await stamp.scrollIntoViewIfNeeded();
    await expect(stamp).toBeVisible();
    // The stamp's box (its ring is drawn a little inside it, room for the tilt)
    const mark = await footer.locator('[data-footer-stamp]').boundingBox();
    const name = await footer.locator('#footer-brand').boundingBox();
    const tagline = await footer.locator('section[aria-labelledby="footer-brand"] p').boundingBox();
    // Under the words, its left edge theirs, and clear of the first column of links beside it
    expect(mark.y).toBeGreaterThan(tagline.y + tagline.height);
    expect(Math.abs(mark.x - name.x)).toBeLessThanOrEqual(2);
    const explore = await footer.locator('nav').first().boundingBox();
    expect(mark.x + mark.width).toBeLessThan(explore.x);
    // Nothing of the footer above the columns: the name and the links' headings start level
    expect(Math.abs(name.y - explore.y)).toBeLessThanOrEqual(8);
  });

  test('has the company’s stamp at the top in the middle and a thin dashed line just inside its edge', { tag: '@phone' }, async ({ page }) => {
    // Below xl the name's column runs across the footer, so the stamp sits above it in the middle
    await page.setViewportSize({ width: 412, height: 915 });
    await page.goto('/about');
    const footer = page.locator('footer[data-atlas-footer]');
    const stamp = footer.locator('[data-footer-stamp] [data-passport-office-stamp]');
    await stamp.scrollIntoViewIfNeeded();
    await expect(stamp).toBeVisible();
    const box = await footer.boundingBox();
    const mark = await stamp.boundingBox();
    // In the middle, above the site's name
    expect(Math.abs(mark.x + mark.width / 2 - (box.x + box.width / 2))).toBeLessThanOrEqual(2);
    const brand = await footer.locator('#footer-brand').boundingBox();
    expect(mark.y + mark.height).toBeLessThan(brand.y);
    // Gold, as on the contact page
    await expect(stamp).toHaveClass(/text-atlas-gold/);
    // The dashed line: an outline 4px inside the footer's edge
    const line = await footer.evaluate((el) => {
      const style = getComputedStyle(el);
      return { style: style.outlineStyle, width: style.outlineWidth, offset: style.outlineOffset };
    });
    expect(line).toEqual({ style: 'dashed', width: '1px', offset: '-4px' });
  });

  test('on a phone its links sit as far in from the left as the address from the right', { tag: '@phone' }, async ({ page }) => {
    // 20 Dec 2026, the user's wish: "move the links on the left in a bit so the footer looks more
    // even on phones"
    await page.setViewportSize({ width: 412, height: 915 });
    await page.goto('/about');
    const footer = page.locator('footer[data-atlas-footer]');
    await footer.scrollIntoViewIfNeeded();
    await page.evaluate(() => document.fonts.ready);
    const box = await footer.boundingBox();
    // The left column's links and the right column's widest line, the address
    const leftEdge = await footer
      .locator('nav')
      .first()
      .locator('a, button')
      .evaluateAll((links) => Math.min(...links.map((link) => link.getBoundingClientRect().left)));
    const address = await footer.locator('address a').evaluate((link) => {
      const range = document.createRange();
      range.selectNodeContents(link);
      return range.getBoundingClientRect().right;
    });
    const fromLeft = leftEdge - box.x;
    const fromRight = box.x + box.width - address;
    // In from the padding, and the two the same within a couple of pixels
    expect(fromLeft).toBeGreaterThan(30);
    expect(Math.abs(fromLeft - fromRight)).toBeLessThanOrEqual(2);
  });
});
