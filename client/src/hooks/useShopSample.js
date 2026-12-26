import { useEffect, useState } from 'react';
// Utils
import { productPicture } from '@/utils/shop/shopDrawing';
// The sample on each product: the map page, the whole world as the demo map draws it, the map
// alone, every country in its colours and the places been to filled in the user's own visited
// colour, #4c1d95, their badges on (26 Dec 2026, the user's wishes: "the print shop images should
// be of the map page", "the map should have countries in all the colours. and then the visited
// ones are fill in"; taken in mock mode with the map's visited look set to a colour and a badge,
// everything over the map hidden, 1600 wide)
import sample from '@/assets/shop/map-sample.webp';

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
