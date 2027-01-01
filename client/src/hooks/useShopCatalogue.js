import { useEffect, useState } from 'react';
import { getShopProducts } from '@/api/shopApi';
import { prepareCatalogue } from '@/utils/shop/shopRules';
import { currencyParams } from '@/utils/plans/currency';

// The print shop's catalogue (docs/API.md "The print shop"): each variant's price and print
// file, and whether orders are taken. Asked once a visit and shared by the shop's pages; a
// failure is asked again next time a page wants it. Each print file comes with its front
// (shopRules.js withFace), worked out once here so the pages' objects never change. Its prices
// are in the visitor's currency (HISTORY.md job 5), so it's kept for each account and currency
// asked: signing in, or another currency picked on the Pricing page, asks again.
const kept = new Map();

export function loadShopCatalogue({ userId = null } = {}) {
  const key = `${userId ?? ''}|${JSON.stringify(currencyParams())}`;
  if (!kept.has(key)) {
    kept.set(
      key,
      getShopProducts().then(prepareCatalogue, (err) => {
        kept.delete(key);
        throw err;
      }),
    );
  }
  return kept.get(key);
}

/** Tests only */
export function forgetShopCatalogue() {
  kept.clear();
}

/**
 * `userId` the signed-in account's, as its prices are its own currency's.
 * -> `{ catalogue, error, loaded }`: `catalogue` `{ products, currency, live, open }` once in
 */
export default function useShopCatalogue(userId = null) {
  const [state, setState] = useState({ catalogue: null, error: '', loaded: false });
  useEffect(() => {
    let live = true;
    loadShopCatalogue({ userId })
      .then((catalogue) => live && setState({ catalogue, error: '', loaded: true }))
      .catch((err) => live && setState({ catalogue: null, error: err.friendlyMessage || 'The shop couldn’t be loaded. Please try again.', loaded: true }));
    return () => {
      live = false;
    };
  }, [userId]);
  return state;
}

/** A product's own entry in the catalogue, and its variants by id */
export function catalogueProduct(catalogue, productKey) {
  return catalogue?.products?.find((product) => product.key === productKey) ?? null;
}

export function catalogueVariant(catalogue, productKey, variantId) {
  return catalogueProduct(catalogue, productKey)?.variants?.find((variant) => variant.id === variantId) ?? null;
}
