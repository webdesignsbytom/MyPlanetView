import { test, expect, goInApp, signOut, MOCK_STORE_KEY } from './fixtures.js';

// The print shop (HISTORY.md job 20; docs/API.md "The print shop"; 11 Dec 2026, the user's wish:
// "get the store going on its own pages"): your own photos printed by Printful as posters,
// framed posters, canvases, mugs and postcards, posted anywhere. Anyone tries a photo on a
// product; the sizes the photo has too few pixels for aren't offered; a signed-in member with a
// verified email sees the printer's price for an address, pays, and follows the order. Mock
// mode pays at once and posts it five seconds later; an address in North Korea is refused as
// Printful refuses a country it can't post to. The seed has one order, a framed poster for Gran.

// The preview's code holds the little 3D models' list on the dev server (as the postcards' does)
const DRAWN = { timeout: 45_000 };

/** A JPEG of `width` × `height`, drawn by the browser, for the photo input. */
async function photoOf(page, width, height) {
  const base64 = await page.evaluate(
    ([w, h]) => {
      const canvas = document.createElement('canvas');
      canvas.width = w;
      canvas.height = h;
      const ctx = canvas.getContext('2d');
      const sky = ctx.createLinearGradient(0, 0, 0, h);
      sky.addColorStop(0, 'rgb(40, 110, 170)');
      sky.addColorStop(1, 'rgb(240, 220, 160)');
      ctx.fillStyle = sky;
      ctx.fillRect(0, 0, w, h);
      return canvas.toDataURL('image/jpeg', 0.7).split(',')[1];
    },
    [width, height],
  );
  return { name: 'harbour.jpg', mimeType: 'image/jpeg', buffer: Buffer.from(base64, 'base64') };
}

/** Open a product and choose a photo of `width` × `height` for it, drawn on the product. */
async function tryPhoto(page, product, width = 3000, height = 2000) {
  await page.goto(`/shop/${product}`);
  await expect(page.locator('[data-shop-photo="none"]')).toBeVisible();
  await page.locator('[data-shop-photo-input]').setInputFiles(await photoOf(page, width, height));
  await expect(page.locator('[data-shop-photo="chosen"] [data-shop-preview]')).toHaveAttribute('data-shop-preview', 'drawn', DRAWN);
}

/** The address form, filled for Gran in Whitby (or another country). */
async function sendToGran(page, country = 'GB') {
  const order = page.locator('[data-shop-order]');
  await order.locator('input[autocomplete="shipping name"]').fill('Gran');
  await order.locator('input[autocomplete="shipping address-line1"]').fill('12 Harbour Row');
  await order.locator('input[autocomplete="shipping address-level2"]').fill('Whitby');
  await order.locator('input[autocomplete="shipping postal-code"]').fill('YO21 1AA');
  await order.getByLabel(/^Country/).selectOption(country);
  return order;
}

const size = (page, id) => page.locator(`[data-shop-size="${id}"]`);

test.describe('The print shop', () => {
  test('lists every product wearing a sample, with its lowest price', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/shop');
    await expect(page.getByRole('heading', { level: 1, name: 'Your travels, printed' })).toBeVisible();
    const products = page.locator('[data-shop-product]');
    await expect(products).toHaveCount(5);
    await expect(page.locator('[data-shop-from]')).toHaveText([/^From £\d+\.99$/, /^From £\d+\.99$/, /^From £\d+\.99$/, /^From £\d+\.99$/, /^From £\d+\.99$/]);
    await expect(page.locator('[data-shop-product="mug"] [data-shop-preview]')).toHaveAttribute('data-shop-preview', 'drawn', DRAWN);
    await page.locator('[data-shop-product="canvas"]').getByText('Try your photo').click();
    await expect(page).toHaveURL(/\/shop\/canvas$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Canvas' })).toBeVisible();
  });

  // 19 Dec 2026, the user's wish: "cards for items in the print shop need a better layout so they
  // are always matching. not having stuff at different heights on different products"
  test('the product cards line up: pictures one size, buttons, words and prices level across a row', async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 900 });
    await page.goto('/shop');
    await expect(page.locator('[data-shop-from]')).toHaveCount(5);
    await expect(page.locator('[data-shop-preview="drawn"]')).toHaveCount(5, DRAWN);
    const cards = await page.locator('[data-shop-product]').evaluateAll((items) =>
      items.map((item) => {
        const at = (selector) => {
          const box = item.querySelector(selector).getBoundingClientRect();
          return { top: Math.round(box.top), height: Math.round(box.height), width: Math.round(box.width) };
        };
        return {
          card: at('article'),
          picture: at('[data-shop-picture-box]'),
          button: at('.btn-poster'),
          blurb: at('p[id$="-blurb"]'),
          price: at('[data-shop-from]'),
          stub: at('[data-shop-stub]'),
        };
      }),
    );
    // Every picture the same size, whatever the product's shape
    for (const card of cards) {
      expect(card.picture.height).toBe(cards[0].picture.height);
      expect(card.picture.width).toBe(cards[0].picture.width);
    }
    // Three to a row at this width: each row's parts level
    for (const row of [cards.slice(0, 3), cards.slice(3)]) {
      for (const part of ['card', 'picture', 'button', 'blurb', 'price', 'stub']) {
        expect(new Set(row.map((card) => card[part].top)).size, part).toBe(1);
      }
      expect(new Set(row.map((card) => card.card.height)).size).toBe(1);
    }
    // The price's stub runs the card's whole width, a punch on each edge where its tear line meets it
    // (19 Dec 2026, the user's wish: "just needs a tiny bit of the sites style")
    // (inside the card's 1px edge on each side)
    for (const card of cards) expect(card.stub.width).toBeGreaterThanOrEqual(card.card.width - 2);
    const punches = await page.locator('[data-shop-product="mug"]').evaluate((item) => {
      const card = item.querySelector('article').getBoundingClientRect();
      return [...item.querySelectorAll('[data-shop-notch]')].map((notch) => {
        const box = notch.getBoundingClientRect();
        return { middle: Math.round(box.left + box.width / 2), left: Math.round(card.left), right: Math.round(card.right) };
      });
    });
    expect(punches).toHaveLength(2);
    expect(Math.abs(punches[0].middle - punches[0].left)).toBeLessThanOrEqual(1);
    expect(Math.abs(punches[1].middle - punches[1].right)).toBeLessThanOrEqual(1);
  });

  // 19 Dec 2026, the user's report and wishes: "nothing happens when i click sideways", "choose
  // photo is supposed to open your album or open your file explorer", "its missing all the good
  // stuff a product page needs"
  test('a product wears the sample until a photo is chosen, and turns on its side', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/shop/postcard');
    const preview = page.locator('[data-shop-photo="none"] [data-shop-preview]');
    await expect(preview).toHaveAttribute('data-shop-preview', 'drawn', DRAWN);
    const shape = () => preview.evaluate((canvas) => (canvas.width > canvas.height ? 'landscape' : 'portrait'));
    expect(await shape()).toBe('portrait');
    await page.locator('[data-shop-orientation="landscape"]').click();
    await expect.poll(shape).toBe('landscape');
    await expect(page.locator('[data-shop-photo]')).toContainText('wearing our sample');

    // The buying card's price, and the product page's parts under it
    const buy = page.locator('[data-shop-buy]');
    await expect(buy.getByRole('heading', { level: 1, name: 'Postcard' })).toBeVisible();
    await expect(buy.locator('[data-shop-price-value]')).toHaveText(/^£\d+\.99$/);
    await expect(page.getByRole('navigation', { name: 'Breadcrumb' }).getByRole('link', { name: 'Print shop' })).toBeVisible();
    await expect(page.locator('[data-shop-price-table] tbody tr')).toHaveCount(1);
    await expect(page.locator('[data-shop-question]')).toHaveCount(7);
    // Nothing wider than the screen, the price table on a phone too
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(overflow).toBeLessThanOrEqual(0);
  });

  test('a member chooses a photo from their map’s albums', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/shop/framed-poster');
    await expect(page.locator('[data-shop-preview]')).toHaveAttribute('data-shop-preview', 'drawn', DRAWN);
    await page.locator('[data-shop-photo-source="albums"]').click();
    const album = page.getByRole('dialog', { name: 'Choose a photo' });
    await expect(album).toBeVisible();
    await album.locator('[data-album-photo]').first().click();
    await expect(album).toBeHidden();
    await expect(page.locator('[data-shop-photo="chosen"] [data-shop-preview]')).toHaveAttribute('data-shop-preview', 'drawn', DRAWN);
    await expect(page.locator('[data-shop-zoom]')).toBeVisible();
    // Signed in and verified: the order form follows
    await expect(page.locator('[data-shop-order]')).toBeVisible();
  });

  test('a visitor’s albums button asks them to sign in, and comes back', async ({ page }) => {
    await signOut(page);
    await goInApp(page, '/shop/mug');
    const albums = page.locator('[data-shop-photo-source="albums"]');
    await expect(albums).toContainText('Sign in to use the photos on your map');
    await albums.click();
    await expect(page).toHaveURL(/\/login$/);
  });

  test('offers only the sizes a photo prints well enough at, and warns when one may look soft', async ({ page }) => {
    await tryPhoto(page, 'poster', 3000, 2000);
    // A landscape photo: the poster lies on its side
    await expect(page.locator('[data-shop-orientation="landscape"] input')).toBeChecked();
    await expect(size(page, 8947)).toHaveAttribute('data-shop-quality', 'good');
    await expect(size(page, 19516)).toHaveAttribute('data-shop-quality', 'soft');
    await expect(size(page, 19516)).toContainText('may look a little soft');
    await expect(size(page, 19515)).toHaveAttribute('data-shop-quality', 'poor');
    await expect(size(page, 19515).locator('input')).toBeDisabled();
    await expect(size(page, 8954).locator('input')).toBeDisabled();

    // Zoomed right in, even the smallest would print blurry, and can't be priced
    await page.locator('[data-shop-zoom]').fill('4');
    await expect(page.locator('[data-shop-sharpness]')).toContainText('would print blurry');
    await expect(page.getByRole('button', { name: 'See the price' })).toBeDisabled();
    await page.locator('[data-shop-zoom]').fill('1');
    await expect(page.getByRole('button', { name: 'See the price' })).toBeEnabled();
  });

  test('a member prices a present for Gran, pays, and follows the order to the post', { tag: '@phone' }, async ({ page }) => {
    // Pricing, paying, the post's few seconds and the admin's page: past 60 s on a busy machine
    test.slow();
    await tryPhoto(page, 'framed-poster', 2400, 3200);
    await page.locator('[data-shop-frame="oak"]').click();
    await expect(page.locator('[data-shop-frame="oak"] input')).toBeChecked();
    const order = await sendToGran(page);
    await order.getByLabel('It’s a present').check();
    await order.getByLabel('A note to go with it (optional)').fill('For your wall. Love, Charlie');
    await order.getByRole('button', { name: 'See the price' }).click();

    const quote = order.locator('[data-shop-quote]');
    await expect(quote).toBeVisible();
    await expect(quote.locator('[data-shop-total]')).toHaveText(/^£\d+\.\d\d$/);
    const total = await quote.locator('[data-shop-total]').textContent();
    await expect(quote).toContainText('oak frame');
    await order.getByRole('button', { name: `Pay ${total}` }).click();

    await expect(page).toHaveURL(/\/shop\/orders\/[^/?]+\?paid=1$/);
    await expect(page.locator('[data-shop-thanks]')).toBeVisible();
    await expect(page.getByRole('heading', { level: 1, name: /^Framed poster, .+, oak frame$/ })).toBeVisible();
    // Sent to the printer, or posted already: the mock posts it 5 s after paying (MOCK_POST_MS),
    // which a busy machine's page could take to show (19 Dec 2026)
    await expect(page.locator('[data-shop-status]')).toHaveAttribute('data-shop-status', /^(SENT|SHIPPED)$/);
    await expect(page.getByRole('main')).toContainText('For your wall. Love, Charlie');
    await expect(page.getByRole('main')).toContainText(total);

    // A few seconds later the printer has posted it
    // (each reload draws the page from scratch: 2 s per try was too short for a phone on a busy
    // machine, 19 Dec 2026)
    await expect(async () => {
      await page.reload();
      await expect(page.locator('[data-shop-status]')).toHaveAttribute('data-shop-status', 'SHIPPED', { timeout: 10_000 });
    }).toPass({ timeout: 40_000 });
    await expect(page.locator('[data-shop-tracking]')).toContainText('Royal Mail');

    await page.getByRole('link', { name: 'All your orders' }).click();
    await expect(page.getByRole('heading', { level: 1, name: 'Your orders' })).toBeVisible();
    await expect(page.locator('[data-shop-order-item]')).toHaveCount(2);
    await expect(page.locator('[data-shop-order-item]').first()).toContainText(total);

    // The admins see it, with what it cost and left us
    await page.goto('/admin/shop?mockRole=ADMIN');
    await expect(page.getByRole('heading', { level: 1, name: 'Print shop orders' })).toBeVisible();
    await expect(page.locator('[data-admin-shop-order]')).toHaveCount(2);
    await expect(page.locator('[data-admin-shop-order]').first()).toContainText('Left for us');
  });

  // A bank debit's money on its way (docs/API.md "Late payments", 31 Dec 2026): mock mode pays at
  // once, so the order is put in the saved demo data, a copy of the seed's
  test('an order paid by bank debit says its money is on its way, and stops checking', async ({ page }) => {
    await page.goto('/shop/orders');
    await expect(page.getByRole('heading', { level: 1, name: 'Your orders' })).toBeVisible();
    await expect(page.locator('[data-shop-order-item]').first()).toBeVisible();
    const id = '0b6f2c1e-7a1d-4c3e-9f00-5e1a7e0d1a7e';
    await page.evaluate(
      ({ key, orderId }) => {
        const db = JSON.parse(localStorage.getItem(key));
        const [seed] = db.shopOrders;
        const now = new Date().toISOString();
        const late = { ...seed, id: orderId, status: 'DRAFT', paymentPendingAt: now, createdAt: now, paidAt: null, sentAt: null, shippedAt: null };
        db.shopOrders = [...db.shopOrders, { ...late, trackingNumber: null, trackingUrl: null, carrier: null }];
        localStorage.setItem(key, JSON.stringify(db));
      },
      { key: MOCK_STORE_KEY, orderId: id },
    );
    await page.goto(`/shop/orders/${id}?paid=1`);
    await expect(page.locator('[data-shop-thanks]')).toHaveText('Thank you. Bank payments take a few days to clear: we’ll email you once yours has.');
    const card = page.locator('[data-shop-status="PENDING"]');
    await expect(card).toContainText('Payment on its way');
    await expect(card).toContainText('Bank payments take a few days to clear. Once yours has, it goes to the printer and we’ll email you.');

    // In the buyer's list too
    await page.getByRole('link', { name: 'All your orders' }).click();
    await expect(page.locator(`[data-shop-order-item="${id}"]`)).toHaveAttribute('data-shop-status', 'PENDING');
  });

  test('the printer’s refusal of an address is said in words', async ({ page }) => {
    await tryPhoto(page, 'mug', 3000, 1200);
    await expect(page.locator('[data-shop-layout="wrap"] input')).toBeChecked();
    const order = await sendToGran(page, 'KP');
    await order.getByRole('button', { name: 'See the price' }).click();
    await expect(order.getByRole('alert')).toContainText('Printful can\'t ship to this country');
    await expect(order.locator('[data-shop-quote]')).toHaveCount(0);
  });

  test('a visitor tries a photo, then is asked to sign in to order', async ({ page }) => {
    await signOut(page);
    await goInApp(page, '/shop/postcard');
    await expect(page.getByRole('heading', { level: 1, name: 'Postcard' })).toBeVisible();
    await page.locator('[data-shop-photo-input]').setInputFiles(await photoOf(page, 1800, 1200));
    await expect(page.locator('[data-shop-preview]')).toHaveAttribute('data-shop-preview', 'drawn', DRAWN);
    await expect(page.locator('[data-shop-sign-in]')).toBeVisible();
    await expect(page.locator('[data-shop-order]')).toHaveCount(0);
  });
});
