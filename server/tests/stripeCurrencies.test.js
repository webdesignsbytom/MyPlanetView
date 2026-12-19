// npm run stripe:currencies (scripts/stripe-currencies.mjs) against a fake Stripe: each price's
// other currencies, and with --create a new price for one at an old amount (19 Dec 2026)
import { describe, expect, it } from 'vitest';
import { LINES, currencyOptions, newPriceParams, stripeCurrencies } from '../scripts/stripe-currencies.mjs';
import { PRICES } from '../src/utils/constants/plans.js';

/** A fake Stripe holding `prices` by id: retrieve, update, create and list, each call kept */
function fakeStripe(prices) {
  const byId = new Map(prices.map((p) => [p.id, structuredClone(p)]));
  const calls = { update: [], create: [] };
  let next = 1;
  return {
    byId,
    calls,
    prices: {
      retrieve: async (id) => structuredClone(byId.get(id)),
      update: async (id, params) => {
        calls.update.push([id, params]);
        const price = byId.get(id);
        price.currency_options = Object.fromEntries(Object.entries(params.currency_options).map(([code, o]) => [code, { unit_amount: o.unit_amount }]));
        return structuredClone(price);
      },
      create: async (params) => {
        calls.create.push(params);
        const price = { id: `price_new_${next++}`, active: true, ...structuredClone(params) };
        byId.set(price.id, price);
        return structuredClone(price);
      },
      list: async ({ product, active }) => ({ data: [...byId.values()].filter((p) => p.product === product && (active === undefined || p.active === active)).map((p) => structuredClone(p)) }),
    },
  };
}

const ENV = Object.fromEntries(LINES.map(([key]) => [key, `price_${key.toLowerCase()}`]));
const price = (key, poundsAmount, extra = {}) => {
  const [, , , interval] = LINES.find(([k]) => k === key);
  return { id: ENV[key], product: `prod_${key.toLowerCase()}`, currency: 'gbp', unit_amount: poundsAmount, recurring: { interval: interval === 'MONTH' ? 'month' : 'year', interval_count: 1 }, active: true, metadata: {}, ...extra };
};
const right = (key) => {
  const [, table, line, interval] = LINES.find(([k]) => k === key);
  return price(key, PRICES.GBP[table][line][interval]);
};
const quiet = () => {
  const lines = [];
  return { log: (line) => lines.push(line), lines };
};

describe('the prices it asks Stripe for', () => {
  it('gives every currency but pounds its table amount', () => {
    expect(currencyOptions('plans', 'REGULAR', 'MONTH')).toEqual({
      usd: { unit_amount: PRICES.USD.plans.REGULAR.MONTH },
      eur: { unit_amount: PRICES.EUR.plans.REGULAR.MONTH },
      cad: { unit_amount: PRICES.CAD.plans.REGULAR.MONTH },
      aud: { unit_amount: PRICES.AUD.plans.REGULAR.MONTH },
    });
    expect(currencyOptions('plans', 'REGULAR', 'MONTH', { tax_behavior: 'inclusive' }).usd).toEqual({ unit_amount: PRICES.USD.plans.REGULAR.MONTH, tax_behavior: 'inclusive' });
  });

  it('makes a new price on the same product, monthly or yearly as its line, noting the one it replaces', () => {
    const old = price('STRIPE_PRICE_PREMIUM_YEAR', 9900, { tax_behavior: 'exclusive', recurring: { interval: 'month', interval_count: 3 } });
    expect(newPriceParams(old, LINES.find(([k]) => k === 'STRIPE_PRICE_PREMIUM_YEAR'))).toEqual({
      product: 'prod_stripe_price_premium_year',
      currency: 'gbp',
      unit_amount: PRICES.GBP.plans.PREMIUM.YEAR,
      recurring: { interval: 'year', interval_count: 1 },
      currency_options: currencyOptions('plans', 'PREMIUM', 'YEAR', { tax_behavior: 'exclusive' }),
      nickname: 'First Class, yearly',
      metadata: { replaces: old.id },
      tax_behavior: 'exclusive',
    });
    const founding = newPriceParams({ ...price('STRIPE_PRICE_REGULAR_FOUNDING_MONTH', 399), product: { id: 'prod_x' } }, LINES.find(([k]) => k === 'STRIPE_PRICE_REGULAR_FOUNDING_MONTH'));
    expect(founding).toMatchObject({ product: 'prod_x', unit_amount: PRICES.GBP.founding.REGULAR.MONTH, nickname: 'Business, founding members, monthly' });
  });
});

describe('stripeCurrencies', () => {
  it('adds the other currencies to a price at its pounds amount, and leaves one already right', async () => {
    const stripe = fakeStripe([right('STRIPE_PRICE_EXTRA_MAP_MONTH'), { ...right('STRIPE_PRICE_EXTRA_MAP_YEAR'), currency_options: Object.fromEntries(Object.entries(currencyOptions('extraMap', 'standard', 'YEAR'))) }]);
    const env = { STRIPE_PRICE_EXTRA_MAP_MONTH: ENV.STRIPE_PRICE_EXTRA_MAP_MONTH, STRIPE_PRICE_EXTRA_MAP_YEAR: ENV.STRIPE_PRICE_EXTRA_MAP_YEAR };
    const out = quiet();
    expect(await stripeCurrencies(stripe, env, out)).toEqual({ changed: 1, problems: 0, created: [] });
    expect(stripe.calls.update).toEqual([[ENV.STRIPE_PRICE_EXTRA_MAP_MONTH, { currency_options: currencyOptions('extraMap', 'standard', 'MONTH') }]]);
    expect(out.lines).toContain('STRIPE_PRICE_EXTRA_MAP_YEAR: every currency already right');
    expect(out.lines).toContain('STRIPE_PRICE_REGULAR_MONTH: not set, skipped');
  });

  it('only says what it would do with --check', async () => {
    const stripe = fakeStripe([right('STRIPE_PRICE_EXTRA_MAP_MONTH')]);
    const out = quiet();
    expect(await stripeCurrencies(stripe, { STRIPE_PRICE_EXTRA_MAP_MONTH: ENV.STRIPE_PRICE_EXTRA_MAP_MONTH }, { check: true, ...out })).toEqual({ changed: 0, problems: 0, created: [] });
    expect(stripe.calls.update).toEqual([]);
    expect(out.lines.some((line) => line.startsWith('STRIPE_PRICE_EXTRA_MAP_MONTH (') && line.includes('add 4.99 USD'))).toBe(true);
  });

  it('leaves a price at an old amount alone, and says so, without --create', async () => {
    const stripe = fakeStripe([price('STRIPE_PRICE_REGULAR_MONTH', 499)]);
    const out = quiet();
    expect(await stripeCurrencies(stripe, { STRIPE_PRICE_REGULAR_MONTH: ENV.STRIPE_PRICE_REGULAR_MONTH }, out)).toEqual({ changed: 0, problems: 1, created: [] });
    expect(stripe.calls.update).toEqual([]);
    expect(stripe.calls.create).toEqual([]);
    expect(out.lines[0]).toBe(`STRIPE_PRICE_REGULAR_MONTH (${ENV.STRIPE_PRICE_REGULAR_MONTH}): is 4.99 GBP, should be 5.99 GBP: not changed. Make a new price at the right amount and set its id (--create makes it).`);
  });

  it('says what it would make with --create --check, and makes nothing', async () => {
    const stripe = fakeStripe([price('STRIPE_PRICE_PREMIUM_MONTH', 999)]);
    const out = quiet();
    expect(await stripeCurrencies(stripe, { STRIPE_PRICE_PREMIUM_MONTH: ENV.STRIPE_PRICE_PREMIUM_MONTH }, { check: true, create: true, ...out })).toEqual({ changed: 0, problems: 1, created: [] });
    expect(stripe.calls.create).toEqual([]);
    expect(out.lines).toContain(`STRIPE_PRICE_PREMIUM_MONTH (${ENV.STRIPE_PRICE_PREMIUM_MONTH}): is 9.99 GBP, should be 7.99 GBP: would make a new monthly price, 7.99 GBP, 9.99 USD, 8.99 EUR, 13.99 CAD, 15.99 AUD`);
  });

  it('makes a new price with --create, prints its id to set, and finds it again on a second run', async () => {
    const stripe = fakeStripe([price('STRIPE_PRICE_REGULAR_MONTH', 499), price('STRIPE_PRICE_REGULAR_YEAR', 4900), right('STRIPE_PRICE_EXTRA_MAP_MONTH')]);
    const env = { STRIPE_PRICE_REGULAR_MONTH: ENV.STRIPE_PRICE_REGULAR_MONTH, STRIPE_PRICE_REGULAR_YEAR: ENV.STRIPE_PRICE_REGULAR_YEAR, STRIPE_PRICE_EXTRA_MAP_MONTH: ENV.STRIPE_PRICE_EXTRA_MAP_MONTH };
    const out = quiet();
    const first = await stripeCurrencies(stripe, env, { create: true, ...out });
    expect(first).toEqual({
      changed: 1,
      problems: 0,
      created: [
        { key: 'STRIPE_PRICE_REGULAR_MONTH', id: 'price_new_1', found: false },
        { key: 'STRIPE_PRICE_REGULAR_YEAR', id: 'price_new_2', found: false },
      ],
    });
    expect(stripe.calls.create[0]).toEqual(newPriceParams(price('STRIPE_PRICE_REGULAR_MONTH', 499), LINES[0]));
    expect(stripe.calls.create[1]).toMatchObject({ unit_amount: 4799, recurring: { interval: 'year', interval_count: 1 }, metadata: { replaces: ENV.STRIPE_PRICE_REGULAR_YEAR } });
    // The old prices are left as they are
    expect(stripe.byId.get(ENV.STRIPE_PRICE_REGULAR_MONTH)).toMatchObject({ unit_amount: 499, active: true });
    expect(out.lines).toContain('STRIPE_PRICE_REGULAR_MONTH=price_new_1');
    expect(out.lines).toContain('STRIPE_PRICE_REGULAR_YEAR=price_new_2');

    // Run again before the ids are changed: the new prices are found, none made twice
    const again = quiet();
    const second = await stripeCurrencies(stripe, env, { create: true, ...again });
    expect(second.created).toEqual([
      { key: 'STRIPE_PRICE_REGULAR_MONTH', id: 'price_new_1', found: true },
      { key: 'STRIPE_PRICE_REGULAR_YEAR', id: 'price_new_2', found: true },
    ]);
    expect(stripe.calls.create).toHaveLength(2);
    expect(again.lines).toContain('STRIPE_PRICE_REGULAR_MONTH=price_new_1');

    // Once the ids are set, the new prices are already right
    const set = quiet();
    expect(await stripeCurrencies(stripe, { STRIPE_PRICE_REGULAR_MONTH: 'price_new_1', STRIPE_PRICE_REGULAR_YEAR: 'price_new_2' }, set)).toEqual({ changed: 0, problems: 0, created: [] });
    expect(set.lines).toContain('STRIPE_PRICE_REGULAR_MONTH: every currency already right');
  });

  it('never takes another price on the product for one it made', async () => {
    const other = { ...right('STRIPE_PRICE_REGULAR_MONTH'), id: 'price_someone_elses', metadata: {} };
    const stripe = fakeStripe([price('STRIPE_PRICE_REGULAR_MONTH', 499), other]);
    const out = quiet();
    const { created } = await stripeCurrencies(stripe, { STRIPE_PRICE_REGULAR_MONTH: ENV.STRIPE_PRICE_REGULAR_MONTH }, { create: true, ...out });
    expect(created).toEqual([{ key: 'STRIPE_PRICE_REGULAR_MONTH', id: 'price_new_1', found: false }]);
  });
});
