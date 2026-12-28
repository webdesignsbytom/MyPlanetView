import React from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useShopCatalogue, { catalogueProduct } from '@/hooks/useShopCatalogue';
import useShopSample from '@/hooks/useShopSample';
// Components
import ShopPreview from '@/components/shop/ShopPreview';
// Utils
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';

/**
 * A shop advert's picture (components/plans/HouseCardTile.jsx; 29 Dec 2026, the user: "we are
 * supposed to use site images"): the product as the shop page shows it (pages/shop/ShopPage.jsx),
 * Printful's photo wearing the shop's sample, the map page (useShopSample), drawn by ShopPreview,
 * whole on the white the shop page's boxes have (ShopPreview trims the photo to the product; its pure
 * white multiplied into the photo white round it, so no band shows where they meet). `product`:
 * the shop product's key ('poster'). Until the catalogue's in, the blank poster (ShopPreview's own).
 */
function HouseShopArt({ product: productKey }) {
  const { user } = useAuth();
  const { catalogue } = useShopCatalogue(user?.id);
  const sample = useShopSample();
  const product = SHOP_PRODUCTS.find((p) => p.key === productKey);
  if (!product) return null;
  const variant = product.variants[0];
  const printFile = catalogueProduct(catalogue, productKey)?.variants?.find((v) => v.id === variant.id)?.printFile ?? null;
  return (
    <span className='grid place-items-center bg-photo-white' data-house-art={productKey}>
      <span className='relative block aspect-[4/5] h-40 sm:h-auto sm:w-full'>
        <ShopPreview source={sample} product={product} variant={variant} printFile={printFile} orientation='portrait' label='' fill className='mix-blend-multiply' />
      </span>
    </span>
  );
}

export default HouseShopArt;
