// Ordering (components/shop/ShopOrderCard.jsx): the address, how many, a present's note, the
// printer's price for that address, then Stripe.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import ShopOrderCard from '@/components/shop/ShopOrderCard';
import { quoteShopOrder, startShopCheckout } from '@/api/shopApi';
import { goToUrl } from '@/utils/plans/billing';
import { trackCheckoutStarted } from '@/utils/analytics/siteActions';

vi.mock('@/api/shopApi', () => ({ quoteShopOrder: vi.fn(), startShopCheckout: vi.fn() }));
vi.mock('@/utils/plans/billing', async (importOriginal) => ({ ...(await importOriginal()), goToUrl: vi.fn() }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({ ...(await importOriginal()), trackCheckoutStarted: vi.fn() }));

const QUOTE = { unitPence: 1999, itemsPence: 3998, postagePence: 517, totalPence: 4515, currency: 'gbp' };
const ORDER = { productKey: 'poster', variantId: 8947, layout: null };
let prepare;

beforeEach(() => {
  vi.clearAllMocks();
  // React warns about the customisable select's <button>; the browser draws it rightly
  vi.spyOn(console, 'error').mockImplementation(() => {});
  prepare = vi.fn(async (onStage) => {
    onStage('making');
    return 'myplanetview/shop/u/print-1.jpg';
  });
  quoteShopOrder.mockResolvedValue({ quote: QUOTE });
  startShopCheckout.mockResolvedValue({ url: 'https://checkout.stripe.test/c', orderId: 'o1', quote: QUOTE });
});

const show = (props = {}) => render(<ShopOrderCard order={ORDER} printSignature='sig-1' preparePrintFile={prepare} problem='' {...props} />);
const type = (selector, value) => fireEvent.change(document.querySelector(selector), { target: { value } });
const fillGran = () => {
  type('[autocomplete="shipping name"]', 'Gran');
  type('[autocomplete="shipping address-line1"]', '12 Harbour Row');
  type('[autocomplete="shipping address-level2"]', 'Whitby');
  type('[autocomplete="shipping postal-code"]', 'YO21 1AA');
  fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: 'GB' } });
};

describe('ShopOrderCard', () => {
  it('asks for what’s missing before anything is made or sent', async () => {
    show();
    fireEvent.click(screen.getByText('See the price'));
    expect(await screen.findByText('Who is it for?')).toBeTruthy();
    expect(screen.getByText('Which country, please?')).toBeTruthy();
    expect(prepare).not.toHaveBeenCalled();
    expect(quoteShopOrder).not.toHaveBeenCalled();
  });

  it('asks for a state where the post needs one', async () => {
    show();
    fillGran();
    fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: 'US' } });
    fireEvent.click(screen.getByText('See the price'));
    expect(await screen.findByText('State, please.')).toBeTruthy();
  });

  it('prices the order for that address, then pays for it as a present', async () => {
    show();
    fillGran();
    fireEvent.change(screen.getByLabelText(/How many/), { target: { value: '2' } });
    fireEvent.click(screen.getByText('See the price'));
    const quote = await waitFor(() => {
      const found = document.querySelector('[data-shop-quote]');
      expect(found).toBeTruthy();
      return found;
    });
    expect(quoteShopOrder).toHaveBeenCalledWith({
      productKey: 'poster',
      variantId: 8947,
      layout: undefined,
      quantity: 2,
      printFileKey: 'myplanetview/shop/u/print-1.jpg',
      recipient: { name: 'Gran', address1: '12 Harbour Row', address2: undefined, city: 'Whitby', countryCode: 'GB', stateCode: undefined, zip: 'YO21 1AA', phone: undefined },
    });
    expect(quote.querySelector('[data-shop-items]').textContent).toBe('£39.98');
    expect(quote.querySelector('[data-shop-postage]').textContent).toBe('£5.17');
    expect(quote.querySelector('[data-shop-total]').textContent).toBe('£45.15');
    expect(quote.textContent).toContain('2 × Poster, 21 × 30 cm');

    fireEvent.click(screen.getByLabelText('It’s a present'));
    fireEvent.change(screen.getByLabelText(/A note to go with it/), { target: { value: 'Happy birthday, Gran!' } });
    fireEvent.click(screen.getByText('Pay £45.15'));
    await waitFor(() => expect(goToUrl).toHaveBeenCalledWith('https://checkout.stripe.test/c'));
    expect(startShopCheckout).toHaveBeenCalledWith(expect.objectContaining({ quantity: 2, giftNote: 'Happy birthday, Gran!', printFileKey: 'myplanetview/shop/u/print-1.jpg' }));
    expect(trackCheckoutStarted).toHaveBeenCalledWith({ item: 'print', pence: 4515, currency: 'gbp' });
  });

  it('asks the price again once anything changes', async () => {
    show();
    fillGran();
    fireEvent.click(screen.getByText('See the price'));
    await waitFor(() => expect(document.querySelector('[data-shop-quote]')).toBeTruthy());
    type('[autocomplete="shipping address-level2"]', 'Scarborough');
    expect(document.querySelector('[data-shop-quote]')).toBeNull();
    expect(screen.getByText('See the price')).toBeTruthy();
  });

  it('names the field the server refused, or says what went wrong', async () => {
    quoteShopOrder.mockRejectedValueOnce(Object.assign(new Error('x'), { friendlyMessage: 'Please check the delivery address.', response: { data: { field: 'zip' } } }));
    show();
    fillGran();
    fireEvent.click(screen.getByText('See the price'));
    expect(await screen.findByText(/Check the postcode/)).toBeTruthy();

    quoteShopOrder.mockRejectedValueOnce(Object.assign(new Error('x'), { friendlyMessage: 'The printer couldn\'t take that order: Printful can\'t ship to this country.' }));
    fireEvent.click(screen.getByText('See the price'));
    expect(await screen.findByText(/Printful can't ship/)).toBeTruthy();
  });

  // 1 Jan 2027, the bug hunt: a page left open for hours kept sending the same old picture
  describe('a picture the server says to make again', () => {
    const tooOld = () =>
      Object.assign(new Error('x'), { friendlyMessage: 'That picture was made a while ago. Please make it again.', response: { status: 400, data: { field: 'printFileKey' } } });

    beforeEach(() => {
      let made = 0;
      prepare.mockImplementation(async (onStage, { fresh = false } = {}) => {
        onStage('making');
        made += 1;
        return fresh ? `myplanetview/shop/u/print-fresh-${made}.jpg` : 'myplanetview/shop/u/print-1.jpg';
      });
    });

    it('makes and uploads it again by itself, once, for the price', async () => {
      quoteShopOrder.mockRejectedValueOnce(tooOld());
      show();
      fillGran();
      fireEvent.click(screen.getByText('See the price'));
      await waitFor(() => expect(document.querySelector('[data-shop-quote]')).toBeTruthy());
      expect(prepare).toHaveBeenCalledTimes(2);
      expect(prepare.mock.calls[1][1]).toEqual({ fresh: true });
      expect(quoteShopOrder.mock.calls.map(([body]) => body.printFileKey)).toEqual(['myplanetview/shop/u/print-1.jpg', 'myplanetview/shop/u/print-fresh-2.jpg']);
      expect(screen.queryByText(/made a while ago/)).toBeNull();

      // Paying takes the new one
      fireEvent.click(screen.getByText('Pay £45.15'));
      await waitFor(() => expect(goToUrl).toHaveBeenCalled());
      expect(startShopCheckout).toHaveBeenCalledWith(expect.objectContaining({ printFileKey: 'myplanetview/shop/u/print-fresh-2.jpg' }));
    });

    it('makes it again when paying too', async () => {
      show();
      fillGran();
      fireEvent.click(screen.getByText('See the price'));
      await waitFor(() => expect(document.querySelector('[data-shop-quote]')).toBeTruthy());

      startShopCheckout.mockRejectedValueOnce(tooOld());
      fireEvent.click(screen.getByText('Pay £45.15'));
      await waitFor(() => expect(goToUrl).toHaveBeenCalledWith('https://checkout.stripe.test/c'));
      expect(startShopCheckout.mock.calls.map(([body]) => body.printFileKey)).toEqual(['myplanetview/shop/u/print-1.jpg', 'myplanetview/shop/u/print-fresh-2.jpg']);
    });

    it('says so when it’s refused again after one more go, never trying in a loop', async () => {
      quoteShopOrder.mockRejectedValueOnce(tooOld()).mockRejectedValueOnce(tooOld());
      show();
      fillGran();
      fireEvent.click(screen.getByText('See the price'));
      expect(await screen.findByText('That picture was made a while ago. Please make it again.')).toBeTruthy();
      expect(prepare).toHaveBeenCalledTimes(2);
      expect(quoteShopOrder).toHaveBeenCalledTimes(2);
    });
  });

  it('can’t be priced while the crop would print blurry', () => {
    show({ problem: 'Zoomed in this far, your photo would print blurry.' });
    expect(screen.getByText('See the price').closest('button').disabled).toBe(true);
    expect(screen.getByText('Zoomed in this far, your photo would print blurry.')).toBeTruthy();
  });
});
