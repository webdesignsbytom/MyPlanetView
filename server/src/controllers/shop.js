// The print shop (docs/API.md "The print shop", HISTORY.md job 20; 11 Dec 2026, the user's wish:
// "get the store going on its own pages"): posters, framed posters, canvases, mugs and
// postcards printed with the buyer's own picture and posted by Printful. Anyone browses the
// products; a signed-in member with a verified email orders: the browser makes the print file
// and uploads it, the server asks Printful the price of that order to that address, and a
// one-off Stripe Checkout takes the money (services/shop/orders.js does the rest). Events hold
// ids, products and statuses, never an address, a gift note or a picture.
import { createHash, timingSafeEqual } from 'node:crypto';
import { DOMAINS, EVENT_MESSAGES, sendDataResponse, sendMessageResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createShopEvent } from '../event/travelUtils.js';
import { BadRequestEvent, OtherErrorEvent } from '../event/errorUtils.js';
import { FRONTEND_ORIGINS } from '../utils/config.js';
import { FrontendUrl } from '../utils/constants/siteConstants.js';
import { isUuid } from '../utils/travelValidation.js';
import {
  PRINT_FILE_MAX_BYTES,
  PRINT_FILE_SAVE_WINDOW_MINUTES,
  PRINT_FILE_TYPES,
  PRINT_FILE_UNSAVED_LIMIT,
  SHOP_STATUSES,
  checkPrintFile,
  orderItemName,
  parseShopOrderInput,
  printerRefusedMessage,
  printfulEstimateBody,
  quoteFromCosts,
  shopOrderAdminView,
  shopOrderView,
} from '../utils/shop.js';
import {
  createShopOrderInDB,
  deleteShopDraftInDB,
  findShopOrderById,
  findShopOrderWithFile,
  findShopOrdersForAdmin,
  findShopDraftHoldingFile,
  findShopOrdersOf,
  findShopPrintUpload,
  setShopSessionInDB,
} from '../domain/shop.js';
import { findSubscription } from '../domain/billing.js';
import { stripeClient } from '../services/billing/stripe.js';
import { ensureStripeCustomer } from '../services/billing/customers.js';
import { buildShopPrintKey, deleteStoredObjects, headPrivateObject, presignShopPrintFile, shopPrintFolder, signShopPrintUrl } from '../services/s3/mediaService.js';
import { shopCatalogue } from '../services/shop/catalogue.js';
import { printfulConfig, shopOpen } from '../services/shop/printfulConfig.js';
import { PrintfulError, estimateOrderCosts } from '../services/shop/printfulApi.js';
import { handlePrintfulEvent, refundShopOrder, sendShopOrder, shopOrderUrl } from '../services/shop/orders.js';
import { badRequest, conflict, handler, notFound, reply } from './helpers/travel.js';
import { quoteIn } from '../utils/shopCurrency.js';
import { chooseCurrency } from '../utils/constants/plans.js';
import { accountCurrency, currencyAsked } from '../services/billing/currency.js';
import { shopRate } from '../services/shop/exchangeRates.js';
import { MINUTE_MS } from '../utils/time.js';

const D = DOMAINS.shop;
const siteOrigin = () => FRONTEND_ORIGINS[0] ?? FrontendUrl;

const log = (req, action, id, extra = {}) => logEvent(createShopEvent({ user: req.user, action, id, ...extra }));
const shopClosed = (req, res) => reply(res, new OtherErrorEvent(req.user, D, 503, EVENT_MESSAGES.shopNotOpen, 'shop-closed'));

// The currency a request's prices are in (docs/API.md "Prices in your currency"; HISTORY.md job 5): a
// signed-in account's own (the one it's billed in, which Stripe fixes, else its choice), anyone
// else's by what the page asks for and guesses, else US dollars
const shopCurrencyOf = async (req) =>
  req.user ? (await accountCurrency(req.user.id, currencyAsked(req))).currency : chooseCurrency(currencyAsked(req));

// GET /api/shop/products (anyone; `?currency=&guess=`) -> `{ products, currency, live, open }`: each
// variant's price for one (a UK buyer's, before postage) in the visitor's currency, and its print
// file (services/shop/catalogue.js). A signed-in account's answer is its own, so kept privately
export const getShopProductsHandler = handler(D, 'Get shop products', async (req, res) => {
  const catalogue = await shopCatalogue({ currency: await shopCurrencyOf(req) });
  res.set('Cache-Control', `${req.user ? 'private' : 'public'}, max-age=600`);
  return sendDataResponse(res, 200, catalogue);
});

// POST /api/shop/print-file/presign `{ contentType, bytes }` (verified) -> a PUT into the private
// bucket, signing both
export const presignShopPrintFileHandler = handler(D, 'Presign print file', async (req, res) => {
  if (!shopOpen()) return shopClosed(req, res);
  const { contentType, bytes } = req.body || {};
  const problem = checkPrintFile({ contentType, bytes });
  if (problem === 'shopPrintFileTooLarge') return sendMessageResponse(res, 413, EVENT_MESSAGES[problem]);
  if (problem) return badRequest(req, res, D, EVENT_MESSAGES[problem]);

  const key = buildShopPrintKey({ userId: req.user.id, contentType });
  const { url, expiresIn } = await presignShopPrintFile({ key, contentType, bytes, userId: req.user.id, limit: PRINT_FILE_UNSAVED_LIMIT });
  return sendDataResponse(res, 200, {
    key,
    upload: { url, method: 'PUT', headers: { 'Content-Type': contentType }, bytes, expiresIn },
  });
});

// A print file to make and upload again (too old, or gone): `field: 'printFileKey'` says so, and
// the browser does it by itself (1 Jan 2027, the bug hunt: a page left open kept sending the
// old one)
const makeAgain = (req, res, message) => ({ reply: reply(res, new BadRequestEvent(req.user, D, message), { field: 'printFileKey' }) });

// The print file an order names: the buyer's own upload, fresh, in the bucket as a JPEG or PNG,
// and no paid order's (a draft's may be taken over). -> `{ file }` (`{ mediaId, key, bytes,
// contentType }`), or `{ reply }` sent
async function checkSentPrintFile(req, res, key) {
  const invalid = () => makeAgain(req, res, EVENT_MESSAGES.shopPrintFileInvalid);
  if (!key.startsWith(`${shopPrintFolder(req.user.id)}print-`)) return invalid();
  const item = await findShopPrintUpload(key);
  if (!item || item.resource !== 'shopPrint' || item.ownerId !== req.user.id) return invalid();
  // Paid for (the page come back to after paying): never made again and ordered twice
  if (item.usedAsShopPrintFile && item.usedAsShopPrintFile.status !== 'DRAFT') {
    return { reply: conflict(req, res, D, EVENT_MESSAGES.shopOrderPaidAlready) };
  }
  if (Date.now() - new Date(item.createdAt).getTime() > PRINT_FILE_SAVE_WINDOW_MINUTES * MINUTE_MS) {
    return makeAgain(req, res, EVENT_MESSAGES.shopPrintFileExpired);
  }
  const stored = await headPrivateObject(key);
  if (!stored) return invalid();
  if (stored.bytes > PRINT_FILE_MAX_BYTES || !PRINT_FILE_TYPES.includes(stored.contentType)) {
    await deleteStoredObjects([key]);
    return {
      reply:
        stored.bytes > PRINT_FILE_MAX_BYTES
          ? sendMessageResponse(res, 413, EVENT_MESSAGES.shopPrintFileTooLarge)
          : badRequest(req, res, D, EVENT_MESSAGES.shopPrintFileType),
    };
  }
  return { file: { mediaId: item.id, key, bytes: stored.bytes, contentType: stored.contentType } };
}

// Printful's price for this order to this address. -> `{ quote }` (utils/shop.js quoteFromCosts),
// or `{ reply }` sent: Printful's own words when it can't post there or print the file
async function priceOrder(req, res, order, file) {
  let costs;
  try {
    costs = await estimateOrderCosts(
      printfulEstimateBody({ recipient: order.recipient, variantId: order.variant.id, quantity: order.quantity, fileUrl: await signShopPrintUrl(file.key) }),
    );
  } catch (err) {
    if (err instanceof PrintfulError && err.status >= 400 && err.status < 500 && err.status !== 401 && err.status !== 403 && err.status !== 429) {
      const message = printerRefusedMessage(err.message, EVENT_MESSAGES.shopPrinterRefused);
      return { reply: reply(res, new OtherErrorEvent(req.user, D, 400, message, 'printful-refused')) };
    }
    return { reply: reply(res, new OtherErrorEvent(req.user, D, 502, EVENT_MESSAGES.shopQuoteFailed, `printful-quote: ${err?.message}`)) };
  }
  const quote = quoteFromCosts(costs, order.quantity);
  if (!quote.ok) {
    const status = quote.error === 'shopCurrency' ? 503 : 502;
    return { reply: reply(res, new OtherErrorEvent(req.user, D, status, EVENT_MESSAGES[quote.error], `quote: ${quote.error}`)) };
  }
  // Printful's price is in pounds; the buyer pays in their own currency at the day's rate
  const currency = await shopCurrencyOf(req);
  return { quote: quoteIn(quote.value, currency, await shopRate(currency)) };
}

// Both the quote and Checkout start the same way: the shop open, the order as asked, its file
async function orderFrom(req, res) {
  if (!shopOpen()) return { reply: shopClosed(req, res) };
  const parsed = parseShopOrderInput(req.body);
  if (!parsed.ok) {
    if (parsed.field) return { reply: sendMessageResponse(res, 400, EVENT_MESSAGES[parsed.error], { field: parsed.field }) };
    return { reply: badRequest(req, res, D, EVENT_MESSAGES[parsed.error]) };
  }
  const checked = await checkSentPrintFile(req, res, parsed.value.printFileKey);
  if (checked.reply) return checked;
  const priced = await priceOrder(req, res, parsed.value, checked.file);
  if (priced.reply) return priced;
  return { order: parsed.value, file: checked.file, quote: priced.quote };
}

const quoteView = (quote) => ({
  unitPence: quote.unitPence,
  itemsPence: quote.itemsPence,
  postagePence: quote.postagePence,
  totalPence: quote.totalPence,
  currency: quote.currency,
});

// POST /api/shop/quote (verified) `{ productKey, variantId, quantity, layout?, printFileKey,
// recipient }` -> `{ quote: { unitPence, itemsPence, postagePence, totalPence, currency } }`
export const quoteShopOrderHandler = handler(D, 'Quote shop order', async (req, res) => {
  const made = await orderFrom(req, res);
  if (made.reply) return made.reply;
  return sendDataResponse(res, 200, { quote: quoteView(made.quote) });
});

/**
 * Closes the Checkout of the draft this print file moves from (a Checkout started again takes
 * the file): its page, open for a day, would take the money for an order with nothing to print
 * (31 Dec 2026, the bug hunt). -> `{ paid, sessionId }`: whether that one was paid already,
 * Stripe's notice not here yet, and the Checkout looked at (only its draft gives up the file).
 */
async function closeOlderCheckout(stripe, printFileId) {
  const draft = await findShopDraftHoldingFile(printFileId);
  if (!draft) return { paid: false, sessionId: null };
  const sessionId = draft.stripeSessionId;
  const status = async () => (await stripe.checkout.sessions.retrieve(sessionId)).status;
  const before = await status();
  if (before !== 'open') return { paid: before === 'complete', sessionId };
  try {
    await stripe.checkout.sessions.expire(sessionId);
    return { paid: false, sessionId };
  } catch (err) {
    // Paid in the moment between: Stripe closes only an open one
    if ((await status()) === 'complete') return { paid: true, sessionId };
    throw err;
  }
}

// POST /api/shop/checkout (verified) `{ …the quote's, giftNote? }` -> `{ url, orderId, quote }`:
// priced again (Printful's price today), an older Checkout for the same picture closed (409 if
// it's paid already), the order kept as a draft (409 while another for the same picture is
// opening), then Stripe's Checkout
export const shopCheckoutHandler = handler(D, 'Shop checkout', async (req, res) => {
  const made = await orderFrom(req, res);
  if (made.reply) return made.reply;
  const { order, file, quote } = made;

  const stripe = await stripeClient();
  const older = await closeOlderCheckout(stripe, file.mediaId);
  if (older.paid) return conflict(req, res, D, EVENT_MESSAGES.shopOrderPaidAlready);
  const created = await createShopOrderInDB({
    userId: req.user.id,
    file,
    checkedSessionId: older.sessionId,
    order: {
      productKey: order.product.key,
      variantId: order.variant.id,
      quantity: order.quantity,
      layout: order.layout,
      recipient: order.recipient,
      giftNote: order.giftNote,
      ...quote,
    },
  });
  if (created.refused) return conflict(req, res, D, created.refused === 'paid' ? EVENT_MESSAGES.shopOrderPaidAlready : EVENT_MESSAGES.shopCheckoutBusy);
  const draft = created.order;
  let session;
  try {
    const customer = await ensureStripeCustomer(stripe, req.user, (await findSubscription(req.user.id))?.stripeCustomerId);
    const lineItem = (name, unitAmount, quantity) => ({ quantity, price_data: { currency: quote.currency, unit_amount: unitAmount, product_data: { name } } });
    session = await stripe.checkout.sessions.create({
      mode: 'payment',
      customer,
      client_reference_id: req.user.id,
      line_items: [
        lineItem(orderItemName(draft), quote.unitPence, order.quantity),
        ...(quote.postagePence > 0 ? [lineItem('Postage', quote.postagePence, 1)] : []),
      ],
      // Only ids: the address, the gift note and the picture stay with us
      metadata: { userId: req.user.id, shopOrderId: draft.id },
      payment_intent_data: { metadata: { shopOrderId: draft.id } },
      success_url: `${shopOrderUrl(draft.id)}?paid=1`,
      cancel_url: `${siteOrigin()}/shop/${order.product.key}?cancelled=1`,
    });
  } catch (err) {
    await deleteShopDraftInDB(draft.id).catch(() => {});
    throw err;
  }
  await setShopSessionInDB(draft.id, session.id);
  log(req, 'Checkout Started', draft.id, { detail: `product=${order.product.key} variant=${order.variant.id} quantity=${order.quantity} total=${quote.totalPence}` });
  return sendDataResponse(res, 200, { url: session.url, orderId: draft.id, quote: quoteView(quote) });
});

// GET /api/shop/orders -> `{ orders }`: the caller's paid orders, newest first
export const getMyShopOrdersHandler = handler(D, 'Get shop orders', async (req, res) => {
  const rows = await findShopOrdersOf(req.user.id);
  return sendDataResponse(res, 200, { orders: rows.map(shopOrderView) });
});

// GET /api/shop/orders/:orderId -> `{ order }`: one of the caller's (a draft too: back from
// Checkout before Stripe's webhook has said it's paid). Anyone else's is a 404.
export const getMyShopOrderHandler = handler(D, 'Get shop order', async (req, res) => {
  const row = isUuid(req.params.orderId) ? await findShopOrderById(req.params.orderId) : null;
  if (!row || row.userId !== req.user.id) return notFound(req, res, D, EVENT_MESSAGES.shopOrderNotFound);
  return sendDataResponse(res, 200, { order: shopOrderView(row) });
});

// The webhook's token, compared in constant time
const sameToken = (given, expected) => {
  if (typeof given !== 'string' || !given || !expected) return false;
  const digest = (value) => createHash('sha256').update(value).digest();
  return timingSafeEqual(digest(given), digest(expected));
};

// POST /api/shop/printful-webhook?token= (Printful): an order posted, failed, cancelled or held.
// v1's webhooks carry no signature, so the address holds a secret of ours (PRINTFUL_WEBHOOK_TOKEN).
// A failure answers 500, so Printful sends it again.
export async function printfulWebhookHandler(req, res) {
  const { webhookToken } = printfulConfig();
  if (!sameToken(req.query?.token, webhookToken)) return sendMessageResponse(res, 404, EVENT_MESSAGES.notFound);
  try {
    const { applied } = await handlePrintfulEvent(req.body);
    return sendDataResponse(res, 200, { received: true, applied });
  } catch (err) {
    console.error('[shop] Printful webhook failed:', err);
    return sendMessageResponse(res, 500, 'Webhook handling failed');
  }
}

// ── The admins (docs/API.md "The print shop") ──────────────────────────────────

const adminOrder = async (req, res) => {
  const row = isUuid(req.params.orderId) ? await findShopOrderWithFile(req.params.orderId) : null;
  if (!row) return { reply: notFound(req, res, D, EVENT_MESSAGES.shopOrderNotFound) };
  return { row };
};

// GET /api/users/admin/shop-orders?status= -> `{ orders, counts }`: the newest 200 (drafts only
// when asked for), each with its buyer, Printful's side and what went wrong
export const getAdminShopOrdersHandler = handler(D, 'Get admin shop orders', async (req, res) => {
  const status = SHOP_STATUSES.includes(req.query?.status) ? req.query.status : null;
  const { orders, counts } = await findShopOrdersForAdmin({ status });
  return sendDataResponse(res, 200, { orders: orders.map(shopOrderAdminView), counts, open: shopOpen() });
});

// POST /api/users/admin/shop-orders/:orderId/send -> `{ order, sent, error? }`: a paid order sent
// to Printful now (one that failed, or the daily retry gave up on)
export const sendAdminShopOrderHandler = handler(D, 'Send shop order', async (req, res) => {
  const found = await adminOrder(req, res);
  if (found.reply) return found.reply;
  if (found.row.status !== 'PAID') {
    return conflict(req, res, D, found.row.status === 'DRAFT' ? EVENT_MESSAGES.shopOrderNotPaid : EVENT_MESSAGES.shopOrderSentAlready);
  }
  const result = await sendShopOrder(found.row.id, { by: 'admin' });
  log(req, 'Admin Sent', found.row.id, { detail: `sent=${result.sent}` });
  const row = await findShopOrderWithFile(found.row.id);
  return sendDataResponse(res, 200, { order: shopOrderAdminView(row), sent: result.sent, error: result.error ?? null });
});

// POST /api/users/admin/shop-orders/:orderId/refund -> `{ order, printfulStopped, printfulNote }`:
// Printful asked to stop it if it can, then the whole payment refunded; 409 while it's being
// sent (Printful could make it just after the look: 1 Jan 2027, the bug hunt)
export const refundAdminShopOrderHandler = handler(D, 'Refund shop order', async (req, res) => {
  const found = await adminOrder(req, res);
  if (found.reply) return found.reply;
  const { row } = found;
  if (row.status === 'DRAFT' || !row.stripePaymentIntentId) return conflict(req, res, D, EVENT_MESSAGES.shopOrderNotPaid);
  if (row.status === 'REFUNDED') return conflict(req, res, D, EVENT_MESSAGES.shopOrderRefunded);
  if (row.status === 'PAID' && row.sendLockedUntil && new Date(row.sendLockedUntil) > new Date()) {
    return conflict(req, res, D, EVENT_MESSAGES.shopOrderBeingSent);
  }
  const result = await refundShopOrder(row, await stripeClient());
  log(req, 'Admin Refunded', row.id, { detail: `printfulStopped=${result.printfulStopped}` });
  const updated = await findShopOrderWithFile(row.id);
  return sendDataResponse(res, 200, { order: shopOrderAdminView(updated), printfulStopped: result.printfulStopped, printfulNote: result.printfulNote });
});
