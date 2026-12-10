// The print shop's Printful settings (docs/API.md "The print shop"), read when used so tests can
// set them. PRINTFUL_API_KEY is the store's private token (scopes: orders, files, webhooks);
// PRINTFUL_STORE_ID the store; PRINTFUL_WEBHOOK_TOKEN a random string of our own, the
// `?token=` on the webhook address (Printful's v1 webhooks carry no signature);
// SHOP_BASE_CURRENCY the store's currency (GBP: Printful's quotes must be in it).
// STORE_DEBUG=true logs each Printful call's path and status. Without the key and the store,
// or with payments off, ordering answers 503 "The shop isn't open yet."
import { paymentsEnabled } from '../billing/stripe.js';
import { SHOP_CURRENCY } from '../../utils/shop.js';

export const printfulConfig = () => ({
  apiKey: process.env.PRINTFUL_API_KEY || '',
  storeId: process.env.PRINTFUL_STORE_ID || '',
  webhookToken: process.env.PRINTFUL_WEBHOOK_TOKEN || '',
  currency: (process.env.SHOP_BASE_CURRENCY || SHOP_CURRENCY).toLowerCase(),
  debug: process.env.STORE_DEBUG === 'true',
});

export const printfulEnabled = () => {
  const c = printfulConfig();
  return Boolean(c.apiKey && c.storeId);
};

/** Ordering works: Printful to print it, Stripe to take the money, in the shop's currency */
export const shopOpen = () => printfulEnabled() && paymentsEnabled() && printfulConfig().currency === SHOP_CURRENCY;

export const SHOP_NOT_OPEN = 'The shop isn’t open yet.';
