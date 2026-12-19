import { useEffect, useState } from 'react';
// Utils
import { productPicture } from '@/utils/shop/shopDrawing';
// The sample on each product: the home page's travel collage (the user's own artwork)
import sample from '@/assets/home/hero-1683.webp';

/**
 * The print shop's sample picture (the home page's travel collage), loaded once a page: every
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
