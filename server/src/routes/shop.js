import { Router } from 'express';
import {
  getMyShopOrderHandler,
  getMyShopOrdersHandler,
  getShopProductsHandler,
  presignShopPrintFileHandler,
  printfulWebhookHandler,
  quoteShopOrderHandler,
  shopCheckoutHandler,
} from '../controllers/shop.js';
import { attachUserIfPresent, requireVerifiedEmail as verified, validateAuthentication } from '../middleware/auth.js';
import { createDbRateLimiter, keyByUserId } from '../middleware/dbRateLimit.js';
import { SHOP_CHECKOUT_RATE_LIMIT, SHOP_PRESIGN_RATE_LIMIT, SHOP_QUOTE_RATE_LIMIT } from '../utils/constants/rateLimitConstants.js';

// The print shop (docs/API.md "The print shop"), mounted at /api/shop. The products for anyone;
// a print file, a price and Checkout for a signed-in member with a verified email (each
// limited per user); their own orders; and Printful's webhook (its secret in the address).
const presignLimiter = createDbRateLimiter({ ...SHOP_PRESIGN_RATE_LIMIT, keyFor: keyByUserId });
const quoteLimiter = createDbRateLimiter({ ...SHOP_QUOTE_RATE_LIMIT, keyFor: keyByUserId });
const checkoutLimiter = createDbRateLimiter({ ...SHOP_CHECKOUT_RATE_LIMIT, keyFor: keyByUserId });

export const shopRouter = Router();
// Signed in or not: a signed-in account sees its own currency's prices (HISTORY.md job 5)
shopRouter.get('/products', attachUserIfPresent, getShopProductsHandler);
shopRouter.post('/print-file/presign', validateAuthentication, verified, presignLimiter, presignShopPrintFileHandler);
shopRouter.post('/quote', validateAuthentication, verified, quoteLimiter, quoteShopOrderHandler);
shopRouter.post('/checkout', validateAuthentication, verified, checkoutLimiter, shopCheckoutHandler);
shopRouter.get('/orders', validateAuthentication, getMyShopOrdersHandler);
shopRouter.get('/orders/:orderId', validateAuthentication, getMyShopOrderHandler);
shopRouter.post('/printful-webhook', printfulWebhookHandler);
