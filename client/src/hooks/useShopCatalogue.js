import { useEffect, useState } from 'react';
import { getShopProducts } from '@/api/shopApi';
import { prepareCatalogue } from '@/utils/shop/shopRules';

// The print shop's catalogue (docs/API.md "The print shop"): each variant's price and print
// file, and whether orders are taken. Asked once a visit and shared by the shop's pages; a
// failure is asked again next time a page wants it. Each print file comes with its front
// (shopRules.js withFace), worked out once here so the pages' objects never change.
let kept = null;

export function loadShopCatalogue() {
  if (!kept) {
    kept = getShopProducts().then(prepareCatalogue, (err) => {
      kept = null;
      throw err;
    });
  }
  return kept;
}

/** Tests only */
export function forgetShopCatalogue() {
  kept = null;
}

/** -> `{ catalogue, error, loaded }`: `catalogue` `{ products, currency, live, open }` once in */
export default function useShopCatalogue() {
  const [state, setState] = useState({ catalogue: null, error: '', loaded: false });
  useEffect(() => {
    let live = true;
    loadShopCatalogue()
      .then((catalogue) => live && setState({ catalogue, error: '', loaded: true }))
      .catch((err) => live && setState({ catalogue: null, error: err.friendlyMessage || 'The shop couldn’t be loaded. Please try again.', loaded: true }));
    return () => {
      live = false;
    };
  }, []);
  return state;
}

/** A product's own entry in the catalogue, and its variants by id */
export function catalogueProduct(catalogue, productKey) {
  return catalogue?.products?.find((product) => product.key === productKey) ?? null;
}

export function catalogueVariant(catalogue, productKey, variantId) {
  return catalogueProduct(catalogue, productKey)?.variants?.find((variant) => variant.id === variantId) ?? null;
}
