// The print shop (docs/API.md "The print shop"). Each returns the payload; errors keep the
// client's `friendlyMessage` (a refused address names its `field`: `error.response.data.field`).
import client from './client';
import { ADMIN_SHOP_ORDERS_API, SHOP_API } from '@/utils/constants/apiRoutes';
import { currencyParams } from '@/utils/plans/currency';

const data = (promise) => promise.then((res) => res.data?.data ?? {});

// Each says which currency this browser picked or guesses (HISTORY.md job 5): the server prices in
// the account's own, else that one

/** -> `{ products: [{ key, variants: [{ id, pricePence, printFile }] }], currency, live, open }` */
export const getShopProducts = () => data(client.get(`${SHOP_API}/products`, true, { params: currencyParams() }));
/** `{ contentType, bytes }` -> `{ key, upload: { url, method, headers, bytes, expiresIn } }` */
export const presignShopPrintFile = (body) => data(client.post(`${SHOP_API}/print-file/presign`, body));
/** `{ productKey, variantId, quantity, layout?, printFileKey, recipient }` -> `{ quote }` */
export const quoteShopOrder = (body) => data(client.post(`${SHOP_API}/quote`, { ...body, ...currencyParams({ post: true }) }));
/** The quote's, and `giftNote?` -> `{ url, orderId, quote }`: Stripe's Checkout for it */
export const startShopCheckout = (body) => data(client.post(`${SHOP_API}/checkout`, { ...body, ...currencyParams({ post: true }) }));
/** -> `{ orders }` (yours, paid, newest first) */
export const getMyShopOrders = () => data(client.get(`${SHOP_API}/orders`));
/** -> `{ order }` */
export const getMyShopOrder = (orderId) => data(client.get(`${SHOP_API}/orders/${encodeURIComponent(orderId)}`));

/** The admins': -> `{ orders, counts, open }` */
export const getAdminShopOrders = (status = null) => data(client.get(ADMIN_SHOP_ORDERS_API, true, { params: status ? { status } : {} }));
/** -> `{ order, sent, error }` */
export const sendAdminShopOrder = (orderId) => data(client.post(`${ADMIN_SHOP_ORDERS_API}/${encodeURIComponent(orderId)}/send`));
/** -> `{ order, printfulStopped, printfulNote }` */
export const refundAdminShopOrder = (orderId) => data(client.post(`${ADMIN_SHOP_ORDERS_API}/${encodeURIComponent(orderId)}/refund`));
