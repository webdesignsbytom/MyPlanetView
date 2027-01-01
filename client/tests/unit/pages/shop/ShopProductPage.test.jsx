// One product of the print shop (src/pages/shop/ShopProductPage.jsx; HISTORY.md job 20): anyone
// tries a photo on it; only a signed-in member with a verified email orders, and the print
// file is made and uploaded once for each photo, size and crop.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import ShopProductPage from '@/pages/shop/ShopProductPage';
import { getShopProducts, presignShopPrintFile, quoteShopOrder } from '@/api/shopApi';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useShopPicture from '@/hooks/useShopPicture';
import { forgetShopCatalogue } from '@/hooks/useShopCatalogue';
import { makePrintFile } from '@/utils/shop/shopDrawing';
import { putFile } from '@/utils/photos/putFile';
import { shopCatalogue } from '../../shopCatalogue.js';
import { SHOP_PRODUCT_PAGE_URL } from '@/utils/constants/routes';
import { authValue, elsewhere, headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/shopApi', () => ({ getShopProducts: vi.fn(), presignShopPrintFile: vi.fn(), quoteShopOrder: vi.fn(), startShopCheckout: vi.fn() }));
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn(() => false) }));
vi.mock('@/hooks/useShopPicture', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useDefaultMap', () => ({ default: vi.fn(() => ({ mapId: 'map-home', noMap: false, error: null })) }));
vi.mock('@/utils/photos/putFile', () => ({ putFile: vi.fn() }));
vi.mock('@/utils/shop/shopDrawing', async (importOriginal) => ({
  ...(await importOriginal()),
  productPicture: vi.fn(() => new Promise(() => {})),
  makePrintFile: vi.fn(),
}));

const photoOf = (width, height) => ({ id: 1, full: { width, height, kind: 'full' }, small: { width: width / 4, height: height / 4 }, width, height });
const choose = vi.fn();
const withPhoto = (picture) => useShopPicture.mockReturnValue({ picture, busy: false, error: '', choose });

const open = (product = 'poster', { auth = signedIn(), at } = {}) =>
  renderPage(<ShopProductPage />, { path: SHOP_PRODUCT_PAGE_URL, at: at ?? `/shop/${product}`, auth });
const size = (id) => document.querySelector(`[data-shop-size="${id}"]`);
const type = (selector, value) => fireEvent.change(document.querySelector(selector), { target: { value } });

beforeEach(() => {
  vi.clearAllMocks();
  vi.spyOn(console, 'error').mockImplementation(() => {});
  forgetShopCatalogue();
  getShopProducts.mockResolvedValue(shopCatalogue());
  useMustVerifyEmail.mockReturnValue(false);
  withPhoto(null);
  makePrintFile.mockResolvedValue({ blob: new Blob(['jpeg']), width: 2480, height: 3543, contentType: 'image/jpeg' });
  presignShopPrintFile.mockResolvedValue({ key: 'myplanetview/shop/user-1/print-1.jpg', upload: { url: 'https://bucket.test/put' } });
  putFile.mockResolvedValue(undefined);
  quoteShopOrder.mockResolvedValue({ quote: { unitPence: 1999, itemsPence: 1999, postagePence: 517, totalPence: 2516, currency: 'gbp' } });
});

describe('ShopProductPage', () => {
  it('has one main and one h1, the product’s sizes and prices, and asks for a photo', async () => {
    open('canvas');
    await waitFor(() => expect(document.querySelectorAll('[data-shop-size]')).toHaveLength(7));
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual(['Canvas']);
    expect(document.querySelector('[data-shop-photo]').getAttribute('data-shop-photo')).toBe('none');
    expect(screen.getByText('Choose from your albums')).toBeTruthy();
    expect(screen.getByText('Upload from your device')).toBeTruthy();
    expect(document.querySelector('[data-shop-order]')).toBeNull();
    expect(size(19293).textContent).toMatch(/£\d+\.99/);
  });

  // 19 Dec 2026, the user's wish: "the style of these item pages needs updating to match the site
  // ... there is no pricing data. its missing all the good stuff a product page needs"
  it('is a product page: a trail back, the buying card with its price, then sizes and prices, what you get and questions', async () => {
    open('framed-poster');
    await waitFor(() => expect(document.querySelector('[data-shop-price]')).toBeTruthy());
    // The trail back to the shop
    const trail = screen.getByRole('navigation', { name: 'Breadcrumb' });
    expect(trail.querySelector('a').getAttribute('href')).toBe('/shop');
    expect(trail.querySelector('[aria-current="page"]').textContent).toBe('Framed poster');
    // The buying card: its number, its name as the h1, the chosen size's price and what it covers
    const buy = document.querySelector('[data-shop-buy]');
    expect(buy.getAttribute('aria-labelledby')).toBe('shop-product-heading');
    expect(buy.querySelector('h1').id).toBe('shop-product-heading');
    expect(buy.textContent).toContain('Print shop · No. 02');
    expect(buy.querySelector('[data-gold-swash]')).toBeTruthy();
    expect(buy.querySelector('[data-shop-price-size]').textContent).toBe('21 × 30 cm, Black frame');
    expect(buy.querySelector('[data-shop-price-value]').textContent).toMatch(/^£\d+\.99$/);
    expect(buy.querySelector('[data-shop-price-note]').textContent).toContain('Postage to your address is added');
    expect([...buy.querySelectorAll('[data-shop-promise]')].map((li) => li.getAttribute('data-shop-promise'))).toEqual(['made', 'posted', 'private']);
    expect(buy.querySelectorAll('[data-shop-notch]')).toHaveLength(2);
    expect(buy.querySelector('[data-shop-photo-first]')).toBeTruthy();
    // A different size chosen moves the price and the table's mark
    fireEvent.click(size(9357).querySelector('input'));
    await waitFor(() => expect(buy.querySelector('[data-shop-price-size]').textContent).toBe('30 × 40 cm, Black frame'));
    // Sizes and prices: every size, a column per frame, the chosen one marked
    const table = document.querySelector('[data-shop-price-table] table');
    expect([...table.querySelectorAll('thead th')].map((th) => th.textContent)).toEqual(['Size', 'Black', 'White', 'Oak']);
    expect(table.querySelectorAll('tbody tr')).toHaveLength(5);
    expect(document.querySelector('[data-shop-price-row="30 × 40 cm"]').getAttribute('data-chosen')).toBe('true');
    // What you get, and the questions in the FAQ's rows, one open at a time
    expect(document.querySelector('[data-shop-details]').textContent).toContain('Frames in black, white or oak.');
    const questions = document.querySelector('[data-shop-questions]');
    expect(questions.querySelectorAll('[data-shop-question]')).toHaveLength(7);
    expect(questions.querySelector('#faq-shop-postage')).toBeTruthy();
  });

  it('moves a frame’s change off a size Printful no longer makes, to the nearest it does', async () => {
    const catalogue = shopCatalogue();
    const framed = catalogue.products.find((p) => p.key === 'framed-poster');
    framed.variants = framed.variants.map((v) => (v.id === 19653 ? { ...v, pricePence: null, available: false } : v));
    getShopProducts.mockResolvedValue({ ...catalogue, live: true });
    open('framed-poster');
    await waitFor(() => expect(document.querySelectorAll('[data-shop-size]')).toHaveLength(5));
    fireEvent.click(size(19643).querySelector('input')); // A2, black
    await waitFor(() => expect(size(19643).querySelector('input').checked).toBe(true));
    fireEvent.click(document.querySelector('[data-shop-frame="oak"] input'));
    // A2 in oak can't be had: the nearest oak size that can, 30 × 40 cm, is chosen
    await waitFor(() => expect(size(11791).querySelector('input').checked).toBe(true));
    expect(size(19653).querySelector('input').disabled).toBe(true);
  });

  it('sends an unknown product back to the shop', () => {
    open('tea-towel');
    expect(elsewhere().getAttribute('data-elsewhere')).toBe('/shop');
  });

  it('turns to a landscape photo’s way round, and says how sharp it prints', async () => {
    withPhoto(photoOf(1600, 1200));
    open();
    await waitFor(() => expect(document.querySelector('[data-shop-orientation="landscape"] input').checked).toBe(true));
    expect(document.querySelector('[data-shop-photo]').getAttribute('data-shop-photo')).toBe('chosen');
    expect(size(8947).getAttribute('data-shop-quality')).toBe('soft');
    expect(document.querySelector('[data-shop-sharpness]').textContent).toContain('may look a little soft');
    expect(size(19515).querySelector('input').disabled).toBe(true);
  });

  it('moves off a size the photo can’t print', async () => {
    withPhoto(photoOf(6000, 9000));
    open();
    await waitFor(() => expect(size(8947).getAttribute('data-shop-quality')).toBe('good'));
    fireEvent.click(size(8954).querySelector('input'));
    expect(size(8954).querySelector('input').checked).toBe(true);
  });

  it('asks a visitor to sign in to order, and to come back here', async () => {
    withPhoto(photoOf(6000, 9000));
    open('poster', { auth: authValue() });
    const card = await waitFor(() => {
      const found = document.querySelector('[data-shop-sign-in]');
      expect(found).toBeTruthy();
      return found;
    });
    fireEvent.click(screen.getByText('Sign in'));
    expect(elsewhere().getAttribute('data-from')).toBe('/shop/poster');
    expect(card).toBeTruthy();
  });

  it('asks an unverified member to verify first', async () => {
    useMustVerifyEmail.mockReturnValue(true);
    withPhoto(photoOf(6000, 9000));
    open();
    await waitFor(() => expect(document.querySelector('[data-shop-verify]')).toBeTruthy());
    expect(document.querySelector('[data-shop-order]')).toBeNull();
  });

  it('takes no orders while the shop is closed', async () => {
    getShopProducts.mockResolvedValue({ ...shopCatalogue(), open: false });
    withPhoto(photoOf(6000, 9000));
    open();
    await waitFor(() => expect(document.querySelector('[data-shop-closed]')).toBeTruthy());
    expect(document.querySelector('[data-shop-order]')).toBeNull();
  });

  it('makes the print file from the photo itself, uploads it once, and prices the order', async () => {
    const picture = photoOf(6000, 9000);
    withPhoto(picture);
    open();
    await waitFor(() => expect(document.querySelector('[data-shop-order]')).toBeTruthy());
    type('[autocomplete="shipping name"]', 'Gran');
    type('[autocomplete="shipping address-line1"]', '12 Harbour Row');
    type('[autocomplete="shipping address-level2"]', 'Whitby');
    fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: 'GB' } });
    fireEvent.click(screen.getByText('See the price'));
    await waitFor(() => expect(document.querySelector('[data-shop-total]')).toBeTruthy());
    expect(makePrintFile).toHaveBeenCalledWith(picture.full, expect.objectContaining({ key: 'poster' }), { width: 2480, height: 3543, dpi: 300, face: null }, expect.objectContaining({ variantId: 8947, orientation: 'portrait' }));
    expect(presignShopPrintFile).toHaveBeenCalledWith({ contentType: 'image/jpeg', bytes: 4 });
    expect(putFile).toHaveBeenCalledWith('https://bucket.test/put', expect.any(Blob), 'image/jpeg', undefined, 4);
    expect(quoteShopOrder).toHaveBeenCalledWith(expect.objectContaining({ printFileKey: 'myplanetview/shop/user-1/print-1.jpg', variantId: 8947 }));

    // Another address: the same print file, priced again
    type('[autocomplete="shipping address-level2"]', 'Scarborough');
    fireEvent.click(screen.getByText('See the price'));
    await waitFor(() => expect(quoteShopOrder).toHaveBeenCalledTimes(2));
    expect(makePrintFile).toHaveBeenCalledTimes(1);
    expect(presignShopPrintFile).toHaveBeenCalledTimes(1);
  });

  // 1 Jan 2027, the bug hunt: left open for hours, the page kept sending the same old picture
  it('makes and uploads the print file again when the server says it’s too old, then keeps the new one', async () => {
    withPhoto(photoOf(6000, 9000));
    presignShopPrintFile
      .mockResolvedValueOnce({ key: 'myplanetview/shop/user-1/print-old.jpg', upload: { url: 'https://bucket.test/put' } })
      .mockResolvedValueOnce({ key: 'myplanetview/shop/user-1/print-new.jpg', upload: { url: 'https://bucket.test/put' } });
    quoteShopOrder
      .mockRejectedValueOnce(Object.assign(new Error('x'), { friendlyMessage: 'That picture was made a while ago. Please make it again.', response: { status: 400, data: { field: 'printFileKey' } } }))
      .mockResolvedValue({ quote: { unitPence: 1999, itemsPence: 1999, postagePence: 517, totalPence: 2516, currency: 'gbp' } });
    open();
    await waitFor(() => expect(document.querySelector('[data-shop-order]')).toBeTruthy());
    type('[autocomplete="shipping name"]', 'Gran');
    type('[autocomplete="shipping address-line1"]', '12 Harbour Row');
    type('[autocomplete="shipping address-level2"]', 'Whitby');
    fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: 'GB' } });
    fireEvent.click(screen.getByText('See the price'));
    await waitFor(() => expect(document.querySelector('[data-shop-total]')).toBeTruthy());
    expect(makePrintFile).toHaveBeenCalledTimes(2);
    expect(quoteShopOrder.mock.calls.map(([body]) => body.printFileKey)).toEqual(['myplanetview/shop/user-1/print-old.jpg', 'myplanetview/shop/user-1/print-new.jpg']);

    // Priced again: the new one, not made a third time
    type('[autocomplete="shipping address-level2"]', 'Scarborough');
    fireEvent.click(screen.getByText('See the price'));
    await waitFor(() => expect(quoteShopOrder).toHaveBeenCalledTimes(3));
    expect(quoteShopOrder.mock.calls[2][0].printFileKey).toBe('myplanetview/shop/user-1/print-new.jpg');
    expect(makePrintFile).toHaveBeenCalledTimes(2);
  });

  it('says no payment was taken, back from a cancelled Checkout', async () => {
    open('poster', { at: '/shop/poster?cancelled=1' });
    expect(await screen.findByText(/No payment was taken/)).toBeTruthy();
  });
});
