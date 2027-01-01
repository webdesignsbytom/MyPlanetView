// The print shop's orders (docs/API.md "The print shop"): thin queries. An order moves DRAFT →
// PAID → SENT → SHIPPED, or ends FAILED, CANCELLED or REFUNDED; each move is one guarded
// update, so a webhook delivered twice, or a retry racing an admin, moves it once.
import { Prisma } from '@prisma/client';
import { prisma } from '../prisma.js';
import { FINISHED_STATUSES, SHOP_SEND_LOCK_MS } from '../utils/shop.js';
import { LATE_PAYMENT_DAYS } from '../utils/checkoutPayments.js';
import { DAY_MS, MINUTE_MS } from '../utils/time.js';

const ORDER_SELECT = {
  id: true,
  userId: true,
  status: true,
  productKey: true,
  variantId: true,
  quantity: true,
  layout: true,
  printFileId: true,
  recipient: true,
  giftNote: true,
  currency: true,
  unitPence: true,
  itemsPence: true,
  postagePence: true,
  totalPence: true,
  costPence: true,
  stripeSessionId: true,
  stripePaymentIntentId: true,
  printfulOrderId: true,
  printfulStatus: true,
  trackingNumber: true,
  trackingUrl: true,
  carrier: true,
  sendAttempts: true,
  lastError: true,
  paidAt: true,
  paymentPendingAt: true,
  sentAt: true,
  shippedAt: true,
  endedAt: true,
  refundedAt: true,
  createdAt: true,
};

const WITH_FILE_AND_BUYER = {
  ...ORDER_SELECT,
  sendLockedUntil: true,
  printFile: { select: { key: true } },
  user: { select: { id: true, name: true, email: true, isActive: true } },
};

/** A print file upload by its key: who made it, when, for what, and whether an order has it. */
export const findShopPrintUpload = (key) =>
  prisma.mediaItem.findUnique({
    where: { key },
    select: { id: true, key: true, resource: true, ownerId: true, createdAt: true, usedAsShopPrintFile: { select: { id: true, status: true } } },
  });

// A draft whose Checkout isn't made yet holds its print file this long: another Checkout for
// the same picture waits, rather than take it from under one about to open
const DRAFT_OPENING_MS = 2 * MINUTE_MS;

/**
 * A new order waiting on its payment, its print file marked saved on its MediaItem in the same
 * transaction. A file another order has (a draft's, from a Checkout started again) is moved
 * to this one, so only the newest Checkout keeps it, but only from the draft whose Checkout
 * the caller has just closed (`checkedSessionId`), or one whose Checkout never opened. The
 * same picture's Pay pressed in two tabs at once opened two pages, one with nothing to print
 * (1 Jan 2027, the bug hunt). -> `{ order }`, or `{ refused: 'paid' }` (another order paid for
 * it) or `{ refused: 'busy' }` (another Checkout for it is opening, or open)
 */
export async function createShopOrderInDB({ userId, order, file, checkedSessionId = null, now = new Date() }) {
  try {
    return await prisma.$transaction(async (tx) => {
      const holder = await tx.shopOrder.findUnique({ where: { printFileId: file.mediaId }, select: { status: true, stripeSessionId: true, createdAt: true } });
      if (holder && holder.status !== 'DRAFT') return { refused: 'paid' };
      if (holder) {
        const opening = holder.stripeSessionId ? holder.stripeSessionId !== checkedSessionId : now - holder.createdAt < DRAFT_OPENING_MS;
        if (opening) return { refused: 'busy' };
      }
      await tx.mediaItem.update({ where: { id: file.mediaId }, data: { bytes: file.bytes, contentType: file.contentType } });
      if (holder) await tx.shopOrder.updateMany({ where: { printFileId: file.mediaId, status: 'DRAFT' }, data: { printFileId: null } });
      return { order: await createDraft(tx, { userId, order, file }) };
    });
  } catch (err) {
    // Two at once, neither seeing the other's draft yet: the print file is one order's
    if (err instanceof Prisma.PrismaClientKnownRequestError && err.code === 'P2002') return { refused: 'busy' };
    throw err;
  }
}

const createDraft = (tx, { userId, order, file }) =>
  tx.shopOrder.create({
    data: {
      userId,
      productKey: order.productKey,
      variantId: order.variantId,
      quantity: order.quantity,
      layout: order.layout,
      printFileId: file.mediaId,
      recipient: order.recipient,
      giftNote: order.giftNote,
      currency: order.currency,
      unitPence: order.unitPence,
      itemsPence: order.itemsPence,
      postagePence: order.postagePence,
      totalPence: order.totalPence,
      costPence: order.costPence,
    },
    select: ORDER_SELECT,
  });

/**
 * The draft holding this print file whose Checkout was made (a file is one order's at a time),
 * so a Checkout started again can close that one's first.
 */
export const findShopDraftHoldingFile = (printFileId) =>
  prisma.shopOrder.findFirst({ where: { printFileId, status: 'DRAFT', stripeSessionId: { not: null } }, select: { id: true, stripeSessionId: true } });

/** The Checkout session that pays for it. */
export const setShopSessionInDB = (orderId, stripeSessionId) =>
  prisma.shopOrder.update({ where: { id: orderId }, data: { stripeSessionId } });

/** Forget a draft whose Checkout couldn't be made. */
export const deleteShopDraftInDB = (orderId) => prisma.shopOrder.deleteMany({ where: { id: orderId, status: 'DRAFT' } });

/**
 * Stripe says it's paid (its Checkout session, once). -> the order with its file and buyer, or
 * null (paid already, or not this session's).
 */
export async function markShopOrderPaidInDB({ orderId, stripeSessionId, stripePaymentIntentId, now = new Date() }) {
  const { count } = await prisma.shopOrder.updateMany({
    where: { id: orderId, stripeSessionId, status: 'DRAFT' },
    data: { status: 'PAID', paidAt: now, paymentPendingAt: null, stripePaymentIntentId: stripePaymentIntentId || null },
  });
  if (!count) return null;
  return findShopOrderWithFile(orderId);
}

/**
 * Its Checkout completed with the money still on its way (a bank debit; docs/API.md "Late
 * payments"): the draft kept from the clean-up, and shown as such, until Stripe says. -> whether marked
 */
export async function markShopOrderPaymentPendingInDB({ orderId, stripeSessionId, now = new Date() }) {
  const { count } = await prisma.shopOrder.updateMany({ where: { id: orderId, stripeSessionId, status: 'DRAFT' }, data: { paymentPendingAt: now } });
  return count > 0;
}

/** Its late payment failed: the clean-up's again. -> the order (with its buyer), or null */
export async function markShopOrderPaymentFailedInDB({ orderId, stripeSessionId }) {
  const { count } = await prisma.shopOrder.updateMany({
    where: { id: orderId, stripeSessionId, status: 'DRAFT', paymentPendingAt: { not: null } },
    data: { paymentPendingAt: null },
  });
  if (!count) return null;
  return findShopOrderWithFile(orderId);
}

export const findShopOrderWithFile = (orderId) => prisma.shopOrder.findUnique({ where: { id: orderId }, select: WITH_FILE_AND_BUYER });

/**
 * Hold a paid order for one try at sending it to Printful (none other holds it). -> the order
 * with its file and buyer, or null when it's not to be sent now.
 */
export async function claimShopOrderSendInDB(orderId, now = new Date()) {
  const { count } = await prisma.shopOrder.updateMany({
    where: { id: orderId, status: 'PAID', OR: [{ sendLockedUntil: null }, { sendLockedUntil: { lt: now } }] },
    data: { sendLockedUntil: new Date(now.getTime() + SHOP_SEND_LOCK_MS), sendAttempts: { increment: 1 } },
  });
  if (!count) return null;
  return findShopOrderWithFile(orderId);
}

/** Printful has it, confirmed for printing. */
export const markShopOrderSentInDB = ({ orderId, printfulOrderId, printfulStatus, now = new Date() }) =>
  prisma.shopOrder.updateMany({
    where: { id: orderId, status: 'PAID' },
    data: { status: 'SENT', sentAt: now, printfulOrderId, printfulStatus, lastError: null, sendLockedUntil: null },
  });

/** A try that failed: its reason kept, the order free for the next try. */
export const noteShopSendFailedInDB = ({ orderId, error }) =>
  prisma.shopOrder.updateMany({ where: { id: orderId, status: 'PAID' }, data: { lastError: error, sendLockedUntil: null } });

/**
 * Printful's news about an order: posted (with its tracking), failed, cancelled, held, or its
 * parcel come back (kept as it was, Printful's word and reason for the admins' page).
 */
export async function applyPrintfulNewsInDB({ orderId, printfulOrderId, change, now = new Date() }) {
  const where = { id: orderId, ...(printfulOrderId ? { printfulOrderId } : {}) };
  if (change.status === 'RETURNED') {
    const { count } = await prisma.shopOrder.updateMany({
      where: { ...where, status: { in: ['SENT', 'SHIPPED'] } },
      data: { printfulStatus: change.printfulStatus, lastError: change.reason },
    });
    return count;
  }
  if (change.status === 'SHIPPED') {
    const { count } = await prisma.shopOrder.updateMany({
      where: { ...where, status: { in: ['SENT', 'SHIPPED'] } },
      data: { status: 'SHIPPED', shippedAt: now, endedAt: now, printfulStatus: 'fulfilled', ...change.tracking },
    });
    return count;
  }
  if (change.status === 'FAILED' || change.status === 'CANCELLED') {
    const { count } = await prisma.shopOrder.updateMany({
      where: { ...where, status: { in: ['PAID', 'SENT'] } },
      data: { status: change.status, endedAt: now, printfulStatus: change.printfulStatus, lastError: change.reason, sendLockedUntil: null },
    });
    return count;
  }
  const { count } = await prisma.shopOrder.updateMany({
    where: { ...where, status: 'SENT' },
    data: { printfulStatus: change.printfulStatus, lastError: change.reason },
  });
  return count;
}

/**
 * Stripe says its payment was refunded in full: it's over, whatever stage it reached.
 * -> the order, or null (none, a draft, or refunded already)
 */
export async function markShopOrderRefundedInDB(stripePaymentIntentId, now = new Date()) {
  const order = await prisma.shopOrder.findUnique({ where: { stripePaymentIntentId }, select: { id: true, status: true } });
  if (!order || order.status === 'DRAFT' || order.status === 'REFUNDED') return null;
  const { count } = await prisma.shopOrder.updateMany({
    where: { id: order.id, status: { notIn: ['DRAFT', 'REFUNDED'] } },
    data: { status: 'REFUNDED', refundedAt: now, endedAt: now, sendLockedUntil: null },
  });
  return count ? order : null;
}

/** The orders someone paid for, newest first (never an unpaid one). */
export const findShopOrdersOf = (userId) =>
  prisma.shopOrder.findMany({
    // Paid, or paid late with the money on its way (docs/API.md "Late payments")
    where: { userId, OR: [{ status: { not: 'DRAFT' } }, { paymentPendingAt: { not: null } }] },
    orderBy: [{ createdAt: 'desc' }, { id: 'desc' }],
    select: ORDER_SELECT,
  });

export const findShopOrderById = (orderId) => prisma.shopOrder.findUnique({ where: { id: orderId }, select: ORDER_SELECT });

/** The admins' list: by status (all but drafts when none), newest first, and each status's count. */
export async function findShopOrdersForAdmin({ status = null, take = 200 } = {}) {
  const where = status ? { status } : { status: { not: 'DRAFT' } };
  const [orders, counts] = await Promise.all([
    prisma.shopOrder.findMany({ where, orderBy: [{ createdAt: 'desc' }, { id: 'desc' }], take, select: WITH_FILE_AND_BUYER }),
    prisma.shopOrder.groupBy({ by: ['status'], _count: { _all: true } }),
  ]);
  return { orders, counts: Object.fromEntries(counts.map((row) => [row.status, row._count._all])) };
}

// ── The daily clean-up ────────────────────────────────────────────────────────

/**
 * Orders never paid, after `days`: gone (their print files become the orphan clean-up's). One
 * whose late payment is on its way waits for it, LATE_PAYMENT_DAYS at most (docs/API.md "Late payments").
 */
export async function deleteOldShopDraftsInDB({ olderThanDays, now = new Date() }) {
  const before = new Date(now.getTime() - olderThanDays * DAY_MS);
  const pendingBefore = new Date(now.getTime() - LATE_PAYMENT_DAYS * DAY_MS);
  const { count } = await prisma.shopOrder.deleteMany({
    where: { status: 'DRAFT', createdAt: { lt: before }, OR: [{ paymentPendingAt: null }, { paymentPendingAt: { lt: pendingBefore } }] },
  });
  return count;
}

/**
 * Orders finished over `days` ago: their address, gift note and print file let go (the file
 * becomes the orphan clean-up's). -> how many
 */
export async function forgetFinishedShopOrdersInDB({ olderThanDays, now = new Date() }) {
  const before = new Date(now.getTime() - olderThanDays * DAY_MS);
  const { count } = await prisma.shopOrder.updateMany({
    where: {
      status: { in: FINISHED_STATUSES },
      endedAt: { lt: before },
      OR: [{ recipient: { not: Prisma.DbNull } }, { giftNote: { not: null } }, { printFileId: { not: null } }],
    },
    data: { recipient: Prisma.DbNull, giftNote: null, printFileId: null },
  });
  return count;
}

/** Paid orders Printful doesn't have yet, older than a few minutes, with tries left. -> ids */
export async function findShopOrdersToSend({ maxTries, olderThanMinutes = 10, take = 10, now = new Date() }) {
  const before = new Date(now.getTime() - olderThanMinutes * MINUTE_MS);
  const rows = await prisma.shopOrder.findMany({
    where: { status: 'PAID', paidAt: { lt: before }, sendAttempts: { lt: maxTries } },
    orderBy: { paidAt: 'asc' },
    take,
    select: { id: true },
  });
  return rows.map((row) => row.id);
}

// "Your data": the orders someone paid for
export const findShopOrdersForExport = findShopOrdersOf;
