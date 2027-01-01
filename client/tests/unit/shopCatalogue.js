// The print shop's catalogue as the server answers GET /api/shop/catalogue with no Printful: every
// product on the product list at its own price (the server's displayPricePence and itemPriceIn,
// with its fallback rates), in `currency`. For the shop pages' tests.
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';
import { currencyOf } from '@/utils/constants/plans';
import { displayPricePence } from '../../../server/src/utils/shop.js';
import { FALLBACK_RATES, itemPriceIn } from '../../../server/src/utils/shopCurrency.js';

export const shopCatalogue = (currency = 'GBP') => {
  const code = currencyOf(currency) ?? 'GBP';
  return {
    products: SHOP_PRODUCTS.map((product) => ({
      key: product.key,
      variants: product.variants.map((variant) => ({
        id: variant.id,
        pricePence: itemPriceIn(displayPricePence(variant.fallbackCostPence), FALLBACK_RATES[code]),
        printFile: { ...variant.printFile, dpi: 300 },
        available: true,
      })),
    })),
    currency: code.toLowerCase(),
    live: false,
    open: true,
  };
};
