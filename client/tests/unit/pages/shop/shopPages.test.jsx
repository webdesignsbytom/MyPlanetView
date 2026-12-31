// The print shop's own pages (src/pages/shop/): the shop, your orders and one order.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import ShopPage from '@/pages/shop/ShopPage';
import ShopOrdersPage from '@/pages/shop/ShopOrdersPage';
import ShopOrderPage from '@/pages/shop/ShopOrderPage';
import { getMyShopOrder, getMyShopOrders, getShopProducts } from '@/api/shopApi';
import { forgetShopCatalogue } from '@/hooks/useShopCatalogue';
import { trackCheckoutPaid } from '@/utils/analytics/siteActions';
import { shopCatalogue } from '../../shopCatalogue.js';
import { SHOP_PRODUCT_KEYS } from '@/utils/shop/shopProducts';
import { SHOP_ORDERS_PAGE_URL, SHOP_ORDER_PAGE_URL, SHOP_PAGE_URL } from '@/utils/constants/routes';
import { authValue, headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/shopApi', () => ({ getShopProducts: vi.fn(), getMyShopOrders: vi.fn(), getMyShopOrder: vi.fn() }));
vi.mock('@/utils/shop/shopDrawing', async (importOriginal) => ({ ...(await importOriginal()), productPicture: vi.fn(() => new Promise(() => {})) }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({ ...(await importOriginal()), trackCheckoutPaid: vi.fn() }));

const ORDER = {
  id: 'o1',
  reference: 'SO-0A1B2C3D',
  status: 'SHIPPED',
  productKey: 'framed-poster',
  variantId: 11791,
  name: 'Framed poster, 30 × 40 cm, oak frame',
  quantity: 1,
  layout: null,
  recipient: { name: 'Gran', address1: '12 Harbour Row', address2: null, city: 'Whitby', countryCode: 'GB', stateCode: null, zip: 'YO21 1AA', phone: null },
  giftNote: 'For your wall.',
  currency: 'gbp',
  unitPence: 5499,
  itemsPence: 5499,
  postagePence: 1117,
  totalPence: 6616,
  trackingNumber: 'JD0146',
  trackingUrl: 'https://example.com/track/JD0146',
  carrier: 'Royal Mail',
  createdAt: '2026-12-01T10:00:00.000Z',
  paidAt: '2026-12-01T10:00:00.000Z',
  sentAt: '2026-12-01T10:01:00.000Z',
  shippedAt: '2026-12-04T09:00:00.000Z',
  refundedAt: null,
};

beforeEach(() => {
  vi.clearAllMocks();
  forgetShopCatalogue();
  getShopProducts.mockResolvedValue(shopCatalogue());
});

describe('ShopPage', () => {
  it('has one main and one h1, and every product with its lowest price', async () => {
    renderPage(<ShopPage />, { path: SHOP_PAGE_URL });
    await waitFor(() => expect(document.querySelectorAll('[data-shop-from]')).toHaveLength(SHOP_PRODUCT_KEYS.length));
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual(['Your travels, printed']);
    const products = [...document.querySelectorAll('[data-shop-product]')].map((li) => li.getAttribute('data-shop-product'));
    expect(products).toEqual(SHOP_PRODUCT_KEYS);
    const poster = document.querySelector('[data-shop-product="poster"]');
    expect(poster.querySelector('a').getAttribute('href')).toBe('/shop/poster');
    expect(poster.querySelector('[data-shop-from]').textContent).toMatch(/^From £\d+\.99$/);
    expect(screen.queryByText('Your orders')).toBeNull();
  });

  // 19 Dec 2026, the user's wish: "always matching. not having stuff at different heights"
  it('lays every product out alike: its picture in a box of one shape, then the button, words and price at the foot', async () => {
    renderPage(<ShopPage />, { path: SHOP_PAGE_URL });
    await waitFor(() => expect(document.querySelectorAll('[data-shop-from]')).toHaveLength(SHOP_PRODUCT_KEYS.length));
    for (const key of SHOP_PRODUCT_KEYS) {
      const card = document.querySelector(`[data-shop-product="${key}"] article`);
      expect(card.className).toContain('grid-rows-[auto_1fr]');
      const box = card.querySelector('[data-shop-picture-box]');
      expect(box.className).toContain('aspect-[4/5]');
      expect(box.querySelector('img, canvas').className).toContain('object-contain');
      // The body: the picture and button, the words taking the room left, the price's stub last
      const body = box.closest('a').parentElement;
      expect(body.className).toContain('grid-rows-[auto_1fr_auto]');
      expect([...body.children].map((el) => el.tagName)).toEqual(['A', 'P', 'DIV']);
      expect(body.lastElementChild.hasAttribute('data-shop-stub')).toBe(true);
      expect(body.lastElementChild.querySelector('[data-shop-from]')).toBeTruthy();
    }
  });

  // 19 Dec 2026, the user's wish: "style the product cards on the shop page a little better. just
  // needs a tiny bit of the sites style": a ticket's number over each name, a shadow under the
  // picture, and the price on a stub torn off along a dashed line, punched at both ends, with a
  // barcode
  it('makes each card a ticket: its number, the price on a punched stub with a barcode', async () => {
    renderPage(<ShopPage />, { path: SHOP_PAGE_URL });
    await waitFor(() => expect(document.querySelectorAll('[data-shop-from]')).toHaveLength(SHOP_PRODUCT_KEYS.length));
    SHOP_PRODUCT_KEYS.forEach((key, index) => {
      const card = document.querySelector(`[data-shop-product="${key}"] article`);
      expect(card.querySelector('header p').textContent).toBe(`No. 0${index + 1}`);
      expect(card.querySelector('[data-shop-picture-box]').className).toContain('shadow-lift-sm');
      const stub = card.querySelector('[data-shop-stub]');
      // Across the whole card, under a dashed tear line
      expect(stub.className).toContain('-mx-6');
      expect(stub.className).toContain('border-dashed');
      const notches = stub.querySelectorAll('[data-shop-notch]');
      expect(notches).toHaveLength(2);
      for (const notch of notches) {
        expect(notch.getAttribute('aria-hidden')).toBe('true');
        expect(notch.className).toContain('atlas-navy');
      }
      expect(stub.querySelector('[data-barcode]').getAttribute('aria-hidden')).toBe('true');
      // "From" in gold over the price, read as one: "From £11.99"
      const from = stub.querySelector('[data-shop-from]');
      expect(from.firstElementChild.className).toContain('text-atlas-gold');
      expect(from.textContent).toMatch(/^From £\d+\.99$/);
    });
  });

  it('links a member to their orders, and says when the shop is closed', async () => {
    getShopProducts.mockResolvedValue({ ...shopCatalogue(), open: false });
    renderPage(<ShopPage />, { path: SHOP_PAGE_URL, auth: signedIn() });
    expect(await screen.findByText(/isn’t taking orders yet/)).toBeTruthy();
    expect(screen.getByText('Your orders').getAttribute('href')).toBe('/shop/orders');
  });

  it('says so when the catalogue can’t be read', async () => {
    getShopProducts.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'No response from the server.' }));
    renderPage(<ShopPage />, { path: SHOP_PAGE_URL, auth: authValue() });
    expect(await screen.findByText('No response from the server.')).toBeTruthy();
  });
});

describe('ShopOrdersPage', () => {
  it('lists your orders with where each has got to', async () => {
    getMyShopOrders.mockResolvedValue({ orders: [ORDER, { ...ORDER, id: 'o2', status: 'SENT', quantity: 3, trackingUrl: null, recipient: null }] });
    renderPage(<ShopOrdersPage />, { path: SHOP_ORDERS_PAGE_URL, auth: signedIn() });
    await waitFor(() => expect(document.querySelectorAll('[data-shop-order-item]')).toHaveLength(2));
    expect(headings()).toEqual(['Your orders']);
    const [first, second] = document.querySelectorAll('[data-shop-order-item]');
    expect(first.textContent).toContain('Framed poster, 30 × 40 cm, oak frame');
    expect(first.textContent).toContain('Posted · £66.16 · SO-0A1B2C3D');
    expect(first.textContent).toContain('To Gran, United Kingdom');
    expect(first.querySelector('a').getAttribute('href')).toBe('/shop/orders/o1');
    expect(first.querySelector('a[target="_blank"]').getAttribute('href')).toBe(ORDER.trackingUrl);
    expect(second.textContent).toContain('3 × Framed poster');
    expect(second.textContent).toContain('Being printed');
    expect(second.textContent).toContain('Delivered');
  });

  it('says when there’s nothing yet', async () => {
    getMyShopOrders.mockResolvedValue({ orders: [] });
    renderPage(<ShopOrdersPage />, { path: SHOP_ORDERS_PAGE_URL, auth: signedIn() });
    expect(await screen.findByText('Nothing ordered yet.')).toBeTruthy();
  });
});

describe('ShopOrderPage', () => {
  it('shows the order, where it’s going, the gift note and its tracking', async () => {
    getMyShopOrder.mockResolvedValue({ order: ORDER });
    renderPage(<ShopOrderPage />, { path: SHOP_ORDER_PAGE_URL, at: '/shop/orders/o1', auth: signedIn() });
    await waitFor(() => expect(document.querySelector('[data-shop-status="SHIPPED"]')).toBeTruthy());
    expect(getMyShopOrder).toHaveBeenCalledWith('o1');
    expect(headings()).toEqual(['Framed poster, 30 × 40 cm, oak frame']);
    const main = onlyMain().main;
    expect(main.textContent).toContain('Gran12 Harbour RowWhitby YO21 1AAUnited Kingdom');
    expect(main.textContent).toContain('For your wall.');
    expect(main.textContent).toContain('£66.16');
    expect(document.querySelector('[data-shop-tracking]').textContent).toContain('Royal Mail: JD0146');
    expect(main.textContent).toContain('with SO-0A1B2C3D');
    expect(document.querySelector('[data-shop-thanks]')).toBeNull();
    expect(trackCheckoutPaid).not.toHaveBeenCalled();
  });

  it('thanks the buyer back from Checkout, counts the purchase, and checks until it’s paid', async () => {
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] });
    try {
      getMyShopOrder.mockResolvedValueOnce({ order: { ...ORDER, status: 'DRAFT', paidAt: null } }).mockResolvedValue({ order: { ...ORDER, status: 'PAID' } });
      renderPage(<ShopOrderPage />, { path: SHOP_ORDER_PAGE_URL, at: '/shop/orders/o1?paid=1', auth: signedIn() });
      expect(document.querySelector('[data-shop-thanks]')).toBeTruthy();
      expect(trackCheckoutPaid).toHaveBeenCalledWith('print');
      await vi.waitFor(() => expect(document.querySelector('[data-shop-status="DRAFT"]')).toBeTruthy());
      await vi.advanceTimersByTimeAsync(3000);
      await vi.waitFor(() => expect(document.querySelector('[data-shop-status="PAID"]')).toBeTruthy());
      await vi.advanceTimersByTimeAsync(30000);
      expect(getMyShopOrder).toHaveBeenCalledTimes(2);
    } finally {
      vi.useRealTimers();
    }
  });

  // A bank debit's money on its way (docs/API.md "Late payments", 31 Dec 2026): days, so no checking
  it('says a bank payment takes a few days, and doesn’t keep checking', async () => {
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] });
    try {
      getMyShopOrder.mockResolvedValue({ order: { ...ORDER, status: 'PENDING', paidAt: null } });
      renderPage(<ShopOrderPage />, { path: SHOP_ORDER_PAGE_URL, at: '/shop/orders/o1?paid=1', auth: signedIn() });
      await vi.waitFor(() => expect(document.querySelector('[data-shop-status="PENDING"]')).toBeTruthy());
      expect(document.querySelector('[data-shop-thanks]').textContent).toBe('Thank you. Bank payments take a few days to clear: we’ll email you once yours has.');
      expect(document.querySelector('[data-shop-status="PENDING"]').textContent).toContain('Payment on its way');
      await vi.advanceTimersByTimeAsync(60000);
      expect(getMyShopOrder).toHaveBeenCalledTimes(1);
    } finally {
      vi.useRealTimers();
    }
  });

  it('says so when the order can’t be found', async () => {
    getMyShopOrder.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'That order couldn\'t be found.' }));
    renderPage(<ShopOrderPage />, { path: SHOP_ORDER_PAGE_URL, at: '/shop/orders/nope', auth: signedIn() });
    expect(await screen.findByText('That order couldn\'t be found.')).toBeTruthy();
    expect(headings()).toEqual(['Your order']);
  });
});
