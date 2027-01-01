import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import client from '@/api/client';
import { getGift, getMyGifts, redeemGift, startGiftCheckout } from '@/api/giftsApi';

vi.mock('@/api/client', async () => {
  const { makeFakeClient } = await import('./fakeClient.js');
  return { default: makeFakeClient(), apiHost: '' };
});

// The setup picks pounds; a browser in Toronto guesses Canadian dollars
beforeEach(() => {
  client.reset();
  vi.spyOn(Intl.DateTimeFormat.prototype, 'resolvedOptions').mockReturnValue({ timeZone: 'America/Toronto' });
});
afterEach(() => vi.restoreAllMocks());

describe('giftsApi', () => {
  it('lists the gifts you bought and the offers, priced in the currency asked', async () => {
    client.answerWith({ gifts: [], offers: [] });
    await expect(getMyGifts()).resolves.toEqual({ gifts: [], offers: [] });
    expect(client.get).toHaveBeenCalledWith('/api/gifts', true, { params: { currency: 'GBP', guess: 'CAD' } });
  });

  it('starts a gift’s Checkout on the billing routes, in the currency asked', async () => {
    client.answerWith({ url: 'https://checkout.example.com' });
    const body = { plan: 'PREMIUM', toName: 'Jo', message: 'Enjoy' };
    await expect(startGiftCheckout(body)).resolves.toEqual({ url: 'https://checkout.example.com' });
    expect(client.post).toHaveBeenCalledWith('/api/billing/gift-checkout', { ...body, currency: 'GBP', currencyGuess: 'CAD' });
  });

  it('opens a gift by its code, encoded', async () => {
    await getGift('ABCD EFGH/IJKL');
    expect(client.get).toHaveBeenCalledWith('/api/gifts/ABCD%20EFGH%2FIJKL');
  });

  it('redeems a code', async () => {
    client.answerWith({ grant: { plan: 'REGULAR' } });
    await expect(redeemGift('ABCD-EFGH-IJKL')).resolves.toEqual({ grant: { plan: 'REGULAR' } });
    expect(client.post).toHaveBeenCalledWith('/api/gifts/redeem', { code: 'ABCD-EFGH-IJKL' });
  });

  // 2 Jan 2027, the browser test run's finding 54: yes to ending a free trial that's running
  it('redeems a code ending a free trial, once asked', async () => {
    client.answerWith({ grant: { plan: 'REGULAR' } });
    await redeemGift('ABCD-EFGH-IJKL', { endTrial: true });
    expect(client.post).toHaveBeenCalledWith('/api/gifts/redeem', { code: 'ABCD-EFGH-IJKL', endTrial: true });
  });
});
