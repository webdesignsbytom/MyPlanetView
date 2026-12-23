// Printful's API (docs/API.md "The print shop"; ported from MementoAstra's client, 11 Dec 2026):
// the catalogue's prices and print file sizes, a quote for an order, creating, finding,
// confirming and cancelling orders. The integration tests replace this module with an
// in-memory Printful (tests/integration/setup.js).
//
// Printful allows 120 calls a minute a store and answers 429 with Retry-After once past it:
// a GET waits what it asks (up to 5 s, twice) and tries again; nothing else is ever retried,
// as a retried POST could make a second order.
import { printfulConfig } from './printfulConfig.js';

const V1 = 'https://api.printful.com';
const V2 = 'https://api.printful.com/v2';
const TIMEOUT_MS = 15_000;
const RETRY_AFTER_CAP_MS = 5000;
const MAX_429_RETRIES = 2;

export class PrintfulError extends Error {
  constructor(message, status, body = null) {
    super(message);
    this.name = 'PrintfulError';
    this.status = status;
    this.body = body;
  }
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// Retry-After in ms: Printful sends seconds; none at all means one short wait (a missing header
// is null, which Number() reads as 0: asked again at once, until audit 3, 23 Dec 2026)
const retryAfterMs = (header) => {
  if (header == null || String(header).trim() === '') return 1000;
  const seconds = Number(header);
  return Number.isFinite(seconds) && seconds >= 0 ? Math.round(seconds * 1000) : 1000;
};

// Printful's own words for a refusal (an address it can't post to, a file it can't fetch)
const messageOf = (parsed, status) =>
  (typeof parsed?.error?.message === 'string' && parsed.error.message) ||
  (typeof parsed?.result === 'string' && parsed.result) ||
  (typeof parsed?.error === 'string' && parsed.error) ||
  `Printful answered ${status}`;

async function call(base, path, { method = 'GET', body } = {}) {
  const { apiKey, storeId, debug } = printfulConfig();
  if (!apiKey || !storeId) throw new PrintfulError('Printful isn’t set up', 503);
  for (let attempt = 0; ; attempt += 1) {
    const res = await fetch(`${base}${path}`, {
      method,
      signal: AbortSignal.timeout(TIMEOUT_MS),
      headers: {
        Authorization: `Bearer ${apiKey}`,
        'X-PF-Store-Id': String(storeId),
        ...(body ? { 'Content-Type': 'application/json' } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
    if (debug) console.info(`[printful] ${method} ${path.split('?')[0]} ${res.status}`);
    if (res.status === 429 && method === 'GET' && attempt < MAX_429_RETRIES) {
      const wait = retryAfterMs(res.headers.get('retry-after'));
      if (wait <= RETRY_AFTER_CAP_MS) {
        await sleep(wait);
        continue;
      }
    }
    const text = await res.text();
    let parsed = null;
    try {
      parsed = JSON.parse(text);
    } catch {
      parsed = text;
    }
    if (!res.ok) throw new PrintfulError(messageOf(parsed, res.status), res.status, parsed);
    return parsed;
  }
}

/**
 * Each variant's cost in the store's currency, in pence (v2's catalogue prices).
 * -> Map variantId → pence (a variant it gave no price for left out)
 */
export async function getVariantCosts(productId, currency) {
  const data = await call(V2, `/catalog-products/${encodeURIComponent(productId)}/prices?currency=${encodeURIComponent(currency.toUpperCase())}`);
  const variants = Array.isArray(data?.data?.variants) ? data.data.variants : [];
  const costs = new Map();
  for (const variant of variants) {
    const technique = Array.isArray(variant?.techniques) ? variant.techniques[0] : null;
    const price = Number(technique?.discounted_price ?? technique?.price ?? variant?.price);
    if (Number.isSafeInteger(variant?.id) && Number.isFinite(price) && price > 0) costs.set(variant.id, Math.round(price * 100));
  }
  return costs;
}

/**
 * Each variant's print file: its size in pixels and dpi (v1's mockup generator printfiles,
 * the `default` placement). -> Map variantId → { width, height, dpi }
 */
export async function getPrintFiles(productId) {
  const data = await call(V1, `/mockup-generator/printfiles/${encodeURIComponent(productId)}`);
  const result = data?.result ?? {};
  const byId = new Map((Array.isArray(result.printfiles) ? result.printfiles : []).map((file) => [file.printfile_id, file]));
  const files = new Map();
  for (const entry of Array.isArray(result.variant_printfiles) ? result.variant_printfiles : []) {
    const file = byId.get(entry?.placements?.default);
    if (Number.isSafeInteger(entry?.variant_id) && Number.isSafeInteger(file?.width) && Number.isSafeInteger(file?.height)) {
      files.set(entry.variant_id, { width: file.width, height: file.height, dpi: Number.isSafeInteger(file.dpi) ? file.dpi : 300 });
    }
  }
  return files;
}

/** Printful's quote for an order (utils/shop.js printfulEstimateBody). -> its `costs` */
export async function estimateOrderCosts(body) {
  const data = await call(V1, '/orders/estimate-costs', { method: 'POST', body });
  return data?.result?.costs ?? null;
}

/** An order by our id (Printful's external id), or null when it has none. -> `{ id, status }` */
export async function findOrder(externalId) {
  try {
    const data = await call(V1, `/orders/@${encodeURIComponent(externalId)}`);
    const order = data?.result;
    return order ? { id: String(order.id), status: order.status } : null;
  } catch (error) {
    if (error instanceof PrintfulError && error.status === 404) return null;
    throw error;
  }
}

/**
 * A new order, confirmed for printing (utils/shop.js printfulOrderBody). `confirm` is a query
 * parameter, never a body field: in the body Printful ignores it and keeps a draft nobody
 * prints (MementoAstra's first order, 18 Aug 2026). A draft back is an error too: Printful
 * leaves one when it can't charge the store's wallet or card. With `confirm: false` (a test
 * payment, printfulConfig.js shopTestOrders) it's left a draft on purpose. -> `{ id, status }`
 */
export async function createOrder(body, { confirm = true } = {}) {
  const data = await call(V1, confirm ? '/orders?confirm=1' : '/orders', { method: 'POST', body });
  const order = data?.result;
  if (!order?.id) throw new PrintfulError('Printful made no order', 502, data);
  if (confirm && order.status === 'draft') {
    throw new PrintfulError(`Printful kept order ${order.id} as a draft, so it won’t be printed: check the store’s billing (its wallet or card)`, 402, data);
  }
  return { id: String(order.id), status: order.status };
}

/** Confirm a draft left from an earlier try. -> `{ id, status }` */
export async function confirmOrder(printfulOrderId) {
  const data = await call(V1, `/orders/${encodeURIComponent(printfulOrderId)}/confirm`, { method: 'POST' });
  const order = data?.result;
  if (order?.status === 'draft') throw new PrintfulError(`Printful kept order ${printfulOrderId} as a draft: check the store’s billing`, 402, data);
  return { id: String(order?.id ?? printfulOrderId), status: order?.status ?? null };
}

/** Stop an order before it's printed (only while it's pending; throws once it's in production) */
export async function cancelOrder(printfulOrderId) {
  const data = await call(V1, `/orders/${encodeURIComponent(printfulOrderId)}`, { method: 'DELETE' });
  return { id: String(printfulOrderId), status: data?.result?.status ?? 'canceled' };
}
