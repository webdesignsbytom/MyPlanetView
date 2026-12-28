import React, { useEffect, useState } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useShopCatalogue, { catalogueProduct } from '@/hooks/useShopCatalogue';
import useShopSample from '@/hooks/useShopSample';
// Components
import ShopPreview from '@/components/shop/ShopPreview';
// Utils
import { PHOTO_FRAME } from '@/utils/photos/photoTile';
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';
import { formatPence, fromPrice } from '@/utils/shop/shopRules';
// The shop's sample picture, which every product on the shop page wears
import sample from '@/assets/shop/map-sample.webp';

// The posters' smallest size, 30 × 21 cm on its side: the shape the poster's drawn
const POSTER_SHAPE = 'aspect-[30/21]';

/** The poster: the print itself, as it would come (the user's pick for it, 29 Dec 2026). */
function PosterPrint() {
  return (
    <span className={`block w-56 border-4 shadow-lift sm:w-full ${PHOTO_FRAME}`}>
      <img src={sample} alt='' loading='lazy' decoding='async' draggable={false} className={`block w-full object-cover ${POSTER_SHAPE}`} />
    </span>
  );
}

// The postcard advert's card: Norway's, in the classic style, drawn as the site draws every
// postcard (components/postcards/PostcardView.jsx), "Greetings from" over the place's poster
const SAMPLE_POSTCARD = Object.freeze({ kind: 'COUNTRY', countryCode: 'NO', style: 'classic', frontLines: null, message: '', toName: '', fromName: '', sentAt: null });
const loadPostcardDrawing = () => Promise.all([import('@/utils/postcards/postcardArt'), import('@/utils/postcards/drawPostcard')]);

/**
 * The postcard: the front of one of the site's own postcards (29 Dec 2026, the user: "the
 * postcards look nothing like our postcards designs"), drawn once it's on the page; until then its
 * space, the card's shape.
 */
function PostcardFront() {
  const [url, setUrl] = useState(null);
  useEffect(() => {
    let alive = true;
    let made = null;
    loadPostcardDrawing()
      .then(async ([{ postcardArt }, { drawPostcard, canvasPng }]) => {
        const { front } = await drawPostcard(SAMPLE_POSTCARD, postcardArt(SAMPLE_POSTCARD));
        return canvasPng(front);
      })
      .then((png) => {
        made = URL.createObjectURL(png);
        if (alive) setUrl(made);
      })
      .catch(() => {});
    return () => {
      alive = false;
      if (made) URL.revokeObjectURL(made);
    };
  }, []);
  return (
    <span className='block aspect-[3/2] w-56 shadow-lift sm:w-full' data-house-postcard={url ? 'drawn' : 'drawing'}>
      {url ? <img src={url} alt='' draggable={false} className='block size-full' /> : null}
    </span>
  );
}

/**
 * Any other product: the shop's own picture of it (pages/shop/ShopPage.jsx), Printful's photo
 * wearing the sample, drawn by ShopPreview, as a photo in the site's white frame (its pure white
 * multiplied into the frame's, so no band shows where they meet); sideways where it turns, round
 * the mug.
 */
function ProductPhoto({ product }) {
  const { user } = useAuth();
  const { catalogue } = useShopCatalogue(user?.id);
  const source = useShopSample();
  const variant = product.variants[0];
  const printFile = catalogueProduct(catalogue, product.key)?.variants?.find((v) => v.id === variant.id)?.printFile ?? null;
  return (
    <span className={`relative block aspect-[4/3] w-56 border-4 shadow-lift sm:w-full ${PHOTO_FRAME}`}>
      <ShopPreview
        source={source}
        product={product}
        variant={variant}
        printFile={printFile}
        orientation={product.turns ? 'landscape' : 'portrait'}
        layout={product.layouts ? 'wrap' : null}
        label=''
        fill
        className='mix-blend-multiply'
      />
    </span>
  );
}

/**
 * A shop advert's picture (components/plans/HouseCardTile.jsx; 29 Dec 2026, the user: "we are
 * supposed to use site images"; "why not use a landscape poster ... so the entire map would fit";
 * "the cream background doesnt work"): on the ticket's navy, in the site's white photo frame, with
 * the shop's sample (the map page, the whole world; hooks/useShopSample.js): the poster's print
 * itself, sideways at a poster's shape; the postcard one of the site's own postcards; any other
 * product its own picture. `product`: the shop product's key.
 */
function HouseShopArt({ product: productKey }) {
  const product = SHOP_PRODUCTS.find((p) => p.key === productKey);
  if (!product) return null;
  return (
    <span className='grid place-items-center p-5' data-house-art={productKey}>
      {productKey === 'poster' ? <PosterPrint /> : productKey === 'postcard' ? <PostcardFront /> : <ProductPhoto product={product} />}
    </span>
  );
}

/**
 * A shop advert's starting price, as the shop page's cards give it (their stub's "From" over the
 * price): the product's (`product`, its key) lowest in the catalogue, in its currency; nothing until
 * the catalogue's in.
 */
export function HouseShopPrice({ product: productKey }) {
  const { user } = useAuth();
  const { catalogue } = useShopCatalogue(user?.id);
  const price = fromPrice(catalogueProduct(catalogue, productKey));
  if (price === null) return null;
  return (
    <span className='grid' data-house-price={price}>
      <span className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>From</span>
      <span className='text-xl font-bold leading-tight text-atlas-title'>{formatPence(price, catalogue?.currency)}</span>
    </span>
  );
}

export default HouseShopArt;
