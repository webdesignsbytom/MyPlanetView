// Mock mode only: the print shop (docs/API.md "The print shop"), as the server's
// controllers/shop.js. Unlike the server, no Printful or Stripe: the catalogue is the product
// list's own (always open), the printer's costs are made up (dev/mock/shop.js), Checkout is paid
// at once and the order goes straight to the printer, then shows as posted a few seconds later
// (MOCK_POST_MS), with a tracking link; no email is sent. An address in North Korea (KP) is
// refused as Printful would refuse a country it can't post to. Orders live in `db.shopOrders`;
// the seed has one posted, a framed poster for Gran.
import { fail, ok, route } from '../mockAdapter';
import { getDb, me, newId, saveStore, session } from '../store';
import { adminRefusalMessage, isAdminSession } from '../staffAccounts';
import { mockUpload, presignMockUpload } from '../uploads';
import { mockCatalogue, mockPrinterCosts, quoteFromCosts, quoteIn, rateOf } from '../shop';
import { accountCurrency, currencyAsked } from '../plans';
import { chooseCurrency } from '@/utils/constants/plans';
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';
import { SHOP_ADDRESS_LIMITS, isPostalCountry, isStateOf, needsState } from '@/utils/shop/shopAddresses';
import { GIFT_NOTE_MAX, PRINT_FILE_MAX_BYTES, PRINT_FILE_TYPES, SHOP_QUANTITY_MAX, shopReference } from '@/utils/shop/shopRules';
import { itemName } from '@/utils/shop/shopWords';
import { DAY_MS } from '@/utils/functions/time';

export const MOCK_POST_MS = 5000;
// The server's words (src/utils/responses/responses.js; a test compares them)
export const SHOP_MESSAGES = Object.freeze({
  shopProductInvalid: `Choose one of the shop's products.`,
  shopVariantInvalid: `Choose one of this product's sizes.`,
  shopQuantityInvalid: `Choose between 1 and 50 of it.`,
  shopLayoutInvalid: `Choose how the picture goes on the mug.`,
  shopAddressInvalid: `Please check the delivery address.`,
  shopGiftNoteTooLong: `A gift note is 200 characters at most.`,
  shopPrintFileType: `The picture must be a JPEG or PNG.`,
  shopPrintFileInvalid: `That picture upload isn't valid. Please make it again.`,
  shopPrintFileTooLarge: `That picture is too big to print from. Please choose a smaller one.`,
  shopOrderNotFound: `That order couldn't be found.`,
  shopOrderNotPaid: `That order hasn't been paid for.`,
  shopOrderRefunded: `That order has been refunded already.`,
  shopOrderSentAlready: `The printer has that order already.`,
});
const M = SHOP_MESSAGES;
// What the server says when Printful refuses an address (utils/shop.js printerRefusedMessage)
export const CANT_POST = `The printer couldn't take that order: Printful can't ship to this country.`;

const signedOut = () => fail(401, 'No valid session. Please sign in.');
const isAdmin = isAdminSession;
const folderOf = (userId) => `myplanetview/shop/${userId}/`;

const seedOrder = () => {
  const paidAt = new Date(Date.now() - 9 * DAY_MS).toISOString();
  return {
    id: newId(),
    userId: me().id,
    status: 'SHIPPED',
    productKey: 'framed-poster',
    variantId: 11791,
    quantity: 1,
    layout: null,
    recipient: { name: 'Gran', address1: '12 Harbour Row', address2: null, city: 'Whitby', countryCode: 'GB', stateCode: null, zip: 'YO21 1AA', phone: null },
    giftNote: 'Our first trip together, for your wall. Love, Charlie and Alex',
    currency: 'gbp',
    unitPence: 5499,
    itemsPence: 5499,
    postagePence: 1117,
    totalPence: 6616,
    costPence: 3846,
    printfulOrderId: '91002345',
    printfulStatus: 'fulfilled',
    trackingNumber: 'JD014600003828',
    trackingUrl: 'https://example.com/track/JD014600003828',
    carrier: 'Royal Mail',
    sendAttempts: 1,
    lastError: null,
    createdAt: paidAt,
    paidAt,
    sentAt: paidAt,
    shippedAt: new Date(Date.now() - 6 * DAY_MS).toISOString(),
    refundedAt: null,
    printFileKey: null,
  };
};

// Kept even when only read (a GET isn't saved by the adapter): the seed's order, and the
// orders posted since
function orders() {
  const db = getDb();
  let changed = false;
  if (!Array.isArray(db.shopOrders)) {
    db.shopOrders = [seedOrder()];
    changed = true;
  }
  // A sent order shows as posted a few seconds later, as Printful's webhook would say
  for (const order of db.shopOrders) {
    if (order.status === 'SENT' && Date.now() - new Date(order.sentAt).getTime() > MOCK_POST_MS) {
      changed = true;
      Object.assign(order, {
        status: 'SHIPPED',
        printfulStatus: 'fulfilled',
        shippedAt: new Date().toISOString(),
        carrier: 'Royal Mail',
        trackingNumber: `JD${String(Date.now()).slice(-12)}`,
        trackingUrl: 'https://example.com/track/mock',
      });
    }
  }
  if (changed) saveStore();
  return db.shopOrders;
}

/** A buyer's orders, paid ones (or paid late, the money on its way) only, newest first (the seed's among them) */
export const shopOrdersOf = (userId) =>
  orders()
    .filter((o) => o.userId === userId && (o.status !== 'DRAFT' || o.paymentPendingAt))
    .sort((a, b) => b.createdAt.localeCompare(a.createdAt));

const view = (order) => ({
  id: order.id,
  reference: shopReference(order.id),
  // A bank debit's money on its way (docs/API.md "Late payments"), as the server's shopOrderView
  status: order.status === 'DRAFT' && order.paymentPendingAt ? 'PENDING' : order.status,
  productKey: order.productKey,
  variantId: order.variantId,
  name: itemName(order),
  quantity: order.quantity,
  layout: order.layout,
  recipient: order.recipient,
  giftNote: order.giftNote,
  currency: order.currency,
  unitPence: order.unitPence,
  itemsPence: order.itemsPence,
  postagePence: order.postagePence,
  totalPence: order.totalPence,
  trackingNumber: order.trackingNumber,
  trackingUrl: order.trackingUrl,
  carrier: order.carrier,
  createdAt: order.createdAt,
  paidAt: order.paidAt,
  sentAt: order.sentAt,
  shippedAt: order.shippedAt,
  refundedAt: order.refundedAt,
});

/** An order in "Your data" (the server's shopOrderExportItem): the buyer's view */
export const shopOrderExportItem = (order) => view(order);

const adminView = (order) => {
  const buyer = getDb().users.find((u) => u.id === order.userId);
  const profit = order.paidAt ? order.totalPence - Math.ceil(order.totalPence * 0.0325) - 20 - order.costPence : null;
  return {
    ...view(order),
    buyer: buyer ? { id: buyer.id, name: buyer.name, email: buyer.email } : null,
    costPence: order.costPence,
    profitPence: profit,
    printfulOrderId: order.printfulOrderId,
    printfulStatus: order.printfulStatus,
    sendAttempts: order.sendAttempts,
    lastError: order.lastError,
    endedAt: order.shippedAt || order.refundedAt || null,
    hasPrintFile: Boolean(order.printFileKey),
  };
};

const line = (value, max) => (typeof value === 'string' ? value.replace(/\s+/g, ' ').trim().slice(0, max) || null : null);

// The server's parseShopOrderInput, as far as the mock needs it
function parseOrder(body) {
  const input = body && typeof body === 'object' ? body : {};
  const product = SHOP_PRODUCTS.find((p) => p.key === input.productKey);
  if (!product) return { error: 'shopProductInvalid' };
  const variant = product.variants.find((v) => v.id === input.variantId);
  if (!variant) return { error: 'shopVariantInvalid' };
  const quantity = input.quantity ?? 1;
  if (!Number.isSafeInteger(quantity) || quantity < 1 || quantity > SHOP_QUANTITY_MAX) return { error: 'shopQuantityInvalid' };
  if (product.layouts ? !product.layouts.includes(input.layout) : input.layout != null) return { error: 'shopLayoutInvalid' };
  if (typeof input.printFileKey !== 'string' || !input.printFileKey) return { error: 'shopPrintFileInvalid' };

  const to = input.recipient && typeof input.recipient === 'object' ? input.recipient : {};
  const bad = (field) => ({ error: 'shopAddressInvalid', field });
  const recipient = {
    name: line(to.name, SHOP_ADDRESS_LIMITS.name),
    address1: line(to.address1, SHOP_ADDRESS_LIMITS.address),
    address2: line(to.address2, SHOP_ADDRESS_LIMITS.address),
    city: line(to.city, SHOP_ADDRESS_LIMITS.city),
    countryCode: typeof to.countryCode === 'string' ? to.countryCode.trim().toUpperCase() : '',
    stateCode: null,
    zip: line(to.zip, SHOP_ADDRESS_LIMITS.zip),
    phone: line(to.phone, SHOP_ADDRESS_LIMITS.phone),
  };
  for (const field of ['name', 'address1', 'city']) if (!recipient[field]) return bad(field);
  if (!isPostalCountry(recipient.countryCode)) return bad('countryCode');
  if (needsState(recipient.countryCode)) {
    recipient.stateCode = typeof to.stateCode === 'string' ? to.stateCode.trim().toUpperCase() : '';
    if (!isStateOf(recipient.countryCode, recipient.stateCode)) return bad('stateCode');
  }
  if (recipient.zip && !/^[\p{L}\p{N} -]+$/u.test(recipient.zip)) return bad('zip');
  if (recipient.phone && !/^[0-9+() -]+$/.test(recipient.phone)) return bad('phone');
  if (input.giftNote != null && (typeof input.giftNote !== 'string' || input.giftNote.length > GIFT_NOTE_MAX)) return { error: 'shopGiftNoteTooLong' };
  return { value: { product, variant, quantity, layout: product.layouts ? input.layout : null, printFileKey: input.printFileKey, recipient, giftNote: input.giftNote?.trim() || null } };
}

// The quote and Checkout start the same way: the order, its file, the printer's price
function priced(body) {
  const parsed = parseOrder(body);
  if (parsed.error) return { reply: fail(400, M[parsed.error], parsed.field ? { field: parsed.field } : null) };
  const order = parsed.value;
  const signed = order.printFileKey.startsWith(`${folderOf(me().id)}print-`) ? mockUpload(order.printFileKey) : null;
  if (!signed || signed.resource !== 'shopPrint' || !session.blobs.has(order.printFileKey)) return { reply: fail(400, M.shopPrintFileInvalid) };
  const taken = orders().some((o) => o.printFileKey === order.printFileKey && o.status !== 'DRAFT');
  if (taken) return { reply: fail(400, M.shopPrintFileInvalid) };
  if (order.recipient.countryCode === 'KP') return { reply: fail(400, CANT_POST) };
  const pounds = quoteFromCosts(mockPrinterCosts(order.variant, order.quantity, order.recipient.countryCode), order.quantity);
  // In the buyer's currency (HISTORY.md job 5), as the server converts Printful's pounds
  const { currency } = accountCurrency(me().id, currencyAsked({ body }));
  return { order, quote: quoteIn(pounds, currency, rateOf(currency)) };
}

const quoteView = (quote) => ({ unitPence: quote.unitPence, itemsPence: quote.itemsPence, postagePence: quote.postagePence, totalPence: quote.totalPence, currency: quote.currency });

export function registerShopRoutes() {
  // In the visitor's currency: a signed-in account's own, else the page's pick or guess
  route('GET', '/api/shop/products', ({ query }) => {
    const asked = currencyAsked({ query });
    return ok(mockCatalogue(session.signedIn ? accountCurrency(me().id, asked).currency : chooseCurrency(asked)));
  });

  route('POST', '/api/shop/print-file/presign', ({ body }) => {
    if (!session.signedIn) return signedOut();
    const { contentType, bytes } = body || {};
    if (!PRINT_FILE_TYPES.includes(contentType)) return fail(400, M.shopPrintFileType);
    if (!Number.isSafeInteger(bytes) || bytes <= 0) return fail(400, M.shopPrintFileInvalid);
    if (bytes > PRINT_FILE_MAX_BYTES) return fail(413, M.shopPrintFileTooLarge);
    const key = `${folderOf(me().id)}print-${newId()}.${contentType === 'image/png' ? 'png' : 'jpg'}`;
    const url = presignMockUpload(key, { resource: 'shopPrint', contentType, bytes, ownerId: me().id });
    return ok({ key, upload: { url, method: 'PUT', headers: { 'Content-Type': contentType }, bytes, expiresIn: 600 } });
  });

  route('POST', '/api/shop/quote', ({ body }) => {
    if (!session.signedIn) return signedOut();
    const made = priced(body);
    return made.reply ?? ok({ quote: quoteView(made.quote) });
  });

  route('POST', '/api/shop/checkout', ({ body }) => {
    if (!session.signedIn) return signedOut();
    const made = priced(body);
    if (made.reply) return made.reply;
    const { order, quote } = made;
    const now = new Date().toISOString();
    const row = {
      id: newId(),
      userId: me().id,
      // Paid at once in mock mode, and straight to the printer (the server waits for Stripe)
      status: 'SENT',
      productKey: order.product.key,
      variantId: order.variant.id,
      quantity: order.quantity,
      layout: order.layout,
      recipient: order.recipient,
      giftNote: order.giftNote,
      ...quote,
      printfulOrderId: String(90000000 + orders().length),
      printfulStatus: 'pending',
      trackingNumber: null,
      trackingUrl: null,
      carrier: null,
      sendAttempts: 1,
      lastError: null,
      createdAt: now,
      paidAt: now,
      sentAt: now,
      shippedAt: null,
      refundedAt: null,
      printFileKey: order.printFileKey,
    };
    orders().push(row);
    return ok({ url: `/shop/orders/${row.id}?paid=1`, orderId: row.id, quote: quoteView(quote) });
  });

  route('GET', '/api/shop/orders', () => {
    if (!session.signedIn) return signedOut();
    return ok({ orders: shopOrdersOf(me().id).map(view) });
  });

  route('GET', '/api/shop/orders/:orderId', ({ params }) => {
    if (!session.signedIn) return signedOut();
    const order = orders().find((o) => o.id === params.orderId && o.userId === me().id);
    return order ? ok({ order: view(order) }) : fail(404, M.shopOrderNotFound);
  });

  // The admins'
  route('GET', '/api/users/admin/shop-orders', ({ query }) => {
    if (!isAdmin()) return fail(403, adminRefusalMessage('You do not have permission to do that.'));
    const all = orders();
    const status = query?.status || null;
    const shown = all.filter((o) => (status ? o.status === status : o.status !== 'DRAFT')).sort((a, b) => b.createdAt.localeCompare(a.createdAt));
    const counts = {};
    for (const o of all) counts[o.status] = (counts[o.status] ?? 0) + 1;
    return ok({ orders: shown.map(adminView), counts, open: true });
  });

  route('POST', '/api/users/admin/shop-orders/:orderId/send', ({ params }) => {
    if (!isAdmin()) return fail(403, adminRefusalMessage('You do not have permission to do that.'));
    const order = orders().find((o) => o.id === params.orderId);
    if (!order) return fail(404, M.shopOrderNotFound);
    if (order.status !== 'PAID') return fail(409, order.status === 'DRAFT' ? M.shopOrderNotPaid : M.shopOrderSentAlready);
    Object.assign(order, { status: 'SENT', sentAt: new Date().toISOString(), sendAttempts: order.sendAttempts + 1, lastError: null });
    return ok({ order: adminView(order), sent: true, error: null });
  });

  route('POST', '/api/users/admin/shop-orders/:orderId/refund', ({ params }) => {
    if (!isAdmin()) return fail(403, adminRefusalMessage('You do not have permission to do that.'));
    const order = orders().find((o) => o.id === params.orderId);
    if (!order) return fail(404, M.shopOrderNotFound);
    if (order.status === 'DRAFT') return fail(409, M.shopOrderNotPaid);
    if (order.status === 'REFUNDED') return fail(409, M.shopOrderRefunded);
    // As the server: Printful is asked to stop only an order it has and hasn't posted
    const stopped = order.status === 'SENT' && Boolean(order.printfulOrderId);
    Object.assign(order, { status: 'REFUNDED', refundedAt: new Date().toISOString() });
    return ok({ order: adminView(order), printfulStopped: stopped, printfulNote: null });
  });
}
