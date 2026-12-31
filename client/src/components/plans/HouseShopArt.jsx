import React, { useEffect, useState } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useShopCatalogue, { catalogueProduct } from '@/hooks/useShopCatalogue';
import useShopSample from '@/hooks/useShopSample';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import ShopPreview from '@/components/shop/ShopPreview';
// Utils
import { SHOP_CUTOUTS } from '@/utils/shop/shopCutouts';
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';
import { formatPence, fromPrice } from '@/utils/shop/shopRules';
// The shop's sample picture, which every product on the shop page wears
import sample from '@/assets/shop/map-sample.webp';

// The posters' smallest size, 30 × 21 cm on its side: the shape the poster's drawn
const POSTER_SHAPE = 'aspect-[30/21]';

// Each product's shape, as drawn: the poster's, a postcard's, a product photo's
const SHAPES = Object.freeze({ poster: 30 / 21, postcard: 3 / 2 });
const PHOTO_SHAPE = 4 / 3;

/**
 * The poster: the print itself, as it would come (the user's pick for it, 29 Dec 2026), with
 * nothing round it (31 Dec 2026, the user: "remove all the white backgrounds from the shop
 * adverts"). `fill`: as big as its room.
 */
function PosterPrint({ fill = false }) {
  return (
    <span className={`block shadow-lift ${fill ? 'size-full' : 'w-56 sm:w-full'}`} data-house-poster=''>
      <img src={sample} alt='' loading='lazy' decoding='async' draggable={false} className={`block w-full object-cover ${fill ? 'h-full' : POSTER_SHAPE}`} />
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
function PostcardFront({ fill = false }) {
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
    <span className={`block shadow-lift ${fill ? 'size-full' : 'aspect-[3/2] w-56 sm:w-full'}`} data-house-postcard={url ? 'drawn' : 'drawing'}>
      {url ? <img src={url} alt='' draggable={false} className='block size-full' /> : null}
    </span>
  );
}

// The photo of a product's first choice the shop draws (utils/shop/shopDrawing.js shopPictureFor):
// the framed print's by its frame
const pictureName = (product, variant) => (product.picture === 'framed' ? `framed-${variant?.frame ?? 'black'}` : product.picture);

/**
 * Any other product: the shop's own picture of it (pages/shop/ShopPage.jsx), Printful's photo
 * wearing the sample, drawn by ShopPreview, standing on the advert's navy with nothing round it
 * (its photo with the white taken out and its shadow a see-through dark, utils/shop/shopCutouts.js;
 * 31 Dec 2026, the user: "can you remove the white squares behind the products in the shop
 * adverts?"); sideways where it turns, round the mug.
 */
function ProductPhoto({ product, fill = false }) {
  const { user } = useAuth();
  const { catalogue } = useShopCatalogue(user?.id);
  const source = useShopSample();
  const variant = product.variants[0];
  const printFile = catalogueProduct(catalogue, product.key)?.variants?.find((v) => v.id === variant.id)?.printFile ?? null;
  return (
    <span className={`relative block ${fill ? 'size-full' : 'aspect-[4/3] w-56 sm:w-full'}`} data-house-product={product.key}>
      <ShopPreview
        source={source}
        product={product}
        variant={variant}
        printFile={printFile}
        orientation={product.turns ? 'landscape' : 'portrait'}
        layout={product.layouts ? 'wrap' : null}
        label=''
        fill
        cutout={SHOP_CUTOUTS[pictureName(product, variant)] ?? null}
      />
    </span>
  );
}

/**
 * A shop advert's picture (components/plans/HouseCardTile.jsx; 29 Dec 2026, the user: "we are
 * supposed to use site images"; "why not use a landscape poster ... so the entire map would fit";
 * "the cream background doesnt work"): on the ticket, with nothing round it (31 Dec 2026, the
 * user: "remove all the white backgrounds from the shop adverts"), with the shop's sample (the map page, the whole world; hooks/useShopSample.js): the poster's print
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
 * A shop advert's product (`product`, its key) filling an advert's picture room, whatever its size
 * (HouseTicketFill; 31 Dec 2026, the user's wish: the shop's adverts fit every box, as the gift's):
 * drawn as HouseShopArt draws it, at its own shape, as big as fits, in the middle. Measured, so
 * nothing in it can push the room bigger: until it's measured, nothing.
 */
export function HouseShopFill({ product: productKey }) {
  const product = SHOP_PRODUCTS.find((p) => p.key === productKey);
  const [room, setRoom] = useState(null);
  const size = useBoxSize(room);
  if (!product) return null;
  const shape = SHAPES[productKey] ?? PHOTO_SHAPE;
  const fitted = size && size.width > 0 && size.height > 0 ? (size.width / size.height > shape ? { width: Math.floor(size.height * shape), height: size.height } : { width: size.width, height: Math.floor(size.width / shape) }) : null;
  return (
    <span ref={setRoom} className='grid size-full min-h-0 min-w-0 place-items-center overflow-hidden' data-house-art={productKey}>
      {fitted ? (
        <span className='block' style={fitted} data-house-fitted=''>
          {productKey === 'poster' ? <PosterPrint fill /> : productKey === 'postcard' ? <PostcardFront fill /> : <ProductPhoto product={product} fill />}
        </span>
      ) : null}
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
