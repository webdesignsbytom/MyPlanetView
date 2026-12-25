import { useEffect, useState } from 'react';
// Utils
import { productPicture } from '@/utils/shop/shopDrawing';
// The sample on each product: the Louvre's fountain (26 Dec 2026, the user's wish; Jebulon on
// Wikimedia Commons, "Aile Richelieu Louvre.jpg", CC0, so it needs no credit)
import sample from '@/assets/shop/louvre-sample.webp';

/**
 * The print shop's sample picture, loaded once a page: every
 * product on the shop page wears it, and a product's own page shows it until a photo is chosen,
 * so its choices (which way round, a mug's layout) show on it too (19 Dec 2026, the user's report:
 * "nothing happens when i click sideways"). Null until it's loaded, or if it can't be.
 */
export default function useShopSample() {
  const [picture, setPicture] = useState(null);
  useEffect(() => {
    let live = true;
    productPicture(sample)
      .then((image) => live && setPicture(image))
      .catch(() => {});
    return () => {
      live = false;
    };
  }, []);
  return picture;
}
