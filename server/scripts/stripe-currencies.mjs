// Prices in each visitor's currency (docs/API.md "Prices in your currency"; HISTORY.md job 5): gives
// every Stripe price the site sells (the twelve STRIPE_PRICE_* keys: the plans, the founding
// members' prices and the extra maps) the other currencies as currency options, at the amounts
// in src/utils/constants/plans.js PRICES. Each price's own currency must be pounds, at its pounds
// amount, or nothing is changed: Stripe never changes a price's amount, so a price at an old
// amount needs a new one. `--create` makes it (19 Dec 2026, the user's wish: the test account's
// plan prices were still the ones from before 15 Dec 2026): on the same Stripe product, monthly
// or yearly as before, in pounds and every other currency, and prints its id to set in Vercel
// and the env file. A new price is noted on itself (`metadata.replaces`, the old id), so running
// it again before the ids are changed finds it instead of making another. The old price is left
// as it is, so subscriptions on it carry on. The user runs it, once per Stripe account (test,
// then live):
//   DOTENV_CONFIG_PATH=<env file> npm run stripe:currencies                       (makes the changes)
//   DOTENV_CONFIG_PATH=<env file> npm run stripe:currencies -- --check            (only says what it would do)
//   DOTENV_CONFIG_PATH=<env file> npm run stripe:currencies -- --create           (also makes the new prices)
//   DOTENV_CONFIG_PATH=<env file> npm run stripe:currencies -- --create --check   (says what it would make)
// It needs STRIPE_SECRET_KEY and the STRIPE_PRICE_* keys in the env file.
import { pathToFileURL } from 'node:url';
import { CURRENCIES, PRICES } from '../src/utils/constants/plans.js';

// Each key, and where its amounts are in PRICES
export const LINES = [
  ['STRIPE_PRICE_REGULAR_MONTH', 'plans', 'REGULAR', 'MONTH'],
  ['STRIPE_PRICE_REGULAR_YEAR', 'plans', 'REGULAR', 'YEAR'],
  ['STRIPE_PRICE_PREMIUM_MONTH', 'plans', 'PREMIUM', 'MONTH'],
  ['STRIPE_PRICE_PREMIUM_YEAR', 'plans', 'PREMIUM', 'YEAR'],
  ['STRIPE_PRICE_REGULAR_FOUNDING_MONTH', 'founding', 'REGULAR', 'MONTH'],
  ['STRIPE_PRICE_REGULAR_FOUNDING_YEAR', 'founding', 'REGULAR', 'YEAR'],
  ['STRIPE_PRICE_PREMIUM_FOUNDING_MONTH', 'founding', 'PREMIUM', 'MONTH'],
  ['STRIPE_PRICE_PREMIUM_FOUNDING_YEAR', 'founding', 'PREMIUM', 'YEAR'],
  ['STRIPE_PRICE_EXTRA_MAP_MONTH', 'extraMap', 'standard', 'MONTH'],
  ['STRIPE_PRICE_EXTRA_MAP_YEAR', 'extraMap', 'standard', 'YEAR'],
  ['STRIPE_PRICE_PREMIUM_EXTRA_MAP_MONTH', 'extraMap', 'premium', 'MONTH'],
  ['STRIPE_PRICE_PREMIUM_EXTRA_MAP_YEAR', 'extraMap', 'premium', 'YEAR'],
];

const LINE_NAMES = {
  plans: { REGULAR: 'Business', PREMIUM: 'First Class' },
  founding: { REGULAR: 'Business, founding members', PREMIUM: 'First Class, founding members' },
  extraMap: { standard: 'Extra map on Business', premium: 'Extra map on First Class' },
};

export const money = (amount, currency) => `${(amount / 100).toFixed(2)} ${currency.toUpperCase()}`;

const STRIPE_INTERVALS = { MONTH: 'month', YEAR: 'year' };

/** A price's tax setting to keep on what's made from it: `{ tax_behavior }`, or nothing */
const taxOf = (price) => (price.tax_behavior && price.tax_behavior !== 'unspecified' ? { tax_behavior: price.tax_behavior } : {});

/** Every currency but pounds, at the table's amounts: Stripe's `currency_options` */
export function currencyOptions(table, line, interval, tax = {}) {
  const options = {};
  for (const currency of CURRENCIES.filter((code) => code !== 'GBP')) {
    options[currency.toLowerCase()] = { unit_amount: PRICES[currency][table][line][interval], ...tax };
  }
  return options;
}

/**
 * The new price for a line whose pounds amount is out of date: on the old price's product,
 * monthly or yearly as the line is, in pounds and every other currency, named for the line and
 * noting the price it replaces.
 */
export function newPriceParams(price, [, table, line, interval]) {
  const tax = taxOf(price);
  return {
    product: typeof price.product === 'string' ? price.product : price.product.id,
    currency: 'gbp',
    unit_amount: PRICES.GBP[table][line][interval],
    recurring: { interval: STRIPE_INTERVALS[interval], interval_count: 1 },
    currency_options: currencyOptions(table, line, interval, tax),
    nickname: `${LINE_NAMES[table][line]}, ${interval === 'MONTH' ? 'monthly' : 'yearly'}`,
    metadata: { replaces: price.id },
    ...tax,
  };
}

/** A price made by an earlier run for this one, at the right amount, still active: or null */
async function madeBefore(stripe, price, params) {
  const list = await stripe.prices.list({ product: params.product, active: true, limit: 100, expand: ['data.currency_options'] });
  return (
    list.data.find(
      (other) =>
        other.metadata?.replaces === price.id &&
        other.currency === 'gbp' &&
        other.unit_amount === params.unit_amount &&
        other.recurring?.interval === params.recurring.interval &&
        (other.recurring?.interval_count ?? 1) === 1,
    ) ?? null
  );
}

/** What's missing or wrong in a price's other currencies: `["add 7.99 USD", "6.99 EUR -> 7.49 EUR"]` */
function currencyDifferences(price, table, line, interval) {
  const differences = [];
  for (const currency of CURRENCIES.filter((code) => code !== 'GBP')) {
    const amount = PRICES[currency][table][line][interval];
    const have = price.currency_options?.[currency.toLowerCase()]?.unit_amount;
    if (have !== amount) differences.push(have == null ? `add ${money(amount, currency)}` : `${money(have, currency)} -> ${money(amount, currency)}`);
  }
  return differences;
}

/**
 * Each STRIPE_PRICE_* price in `env` given its other currencies, and with `create` a new price
 * for one at an old amount. Says what it does through `log`.
 * -> `{ changed, problems, created: [{ key, id, found }] }` (`problems`: prices left at an old amount)
 */
export async function stripeCurrencies(stripe, env, { check = false, create = false, log = console.log } = {}) {
  let problems = 0;
  let changed = 0;
  const created = [];
  for (const entry of LINES) {
    const [key, table, line, interval] = entry;
    const id = env[key];
    if (!id) {
      log(`${key}: not set, skipped`);
      continue;
    }
    const price = await stripe.prices.retrieve(id, { expand: ['currency_options'] });
    const pounds = PRICES.GBP[table][line][interval];
    if (price.currency !== 'gbp' || price.unit_amount !== pounds) {
      const is = `is ${money(price.unit_amount ?? 0, price.currency)}, should be ${money(pounds, 'gbp')}`;
      if (!create) {
        log(`${key} (${id}): ${is}: not changed. Make a new price at the right amount and set its id (--create makes it).`);
        problems += 1;
        continue;
      }
      const params = newPriceParams(price, entry);
      const amounts = [money(pounds, 'gbp'), ...Object.entries(params.currency_options).map(([code, o]) => money(o.unit_amount, code))].join(', ');
      const earlier = await madeBefore(stripe, price, params);
      if (earlier) {
        log(`${key} (${id}): ${is}: made already, ${earlier.id}`);
        const differences = currencyDifferences(earlier, table, line, interval);
        if (differences.length) {
          log(`  ${earlier.id}: ${differences.join(', ')}`);
          if (!check) {
            await stripe.prices.update(earlier.id, { currency_options: params.currency_options });
            changed += 1;
          }
        }
        created.push({ key, id: earlier.id, found: true });
        continue;
      }
      if (check) {
        log(`${key} (${id}): ${is}: would make a new ${params.recurring.interval}ly price, ${amounts}`);
        problems += 1;
        continue;
      }
      const made = await stripe.prices.create(params);
      log(`${key} (${id}): ${is}: made ${made.id}, ${amounts}`);
      created.push({ key, id: made.id, found: false });
      continue;
    }
    const differences = currencyDifferences(price, table, line, interval);
    if (!differences.length) {
      log(`${key}: every currency already right`);
      continue;
    }
    log(`${key} (${id}): ${differences.join(', ')}`);
    if (check) continue;
    await stripe.prices.update(id, { currency_options: currencyOptions(table, line, interval, taxOf(price)) });
    changed += 1;
  }

  log(check ? '\nChecked only: nothing changed.' : `\n${changed} price(s) changed.`);
  if (created.length) {
    log('\nSet these new price ids in Vercel (the API project\'s environment variables) and in the env file, then deploy:');
    for (const { key, id } of created) log(`${key}=${id}`);
  }
  if (problems) log(`\n${problems} price(s) ${check && create ? 'would get a new price' : 'need a new price in Stripe first (see above)'}.`);
  return { changed, problems, created };
}

async function main() {
  await import('dotenv/config');
  const { paymentsEnabled, stripeClient } = await import('../src/services/billing/stripe.js');
  if (!paymentsEnabled()) {
    console.error('STRIPE_SECRET_KEY is not set: nothing done.');
    process.exit(1);
  }
  const { problems } = await stripeCurrencies(await stripeClient(), process.env, {
    check: process.argv.includes('--check'),
    create: process.argv.includes('--create'),
  });
  if (problems) process.exitCode = 1;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch((err) => {
    console.error('Setting the Stripe prices failed:', err.message);
    process.exitCode = 1;
  });
}
