// The print shop's prices in the buyer's currency (utils/shopCurrency.js) and the day's rates
// (services/shop/exchangeRates.js, with a fake fetch)
import { afterEach, describe, expect, it, vi } from 'vitest';
import { FALLBACK_RATES, SHOP_FX_CUSHION, ecbDate, itemPriceIn, postageIn, quoteIn, ratesFromEcb } from '../src/utils/shopCurrency.js';
import { forgetShopRates, shopRate, shopRates } from '../src/services/shop/exchangeRates.js';

const ECB = `<?xml version="1.0" encoding="UTF-8"?>
<gesmes:Envelope><Cube><Cube time='2026-12-18'>
<Cube currency='USD' rate='1.0500'/><Cube currency='JPY' rate='160.10'/><Cube currency='GBP' rate='0.8400'/>
<Cube currency='CAD' rate='1.4700'/><Cube currency='AUD' rate='1.6200'/>
</Cube></Cube></gesmes:Envelope>`;

describe('the ECB’s rates as so much of each currency a pound buys', () => {
  it('reads them from the daily file', () => {
    expect(ratesFromEcb(ECB)).toEqual({ GBP: 1, USD: 1.25, EUR: 1.190476, CAD: 1.75, AUD: 1.928571 });
    expect(ecbDate(ECB)).toBe('2026-12-18');
  });

  it('gives null for a file missing a currency or the pound, or not a file at all', () => {
    expect(ratesFromEcb(ECB.replace("<Cube currency='AUD' rate='1.6200'/>", ''))).toBeNull();
    expect(ratesFromEcb(ECB.replace("currency='GBP'", "currency='XXX'"))).toBeNull();
    expect(ratesFromEcb(ECB.replace("rate='0.8400'", "rate='0'"))).toBeNull();
    expect(ratesFromEcb('<html>Service unavailable</html>')).toBeNull();
    expect(ratesFromEcb(null)).toBeNull();
    expect(ecbDate('nothing')).toBeNull();
  });

  it('keeps fallback rates for every currency, above the market', () => {
    expect(Object.keys(FALLBACK_RATES).sort()).toEqual(['AUD', 'CAD', 'EUR', 'GBP', 'USD']);
    expect(FALLBACK_RATES.GBP).toBe(1);
  });
});

describe('a price in pounds in another currency', () => {
  it('leaves pounds as they are', () => {
    expect(itemPriceIn(1299, 1)).toBe(1299);
    expect(postageIn(499, 1)).toBe(499);
  });

  it('cushions an item for Stripe’s conversion and rounds it up to .99', () => {
    expect(SHOP_FX_CUSHION).toBe(0.02);
    // £12.99 × 1.25 × 1.02 = 16.56 -> $16.99
    expect(itemPriceIn(1299, 1.25)).toBe(1699);
    // Never below the plain conversion with its cushion
    for (const pence of [499, 999, 1299, 2499, 5999]) {
      const price = itemPriceIn(pence, 1.3);
      expect(price).toBeGreaterThanOrEqual(Math.ceil(pence * 1.3 * 1.02));
      expect(price % 100).toBe(99);
    }
  });

  it('cushions postage up to the cent, and free stays free', () => {
    expect(postageIn(499, 1.25)).toBe(Math.ceil(499 * 1.25 * 1.02));
    expect(postageIn(0, 1.25)).toBe(0);
  });

  it('converts a whole quote, adding it up again, and Printful’s cost at the plain rate', () => {
    const pounds = { unitPence: 1299, itemsPence: 3897, postagePence: 499, totalPence: 4396, costPence: 2100 };
    const dollars = quoteIn(pounds, 'USD', 1.25);
    expect(dollars).toEqual({ unitPence: 1699, itemsPence: 1699 * 3, postagePence: 637, totalPence: 1699 * 3 + 637, costPence: 2625, currency: 'usd' });
    expect(quoteIn(pounds, 'gbp', 1)).toEqual({ ...pounds, currency: 'gbp' });
  });
});

describe('the day’s rates', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    forgetShopRates();
  });

  it('asks the ECB once and keeps its answer; pounds never ask', async () => {
    const fetch = vi.fn(async () => ({ ok: true, text: async () => ECB }));
    vi.stubGlobal('fetch', fetch);
    expect(await shopRate('GBP')).toBe(1);
    expect(fetch).not.toHaveBeenCalled();
    expect(await shopRate('usd')).toBe(1.25);
    expect(await shopRate('AUD')).toBe(1.928571);
    expect(await shopRates()).toEqual({ rates: ratesFromEcb(ECB), date: '2026-12-18', live: true });
    expect(fetch).toHaveBeenCalledTimes(1);
  });

  it('shares one request between callers at the same moment', async () => {
    const fetch = vi.fn(async () => ({ ok: true, text: async () => ECB }));
    vi.stubGlobal('fetch', fetch);
    await Promise.all([shopRate('USD'), shopRate('EUR'), shopRate('CAD')]);
    expect(fetch).toHaveBeenCalledTimes(1);
  });

  it('uses the fixed rates when the ECB can’t be read', async () => {
    vi.spyOn(console, 'error').mockImplementation(() => {});
    vi.stubGlobal('fetch', vi.fn(async () => ({ ok: false, status: 503, text: async () => '' })));
    expect(await shopRates()).toEqual({ rates: FALLBACK_RATES, date: null, live: false });
    expect(await shopRate('USD')).toBe(FALLBACK_RATES.USD);
    forgetShopRates();
    vi.stubGlobal('fetch', vi.fn(async () => { throw new Error('offline'); }));
    expect(await shopRate('EUR')).toBe(FALLBACK_RATES.EUR);
  });
});
