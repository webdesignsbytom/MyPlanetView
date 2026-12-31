// The print shop's orders after Checkout (docs/API.md "The print shop"): Stripe's payment sends
// the order to Printful, confirmed for printing (once: our id is its external id, looked up
// before making one, and one try holds the order); Printful's webhook says when it's posted,
// failed or held; a refund ends it. The buyer is emailed when it's paid, posted and refunded;
// the admins when Printful can't take or print it. A failed send is tried again by the daily
// clean-up (SHOP_SEND_TRIES), and an admin can send it any time.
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

// The buyer's email: paid, posted or refunded. Never to a deactivated account.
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
    // A late payment that didn't clear (docs/API.md "Late payments"): the order goes
    failed: {
      subject: `Your payment to ${BusinessName} didn’t go through`,
      heading: 'Your payment didn’t go through',
      intro: 'Your payment for this order didn’t go through, so it won’t be printed and nothing was taken. You can order it again from the shop.',
    },
  }[kind];
  const failed = kind === 'failed';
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
      addressLines: kind === 'refunded' || failed ? [] : addressLines(order.recipient),
      trackingUrl: kind === 'shipped' ? order.trackingUrl : null,
      trackingNumber: kind === 'shipped' ? order.trackingNumber : null,
      carrier: kind === 'shipped' ? order.carrier : null,
      // A failed one's order is gone soon: the shop instead, and nothing to claim
      orderUrl: failed ? null : shopOrderUrl(order.id),
      shopUrl: failed ? `${siteOrigin()}/shop` : null,
      contactUrl: `${siteOrigin()}/contact`,
      claimsDays: failed ? null : SHOP_CLAIMS_DAYS,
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
    await markShopOrderSentInDB({ orderId: order.id, printfulOrderId: made.id, printfulStatus: made.status ?? null });
    log('Sent To Printful', order, { detail: `printful=${made.id} by=${by}${confirm ? '' : ' draft=test-payment'}` });
    return { sent: true, printfulOrderId: made.id };
  } catch (err) {
    const error = String(err?.message ?? err).slice(0, 500);
    await noteShopSendFailedInDB({ orderId: order.id, error });
    log('Send To Printful Failed', order, { detail: `try=${order.sendAttempts} by=${by}`, statusCode: 502 });
    await alertAdmins(order, 'A paid order couldn’t be sent to Printful', [
      `Printful said: ${error}`,
      `Tries so far: ${order.sendAttempts}. The daily clean-up tries again; "Send to Printful" on the shop's orders page sends it now.`,
    ]);
    return { sent: false, error };
  }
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

/** A payment refunded in full (charge.refunded): the order is over, and its buyer told. */
export async function handleShopRefund(charge) {
  const intent = typeof charge?.payment_intent === 'string' ? charge.payment_intent : charge?.payment_intent?.id;
  if (!intent || !charge?.refunded) return;
  const marked = await markShopOrderRefundedInDB(intent);
  if (!marked) return;
  const order = await findShopOrderWithFile(marked.id);
  log('Refunded', order, { detail: `was=${marked.status}` });
  emailBuyer(order, 'refunded');
}

const NEWS = {
  package_shipped: 'SHIPPED',
  order_failed: 'FAILED',
  order_canceled: 'CANCELLED',
  order_put_hold: 'HELD',
};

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
      : { status, printfulStatus: status === 'HELD' ? 'onhold' : status === 'FAILED' ? 'failed' : 'canceled', reason: event.reason };
  const count = await applyPrintfulNewsInDB({ orderId: event.orderId, printfulOrderId: event.printfulOrderId, change });
  if (!count) return { applied: false };
  const order = await findShopOrderWithFile(event.orderId);
  log(`Printful ${status === 'HELD' ? 'Held' : status.charAt(0) + status.slice(1).toLowerCase()}`, order, { detail: `printful=${event.printfulOrderId}` });
  if (status === 'SHIPPED') emailBuyer(order, 'shipped');
  else {
    const heading = { FAILED: 'Printful couldn’t print an order', CANCELLED: 'Printful cancelled an order', HELD: 'Printful put an order on hold' }[status];
    await alertAdmins(order, heading, [
      event.reason ? `Printful said: ${event.reason}` : 'Printful gave no reason.',
      status === 'HELD' ? 'Sort it out in Printful’s dashboard.' : 'Refund the buyer from the shop’s orders page, or sort it out with Printful.',
    ]);
  }
  return { applied: true };
}

/**
 * An admin's refund: Printful asked to stop it first, while it hasn't been posted (it can't be
 * stopped once printing has started), then the whole payment refunded with Stripe. The refund's
 * webhook marks the order (here too, so the page shows it at once).
 * -> `{ refunded, printfulStopped, printfulNote }`
 */
export async function refundShopOrder(order, stripe) {
  let printfulStopped = false;
  let printfulNote = null;
  if (order.printfulOrderId && order.status === 'SENT') {
    try {
      await cancelOrder(order.printfulOrderId);
      printfulStopped = true;
    } catch (err) {
      printfulNote = String(err?.message ?? err).slice(0, 300);
    }
  }
  await stripe.refunds.create({ payment_intent: order.stripePaymentIntentId }, { idempotencyKey: `shop-refund-${order.id}` });
  const marked = await markShopOrderRefundedInDB(order.stripePaymentIntentId);
  if (marked) emailBuyer({ ...order, ...(await findShopOrderWithFile(order.id)) }, 'refunded');
  return { refunded: true, printfulStopped, printfulNote };
}

/**
 * The daily clean-up's retry: paid orders Printful doesn't have yet (a try that failed, a
 * webhook that never came back), each with tries left, for up to `budgetMs`. -> how many sent
 */
export async function resendPaidShopOrders({ budgetMs = 15000 } = {}) {
  if (!printfulEnabled()) return 0;
  const deadline = Date.now() + budgetMs;
  let sent = 0;
  for (const id of await findShopOrdersToSend({ maxTries: SHOP_SEND_TRIES })) {
    if (Date.now() > deadline) break;
    if ((await sendShopOrder(id, { by: 'daily' })).sent) sent += 1;
  }
  return sent;
}
