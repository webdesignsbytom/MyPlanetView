// The print shop (docs/API.md "The print shop", HISTORY.md job 20): the prices, the checks on what
// a buyer sends, and what Printful is sent. Pure, so tested on its own (tests/shop.test.js).
//
// The prices (11 Dec 2026, the user's decision: "prices are 35% profit", after Printful and
// Stripe): an item's price leaves us 35% of it once Printful's cost (with any VAT or tax it
// charges on the order) and Stripe's fee are paid, rounded up to .99; postage is Printful's own
// rate with Stripe's fee on it, charged on top. Stripe's fee is taken at its worst (an
// international card: 3.25% and 20p), so the share is never under 35%.
import { sanitizeText } from './sanitize.js';
import { isUuid } from './travelValidation.js';
import { shopProductFor, shopVariantFor } from './constants/shopProducts.js';
import { SHOP_ADDRESS_LIMITS, isPostalCountry, isStateOf, needsState } from './shopAddresses.js';
import { MINUTE_MS } from './time.js';
import { MB } from './sizes.js';

export const SHOP_PROFIT_SHARE = 0.35;
export const STRIPE_FEE = Object.freeze({ share: 0.0325, fixedPence: 20 });
// The product pages' prices are for a UK buyer, so carry the UK's VAT (the quote is exact)
export const DISPLAY_VAT_SHARE = 0.2;
// What we charge in (lower-case, as Stripe writes it); Printful's quotes must be in it too
export const SHOP_CURRENCY = 'gbp';

// One thing an order, up to this many of it (CHECK shop_order_amounts)
export const SHOP_QUANTITY_MAX = 50;

// The picture Printful prints, made in the browser (JPEG or PNG) and uploaded to the private
// bucket before the price is asked; an order takes it within the window (the orphan clean-up
// takes unused ones after a day)
export const PRINT_FILE_TYPES = Object.freeze(['image/jpeg', 'image/png']);
export const PRINT_FILE_MAX_BYTES = 60 * MB;
export const PRINT_FILE_SAVE_WINDOW_MINUTES = 6 * 60;
// A guard against a runaway script: print files uploaded and not ordered, per person per day
export const PRINT_FILE_UNSAVED_LIMIT = 20;

// An order never paid goes after two days (Stripe's Checkout lasts at most one); a finished
// one keeps its address, gift note and print file for the claims window, then they go
export const SHOP_DRAFT_DAYS = 2;
export const SHOP_CLAIMS_DAYS = 60;
// Sending a paid order to Printful: the daily retry gives up after this many tries (an admin
// can still send it), and one try holds the order this long
export const SHOP_SEND_TRIES = 5;
export const SHOP_SEND_LOCK_MS = 2 * MINUTE_MS;

// What Printful's gift note may hold
export const GIFT_SUBJECT = 'A gift for you';

export const SHOP_STATUSES = Object.freeze(['DRAFT', 'PAID', 'SENT', 'SHIPPED', 'FAILED', 'CANCELLED', 'REFUNDED']);
// The statuses after which nothing more happens to an order (the claims window runs from then)
export const FINISHED_STATUSES = Object.freeze(['SHIPPED', 'FAILED', 'CANCELLED', 'REFUNDED']);

/** Up to the next price ending in .99 (999 stays 999, 1000 becomes 1099) */
export const tidyPrice = (pence) => Math.ceil((pence + 1) / 100) * 100 - 1;

/** Printful's money ("12.50" or 12.5) in pence, or NaN */
export function toPence(amount) {
  if (amount === null || amount === undefined || amount === '') return 0;
  const n = Number(amount);
  return Number.isFinite(n) ? Math.round(n * 100) : Number.NaN;
}

/** An item's price from what Printful charges for one */
export const itemPricePence = (costPence) =>
  tidyPrice(Math.ceil((costPence + STRIPE_FEE.fixedPence) / (1 - SHOP_PROFIT_SHARE - STRIPE_FEE.share)));

/** Postage: Printful's rate and Stripe's share of it */
export const postagePence = (shippingPence) => (shippingPence > 0 ? Math.ceil(shippingPence / (1 - STRIPE_FEE.share)) : 0);

/** The product pages' price for one (a UK buyer's, before postage) */
export const displayPricePence = (costPence) => itemPricePence(Math.ceil(costPence * (1 + DISPLAY_VAT_SHARE)));

/** What's left of a paid order once Stripe (at its worst) and Printful are paid */
export const shopProfitPence = ({ totalPence, costPence }) =>
  totalPence - Math.ceil(totalPence * STRIPE_FEE.share) - STRIPE_FEE.fixedPence - costPence;

/**
 * The buyer's prices from Printful's quote for their order (`POST /orders/estimate-costs`'s
 * `costs`): its VAT or tax is shared between the items and the postage as they cost.
 * -> `{ ok: true, value: { unitPence, itemsPence, postagePence, totalPence, costPence } }`, or
 * `{ ok: false, error }` (an EVENT_MESSAGES key)
 */
export function quoteFromCosts(costs, quantity) {
  if (!costs || typeof costs !== 'object') return { ok: false, error: 'shopQuoteFailed' };
  if (String(costs.currency ?? '').toLowerCase() !== SHOP_CURRENCY) return { ok: false, error: 'shopCurrency' };
  if (!Number.isSafeInteger(quantity) || quantity < 1) return { ok: false, error: 'shopQuoteFailed' };

  const p = (field) => toPence(costs[field]);
  const items = p('subtotal') - p('discount') + p('digitization') + p('additional_fee') + p('fulfillment_fee');
  const shipping = p('shipping') + p('retail_delivery_fee');
  const taxes = p('tax') + p('vat');
  const parts = [items, shipping, taxes];
  if (parts.some((n) => Number.isNaN(n) || n < 0) || items <= 0) return { ok: false, error: 'shopQuoteFailed' };

  const total = toPence(costs.total);
  const costPence = Number.isNaN(total) || total <= 0 ? items + shipping + taxes : Math.max(total, items + shipping + taxes);
  const taxOnItems = items + shipping > 0 ? Math.round((taxes * items) / (items + shipping)) : taxes;
  const unitPence = itemPricePence(Math.ceil((items + taxOnItems) / quantity));
  const postage = postagePence(shipping + taxes - taxOnItems);
  const itemsPence = unitPence * quantity;
  return {
    ok: true,
    value: { unitPence, itemsPence, postagePence: postage, totalPence: itemsPence + postage, costPence },
  };
}

// One line of an address: cleaned, cut, or null when empty
const line = (value, max) => (typeof value === 'string' ? sanitizeText(value.replace(/\s+/g, ' '), { maxLength: max }) : null);

/**
 * Who it goes to: `{ name, address1, address2?, city, countryCode, stateCode?, zip?, phone? }`.
 * A state only where Printful asks for one (the US, Canada, Australia), by its code.
 * -> `{ ok: true, value }`, or `{ ok: false, error: 'shopAddressInvalid', field }`
 */
export function parseRecipient(body) {
  const input = body && typeof body === 'object' && !Array.isArray(body) ? body : {};
  const fail = (field) => ({ ok: false, error: 'shopAddressInvalid', field });
  const tooLong = (field, max) => typeof input[field] === 'string' && input[field].trim().length > max;

  for (const [field, max] of [['name', SHOP_ADDRESS_LIMITS.name], ['address1', SHOP_ADDRESS_LIMITS.address], ['address2', SHOP_ADDRESS_LIMITS.address], ['city', SHOP_ADDRESS_LIMITS.city], ['zip', SHOP_ADDRESS_LIMITS.zip], ['phone', SHOP_ADDRESS_LIMITS.phone]]) {
    if (input[field] !== undefined && input[field] !== null && typeof input[field] !== 'string') return fail(field);
    if (tooLong(field, max)) return fail(field);
  }
  const name = line(input.name, SHOP_ADDRESS_LIMITS.name);
  if (!name) return fail('name');
  const address1 = line(input.address1, SHOP_ADDRESS_LIMITS.address);
  if (!address1) return fail('address1');
  const city = line(input.city, SHOP_ADDRESS_LIMITS.city);
  if (!city) return fail('city');

  const countryCode = typeof input.countryCode === 'string' ? input.countryCode.trim().toUpperCase() : '';
  if (!isPostalCountry(countryCode)) return fail('countryCode');
  let stateCode = null;
  if (needsState(countryCode)) {
    stateCode = typeof input.stateCode === 'string' ? input.stateCode.trim().toUpperCase() : '';
    if (!isStateOf(countryCode, stateCode)) return fail('stateCode');
  }

  const zip = line(input.zip, SHOP_ADDRESS_LIMITS.zip);
  if (zip && !/^[\p{L}\p{N} -]+$/u.test(zip)) return fail('zip');
  const phone = line(input.phone, SHOP_ADDRESS_LIMITS.phone);
  if (phone && !/^[0-9+() -]+$/.test(phone)) return fail('phone');

  return {
    ok: true,
    value: { name, address1, address2: line(input.address2, SHOP_ADDRESS_LIMITS.address), city, countryCode, stateCode, zip, phone },
  };
}

/** A gift note: line breaks kept, up to 200 characters. -> the note, '' for none, or null when too long */
export function giftNoteFrom(value) {
  if (value === undefined || value === null) return '';
  if (typeof value !== 'string' || value.length > SHOP_ADDRESS_LIMITS.giftNote) return null;
  const tidy = value.replace(/\r\n?/g, '\n').replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n');
  return sanitizeText(tidy, { maxLength: SHOP_ADDRESS_LIMITS.giftNote }) || '';
}

/**
 * An order as asked for: `{ productKey, variantId, quantity, layout?, printFileKey, recipient,
 * giftNote? }` (the quote takes the same, its gift note ignored).
 * -> `{ ok: true, value: { product, variant, quantity, layout, printFileKey, recipient, giftNote } }`,
 * or `{ ok: false, error, field? }`
 */
export function parseShopOrderInput(body) {
  const input = body && typeof body === 'object' && !Array.isArray(body) ? body : {};
  const product = typeof input.productKey === 'string' ? shopProductFor(input.productKey) : null;
  if (!product) return { ok: false, error: 'shopProductInvalid' };
  const variant = Number.isSafeInteger(input.variantId) ? shopVariantFor(product, input.variantId) : null;
  if (!variant) return { ok: false, error: 'shopVariantInvalid' };
  const quantity = input.quantity === undefined ? 1 : input.quantity;
  if (!Number.isSafeInteger(quantity) || quantity < 1 || quantity > SHOP_QUANTITY_MAX) return { ok: false, error: 'shopQuantityInvalid' };

  let layout = null;
  if (product.layouts) {
    if (!product.layouts.includes(input.layout)) return { ok: false, error: 'shopLayoutInvalid' };
    layout = input.layout;
  } else if (input.layout !== undefined && input.layout !== null) {
    return { ok: false, error: 'shopLayoutInvalid' };
  }

  if (typeof input.printFileKey !== 'string' || !input.printFileKey || input.printFileKey.length > 300) {
    return { ok: false, error: 'shopPrintFileInvalid' };
  }
  const recipient = parseRecipient(input.recipient);
  if (!recipient.ok) return recipient;
  const giftNote = giftNoteFrom(input.giftNote);
  if (giftNote === null) return { ok: false, error: 'shopGiftNoteTooLong' };

  return {
    ok: true,
    value: { product, variant, quantity, layout, printFileKey: input.printFileKey, recipient: recipient.value, giftNote: giftNote || null },
  };
}

/** A print file about to be uploaded. -> null when fine, else an EVENT_MESSAGES key */
export function checkPrintFile({ contentType, bytes }) {
  if (!PRINT_FILE_TYPES.includes(contentType)) return 'shopPrintFileType';
  if (!Number.isSafeInteger(bytes) || bytes <= 0) return 'shopPrintFileInvalid';
  if (bytes > PRINT_FILE_MAX_BYTES) return 'shopPrintFileTooLarge';
  return null;
}

/** The address as Printful takes it */
export function printfulRecipient(recipient) {
  const out = {
    name: recipient.name,
    address1: recipient.address1,
    address2: recipient.address2 || undefined,
    city: recipient.city,
    state_code: recipient.stateCode || undefined,
    country_code: recipient.countryCode,
    zip: recipient.zip || undefined,
    phone: recipient.phone || undefined,
  };
  return Object.fromEntries(Object.entries(out).filter(([, value]) => value !== undefined));
}

const money = (pence) => (pence / 100).toFixed(2);

/** The one line Printful prints: its variant, how many, and the picture */
const printfulItem = ({ variantId, quantity, fileUrl, unitPence }) => ({
  variant_id: variantId,
  quantity,
  files: [{ type: 'default', url: fileUrl }],
  ...(unitPence ? { retail_price: money(unitPence) } : {}),
});

/** Printful's quote for an order (`POST /orders/estimate-costs`) */
export const printfulEstimateBody = ({ recipient, variantId, quantity, fileUrl }) => ({
  recipient: printfulRecipient(recipient),
  items: [printfulItem({ variantId, quantity, fileUrl })],
});

/**
 * The order Printful prints and posts (`POST /orders?confirm=1`): our id as its external id,
 * what the buyer paid as its retail costs (customs and the packing slip), and the gift note.
 */
export function printfulOrderBody(order, { fileUrl }) {
  return {
    external_id: order.id,
    shipping: 'STANDARD',
    recipient: printfulRecipient(order.recipient),
    items: [printfulItem({ variantId: order.variantId, quantity: order.quantity, fileUrl, unitPence: order.unitPence })],
    retail_costs: {
      currency: order.currency.toUpperCase(),
      subtotal: money(order.itemsPence),
      shipping: money(order.postagePence),
      total: money(order.totalPence),
    },
    ...(order.giftNote ? { gift: { subject: GIFT_SUBJECT, message: order.giftNote } } : {}),
  };
}

// A word or two from Printful, cleaned (a carrier, a tracking number, a reason)
const word = (value, max = 200) => (typeof value === 'string' || typeof value === 'number' ? sanitizeText(String(value), { maxLength: max }) : null);
const httpsUrl = (value) => {
  if (typeof value !== 'string' || value.length > 2000) return null;
  try {
    const url = new URL(value);
    return url.protocol === 'https:' ? url.toString() : null;
  } catch {
    return null;
  }
};

/**
 * A Printful webhook's news (v1: `{ type, data: { order, shipment, reason } }`).
 * -> `{ type, orderId (ours), printfulOrderId, shipment, reason }`, or null when it names none of ours
 */
export function parsePrintfulEvent(body) {
  if (!body || typeof body !== 'object' || typeof body.type !== 'string') return null;
  const data = body.data && typeof body.data === 'object' ? body.data : {};
  const order = data.order && typeof data.order === 'object' ? data.order : {};
  const orderId = isUuid(order.external_id) ? order.external_id : null;
  if (!orderId) return null;
  const shipment = data.shipment && typeof data.shipment === 'object' ? data.shipment : null;
  return {
    type: body.type,
    orderId,
    printfulOrderId: word(order.id, 40),
    printfulStatus: word(order.status, 40),
    shipment: shipment
      ? {
          trackingNumber: word(shipment.tracking_number, 100),
          trackingUrl: httpsUrl(shipment.tracking_url),
          carrier: word(shipment.carrier, 60),
        }
      : null,
    reason: word(data.reason, 500),
  };
}

/**
 * What the buyer is told when Printful refuses a quote (an address it can't post to, a file it
 * can't print): its own words, cleaned, as a sentence; without any, `fallback`.
 */
export function printerRefusedMessage(said, fallback) {
  const words = typeof said === 'string' ? sanitizeText(said.replace(/\s+/g, ' '), { maxLength: 200 }) : null;
  if (!words) return fallback;
  return `The printer couldn't take that order: ${/[.!?]$/.test(words) ? words : `${words}.`}`;
}

/** A buyer's own short name for an order: SO and the first eight of its id */
export const shopReference = (id) => `SO-${String(id).replace(/-/g, '').slice(0, 8).toUpperCase()}`;

/** The product and size an order is for, in words ("Framed poster, 30 × 40 cm, oak frame") */
export function orderItemName({ productKey, variantId, layout }) {
  const product = shopProductFor(productKey);
  const variant = shopVariantFor(product, variantId);
  if (!product || !variant) return 'A print';
  const parts = [product.name, variant.size];
  if (variant.frame) parts.push(`${variant.frame} frame`);
  if (layout === 'twice') parts.push('picture on both sides');
  if (layout === 'wrap') parts.push('picture all the way round');
  return parts.join(', ');
}

/**
 * An order as its buyer sees it (never Printful's cost, ids or errors). A draft paid by a bank
 * debit, its money still on its way, is PENDING (docs/API.md "Late payments").
 */
export const shopOrderView = (row) => ({
  id: row.id,
  reference: shopReference(row.id),
  status: row.status === 'DRAFT' && row.paymentPendingAt ? 'PENDING' : row.status,
  productKey: row.productKey,
  variantId: row.variantId,
  name: orderItemName(row),
  quantity: row.quantity,
  layout: row.layout,
  recipient: row.recipient ?? null,
  giftNote: row.giftNote ?? null,
  currency: row.currency,
  unitPence: row.unitPence,
  itemsPence: row.itemsPence,
  postagePence: row.postagePence,
  totalPence: row.totalPence,
  trackingNumber: row.trackingNumber ?? null,
  trackingUrl: row.trackingUrl ?? null,
  carrier: row.carrier ?? null,
  createdAt: row.createdAt,
  paidAt: row.paidAt ?? null,
  sentAt: row.sentAt ?? null,
  shippedAt: row.shippedAt ?? null,
  refundedAt: row.refundedAt ?? null,
});

/** An order on the admins' page: the buyer's view and what went on behind it */
export const shopOrderAdminView = (row) => ({
  ...shopOrderView(row),
  buyer: row.user ? { id: row.user.id, name: row.user.name, email: row.user.email } : null,
  costPence: row.costPence,
  profitPence: row.paidAt ? shopProfitPence(row) : null,
  printfulOrderId: row.printfulOrderId ?? null,
  printfulStatus: row.printfulStatus ?? null,
  sendAttempts: row.sendAttempts,
  lastError: row.lastError ?? null,
  endedAt: row.endedAt ?? null,
  hasPrintFile: Boolean(row.printFileId),
});

/** An order in "Your data": the buyer's view, without the picture */
export const shopOrderExportItem = (row) => shopOrderView(row);
