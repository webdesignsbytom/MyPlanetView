// The print shop's orders after Checkout (docs/API.md "The print shop"): Stripe's payment sends
// the order to Printful, confirmed for printing (once: our id is its external id, looked up
// before making one, and one try holds the order); Printful's webhook says when it's posted,
// failed or held; a refund ends it. The buyer is emailed when it's paid, posted and refunded;
// the admins when Printful can't take, print or post it. A failed send is tried again by the
// daily clean-up (SHOP_SEND_TRIES), and an admin can send it any time; after the last try the
// buyer is refunded (1 Jan 2027, the user's choice). A refund, ours or from Stripe's dashboard,
// stops the order at Printful if it isn't being printed yet (1 Jan 2027, the bug hunt).
import { logEvent } from '../../utils/events/logEvent.js';
import { runAfterResponse } from '../../utils/background.js';
import { createShopEvent } from '../../event/travelUtils.js';
import { FRONTEND_ORIGINS } from '../../utils/config.js';
import { BusinessName, BusinessSiteUrl, BusinessUrl, FrontendUrl, LogoUrl } from '../../utils/constants/siteConstants.js';
import { SHOP_CLAIMS_DAYS, SHOP_SEND_TRIES, orderItemName, parsePrintfulEvent, printfulOrderBody, shopReference } from '../../utils/shop.js';
import { SHOP_STATES } from '../../utils/shopAddresses.js';
import { formatPrice } from '../../utils/constants/plans.js';
import { checkoutPayment } from '../../utils/checkoutPayments.js';
import {
  applyPrintfulNewsInDB,
  claimShopOrderSendInDB,
  findShopOrderWithFile,
  findShopOrdersToSend,
  markShopOrderPaidInDB,
  markShopOrderPaymentFailedInDB,
  markShopOrderPaymentPendingInDB,
  markShopOrderRefundedInDB,
  markShopOrderSentInDB,
  noteShopSendFailedInDB,
} from '../../domain/shop.js';
import { findAlertRecipients } from '../../domain/admin.js';
import { signShopPrintUrl } from '../s3/mediaService.js';
import { sendAlertEmail, sendUserEmail } from '../email/emailHandler.js';
import { cancelOrder, confirmOrder, createOrder, findOrder } from './printfulApi.js';
import { printfulEnabled, shopTestOrders } from './printfulConfig.js';
import { stripeClient } from '../billing/stripe.js';

const siteOrigin = () => FRONTEND_ORIGINS[0] ?? FrontendUrl;
export const shopOrderUrl = (orderId) => `${siteOrigin()}/shop/orders/${orderId}`;

const log = (action, order, extra = {}) =>
  logEvent(createShopEvent({ user: { id: order.userId ?? null }, action, id: order.id, ...extra }));

// An order's money in its own currency (HISTORY.md job 5): "£12.99", "$16.99"
const money = (pence, currency) => formatPrice(pence, currency ?? 'GBP');

// The address as its lines (the email), its country by code, its state by name
const addressLines = (recipient) => {
  if (!recipient) return [];
  const state = recipient.stateCode ? (SHOP_STATES[recipient.countryCode] ?? []).find(([code]) => code === recipient.stateCode)?.[1] : null;
  return [recipient.name, recipient.address1, recipient.address2, [recipient.city, state, recipient.zip].filter(Boolean).join(', '), recipient.countryCode].filter(Boolean);
};

// The buyer's email: paid, posted, refunded, or refunded as the printer couldn't take it. Never
// to a deactivated account.
function emailBuyer(order, kind) {
  const to = order.user?.isActive !== false ? order.user?.email : null;
  if (!to) return;
  const itemName = orderItemName(order);
  const words = {
    paid: {
      subject: `Your order from ${BusinessName}`,
      heading: 'Thank you for your order',
      intro: 'It’s with our printer now. We’ll email you again when it’s posted, with its tracking.',
    },
    shipped: {
      subject: 'Your order is on its way',
      heading: 'It’s on its way',
      intro: 'Your order has been printed and posted.',
    },
    refunded: {
      subject: `Your order from ${BusinessName} was refunded`,
      heading: 'Your order was refunded',
      intro: `We’ve refunded ${money(order.totalPence, order.currency)} to the card you paid with. It can take a few days to show.`,
    },
    // The daily retry's last try failed: refunded, nothing printed
    notPrinted: {
      subject: `Your order from ${BusinessName} was refunded`,
      heading: 'We couldn’t get your order printed',
      intro: `Our printer couldn’t take your order, so we’ve refunded ${money(order.totalPence, order.currency)} to the card you paid with. It can take a few days to show. You’re welcome to order it again from the shop.`,
    },
    // A late payment that didn't clear (docs/API.md "Late payments"): the order goes
    failed: {
      subject: `Your payment to ${BusinessName} didn’t go through`,
      heading: 'Your payment didn’t go through',
      intro: 'Your payment for this order didn’t go through, so it won’t be printed and nothing was taken. You can order it again from the shop.',
    },
  }[kind];
  const failed = kind === 'failed';
  // Nothing was printed: nothing to claim, and the shop to order again
  const nothingMade = failed || kind === 'notPrinted';
  runAfterResponse(
    sendUserEmail(to, words.subject, 'shopOrderEmail', {
      title: words.heading,
      preheader: words.intro,
      heading: words.heading,
      intro: words.intro,
      itemName,
      quantity: order.quantity,
      many: order.quantity > 1,
      reference: shopReference(order.id),
      total: kind === 'paid' ? money(order.totalPence, order.currency) : null,
      addressLines: kind === 'refunded' || nothingMade ? [] : addressLines(order.recipient),
      trackingUrl: kind === 'shipped' ? order.trackingUrl : null,
      trackingNumber: kind === 'shipped' ? order.trackingNumber : null,
      carrier: kind === 'shipped' ? order.carrier : null,
      // A failed one's order is gone soon: the shop instead, and nothing to claim
      orderUrl: failed ? null : shopOrderUrl(order.id),
      shopUrl: nothingMade ? `${siteOrigin()}/shop` : null,
      contactUrl: `${siteOrigin()}/contact`,
      claimsDays: nothingMade ? null : SHOP_CLAIMS_DAYS,
      businessName: BusinessName,
      businessUrl: BusinessUrl,
      businessSiteUrl: BusinessSiteUrl,
      logoUrl: LogoUrl,
      year: new Date().getFullYear(),
    }),
  );
}

// The admins: Printful couldn't take, print or post an order. Never throws.
async function alertAdmins(order, heading, lines) {
  try {
    const recipients = await findAlertRecipients();
    const context = {
      title: heading,
      heading,
      reference: shopReference(order.id),
      itemName: orderItemName(order),
      lines,
      adminUrl: `${siteOrigin()}/admin/shop`,
      businessName: BusinessName,
      logoUrl: LogoUrl,
      year: new Date().getFullYear(),
    };
    await Promise.all(recipients.map((to) => sendAlertEmail(to, `${BusinessName}: ${heading.toLowerCase()}`, 'shopAlertEmail', context)));
  } catch (err) {
    console.error('[shop] admins not told:', err);
  }
}

// Printful's orders that won't be printed unless someone confirms them (a draft) or fixes them
const WONT_PRINT = new Set(['draft', 'failed', 'canceled']);

/**
 * Stop an order at Printful before it's printed, looked up by our id whatever our record says:
 * a try that timed out after Printful made it shows as not sent (1 Jan 2027, the bug hunt).
 * -> `{ found, stopped, note }`: whether Printful has it (null: it couldn't be asked), whether
 * it won't be printed now, and Printful's words when it couldn't be stopped. Never throws.
 */
async function stopAtPrintful(orderId) {
  const words = (err) => String(err?.message ?? err).slice(0, 300);
  let made;
  try {
    made = await findOrder(orderId);
  } catch (err) {
    return { found: null, stopped: false, note: words(err) };
  }
  if (!made) return { found: false, stopped: false, note: null };
  if (made.status === 'canceled') return { found: true, stopped: true, note: null };
  try {
    await cancelOrder(made.id);
    return { found: true, stopped: true, note: null };
  } catch (err) {
    return { found: true, stopped: WONT_PRINT.has(made.status), note: words(err) };
  }
}

// Printful may still print it: it has it (or couldn't say) and it wasn't stopped
const mayStillPrint = (stop) => stop.found !== false && !stop.stopped;

const notStoppedLines = (stop) => [
  stop.note ? `Printful said: ${stop.note}` : 'Printful couldn’t be asked.',
  'It was refunded, but Printful may still print and post it, and charge the store. Cancel it in Printful’s dashboard if you can.',
];

/**
 * Send a paid order to Printful, confirmed for printing, unless another try holds it. One
 * Printful already has (an earlier try that timed out after it was made) is used as it is; a
 * draft left behind is confirmed. While payments are Stripe's test ones (shopTestOrders) it
 * goes as a draft, never printed. -> `{ sent: true, printfulOrderId }`, `{ sent: false, error }`
 * (the reason kept on the order, the admins told), or `{ sent: false, skipped: true }`.
 */
export async function sendShopOrder(orderId, { by = 'payment' } = {}) {
  const order = await claimShopOrderSendInDB(orderId);
  if (!order) return { sent: false, skipped: true };
  const confirm = !shopTestOrders();
  try {
    if (!order.printFile?.key) throw new Error('Its print file is gone');
    let made = await findOrder(order.id);
    if (confirm && made?.status === 'draft') made = await confirmOrder(made.id);
    if (!made) made = await createOrder(printfulOrderBody(order, { fileUrl: await signShopPrintUrl(order.printFile.key) }), { confirm });
    const { count } = await markShopOrderSentInDB({ orderId: order.id, printfulOrderId: made.id, printfulStatus: made.status ?? null });
    if (!count) return await settleSentMeanwhile(order);
    log('Sent To Printful', order, { detail: `printful=${made.id} by=${by}${confirm ? '' : ' draft=test-payment'}` });
    return { sent: true, printfulOrderId: made.id };
  } catch (err) {
    const error = String(err?.message ?? err).slice(0, 500);
    await noteShopSendFailedInDB({ orderId: order.id, error });
    log('Send To Printful Failed', order, { detail: `try=${order.sendAttempts} by=${by}`, statusCode: 502 });
    if (by === 'daily' && order.sendAttempts >= SHOP_SEND_TRIES) return refundUnsendable(order, error);
    await alertAdmins(order, 'A paid order couldn’t be sent to Printful', [
      `Printful said: ${error}`,
      `Tries so far: ${order.sendAttempts}. The daily clean-up tries again; "Send to Printful" on the shop's orders page sends it now.`,
    ]);
    return { sent: false, error };
  }
}

/**
 * The order moved on while it was being sent: refunded meanwhile, the order just made is
 * stopped again at Printful (the admins told if it can't be). -> `{ sent: false, skipped: true }`
 */
async function settleSentMeanwhile(order) {
  const current = await findShopOrderWithFile(order.id);
  if (current?.status === 'REFUNDED') {
    const stop = await stopAtPrintful(order.id);
    log('Stopped After Refund', order, { detail: `stopped=${stop.stopped}` });
    if (mayStillPrint(stop)) await alertAdmins(current, 'A refunded order couldn’t be stopped at Printful', notStoppedLines(stop));
  }
  return { sent: false, skipped: true };
}

/**
 * The daily retry's last try failed (1 Jan 2027, the user's choice): the buyer refunded and
 * emailed, and the admins told, once Printful is sure not to print it; else the admins only.
 * -> `{ sent: false, error, refunded }`
 */
async function refundUnsendable(order, error) {
  let result;
  try {
    result = await refundShopOrder(order, await stripeClient(), { onlyIfStopped: true, emailKind: 'notPrinted' });
  } catch (err) {
    result = { refunded: false, refundError: String(err?.message ?? err).slice(0, 300) };
  }
  if (result.refunded) {
    log('Refunded Automatically', order, { detail: `tries=${order.sendAttempts}` });
    await alertAdmins(order, 'A paid order was refunded as Printful couldn’t take it', [
      `Printful said: ${error}`,
      `It was tried ${order.sendAttempts} times. The buyer has been refunded in full and emailed.`,
    ]);
  } else {
    const why = result.refundError ? `Stripe said: ${result.refundError}` : 'Printful may have it';
    await alertAdmins(order, 'A paid order couldn’t be sent to Printful', [
      `Printful said: ${error}`,
      `That was the last of the daily tries (${order.sendAttempts}). It wasn’t refunded automatically (${why}): send it or refund it from the shop’s orders page.`,
    ]);
  }
  return { sent: false, error, refunded: Boolean(result.refunded) };
}

/**
 * A Checkout session completed, or its late payment cleared or failed (the Stripe webhook's
 * `eventType`; docs/API.md "Late payments"). -> false when it isn't a shop order's, else true
 * (paid and sent, kept for its payment, the buyer told it failed, or nothing to do).
 */
export async function handleShopCheckout(session, eventType = 'checkout.session.completed') {
  const orderId = session?.metadata?.shopOrderId;
  if (session?.mode !== 'payment' || !orderId) return false;
  const payment = checkoutPayment(session, eventType);
  if (payment === 'pending') {
    if (await markShopOrderPaymentPendingInDB({ orderId, stripeSessionId: session.id })) {
      log('Payment Pending', { id: orderId, userId: session.client_reference_id || null });
    }
    return true;
  }
  if (payment === 'failed') {
    const order = await markShopOrderPaymentFailedInDB({ orderId, stripeSessionId: session.id });
    if (order) {
      log('Payment Failed', order);
      emailBuyer(order, 'failed');
    }
    return true;
  }
  if (payment !== 'paid') return true;
  const intent = typeof session.payment_intent === 'string' ? session.payment_intent : session.payment_intent?.id;
  const order = await markShopOrderPaidInDB({ orderId, stripeSessionId: session.id, stripePaymentIntentId: intent });
  if (!order) return true;
  log('Paid', order, { detail: `product=${order.productKey} variant=${order.variantId} quantity=${order.quantity} total=${order.totalPence}` });
  emailBuyer(order, 'paid');
  await sendShopOrder(order.id);
  return true;
}

/**
 * A payment refunded in full (charge.refunded): the order is over, and its buyer told. One
 * refunded in Stripe's dashboard is stopped at Printful too, if it isn't being printed yet
 * (the admins told when it can't be); ours did that already, so finds nothing more to stop.
 */
export async function handleShopRefund(charge) {
  const intent = typeof charge?.payment_intent === 'string' ? charge.payment_intent : charge?.payment_intent?.id;
  if (!intent || !charge?.refunded) return;
  const marked = await markShopOrderRefundedInDB(intent);
  if (!marked) return;
  const order = await findShopOrderWithFile(marked.id);
  log('Refunded', order, { detail: `was=${marked.status}` });
  emailBuyer(order, 'refunded');
  if (marked.status !== 'PAID' && marked.status !== 'SENT') return;
  const stop = await stopAtPrintful(marked.id);
  if (mayStillPrint(stop)) await alertAdmins(order, 'A refunded order couldn’t be stopped at Printful', notStoppedLines(stop));
}

const NEWS = {
  package_shipped: 'SHIPPED',
  order_failed: 'FAILED',
  order_canceled: 'CANCELLED',
  order_put_hold: 'HELD',
  // Its parcel came back to Printful (a wrong address, not collected): the admins only (1 Jan
  // 2027, the user's choice), who sort it out with the buyer
  package_returned: 'RETURNED',
};

const PRINTFUL_WORD = { HELD: 'onhold', FAILED: 'failed', CANCELLED: 'canceled', RETURNED: 'returned' };

/**
 * Printful's webhook (its token checked by the route). -> `{ applied }`: whether it changed an
 * order of ours. Its news is applied only to the order Printful has under that id.
 */
export async function handlePrintfulEvent(body) {
  const event = parsePrintfulEvent(body);
  const status = event ? NEWS[event.type] : null;
  if (!status) return { applied: false };
  const change =
    status === 'SHIPPED'
      ? { status, tracking: { trackingNumber: event.shipment?.trackingNumber ?? null, trackingUrl: event.shipment?.trackingUrl ?? null, carrier: event.shipment?.carrier ?? null } }
      : { status, printfulStatus: PRINTFUL_WORD[status], reason: event.reason };
  const count = await applyPrintfulNewsInDB({ orderId: event.orderId, printfulOrderId: event.printfulOrderId, change });
  if (!count) return { applied: false };
  const order = await findShopOrderWithFile(event.orderId);
  log(`Printful ${status === 'HELD' ? 'Held' : status.charAt(0) + status.slice(1).toLowerCase()}`, order, { detail: `printful=${event.printfulOrderId}` });
  if (status === 'SHIPPED') emailBuyer(order, 'shipped');
  else {
    const heading = {
      FAILED: 'Printful couldn’t print an order',
      CANCELLED: 'Printful cancelled an order',
      HELD: 'Printful put an order on hold',
      RETURNED: 'A parcel came back to Printful',
    }[status];
    const next = {
      HELD: 'Sort it out in Printful’s dashboard.',
      RETURNED: 'Ask the buyer where it should go, then have Printful send it again, or refund them from the shop’s orders page.',
    }[status] ?? 'Refund the buyer from the shop’s orders page, or sort it out with Printful.';
    await alertAdmins(order, heading, [event.reason ? `Printful said: ${event.reason}` : 'Printful gave no reason.', next]);
  }
  return { applied: true };
}

/**
 * A refund (an admin's, or the daily retry's after its last try): Printful asked to stop it
 * first, while it hasn't been posted (it can't be stopped once printing has started), looked up
 * by our id, so an order Printful made on a try that timed out is stopped too (1 Jan 2027, the
 * bug hunt); then the whole payment refunded with Stripe. The refund's webhook marks the order
 * (here too, so the page shows it at once). `onlyIfStopped`: no refund while Printful may still
 * print it. -> `{ refunded, printfulStopped, printfulNote }`
 */
export async function refundShopOrder(order, stripe, { onlyIfStopped = false, emailKind = 'refunded' } = {}) {
  const stop = order.status === 'PAID' || order.status === 'SENT' ? await stopAtPrintful(order.id) : { found: false, stopped: false, note: null };
  if (onlyIfStopped && mayStillPrint(stop)) return { refunded: false, printfulStopped: false, printfulNote: stop.note };
  await stripe.refunds.create({ payment_intent: order.stripePaymentIntentId }, { idempotencyKey: `shop-refund-${order.id}` });
  const marked = await markShopOrderRefundedInDB(order.stripePaymentIntentId);
  if (marked) emailBuyer({ ...order, ...(await findShopOrderWithFile(order.id)) }, emailKind);
  return { refunded: true, printfulStopped: stop.stopped, printfulNote: stop.note };
}

/**
 * The daily clean-up's retry: paid orders Printful doesn't have yet (a try that failed, a
 * webhook that never came back), each with tries left, for up to `budgetMs`. -> `{ count }`, how
 * many sent, as the clean-up reads each part's (1 Jan 2027, the bug hunt: a bare number showed 0)
 */
export async function resendPaidShopOrders({ budgetMs = 15000 } = {}) {
  if (!printfulEnabled()) return { count: 0 };
  const deadline = Date.now() + budgetMs;
  let sent = 0;
  for (const id of await findShopOrdersToSend({ maxTries: SHOP_SEND_TRIES })) {
    if (Date.now() > deadline) break;
    if ((await sendShopOrder(id, { by: 'daily' })).sent) sent += 1;
  }
  return { count: sent };
}
