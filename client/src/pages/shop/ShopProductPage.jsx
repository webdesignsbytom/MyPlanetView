import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, Navigate, useLocation, useParams, useSearchParams } from 'react-router-dom';
// Api
import { presignShopPrintFile } from '@/api/shopApi';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useShopCatalogue, { catalogueProduct } from '@/hooks/useShopCatalogue';
import useShopPicture from '@/hooks/useShopPicture';
import useShopSample from '@/hooks/useShopSample';
// Constants
import { LOGIN_PAGE_URL, SHOP_PAGE_URL, SHOP_PRODUCT_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Icons
import { FaStore } from 'react-icons/fa';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import PageLoading from '@/components/common/PageLoading';
import ShopBuyCard from '@/components/shop/ShopBuyCard';
import ShopChoices from '@/components/shop/ShopChoices';
import ShopOrderCard from '@/components/shop/ShopOrderCard';
import ShopPhotoCard from '@/components/shop/ShopPhotoCard';
import ShopProductDetails from '@/components/shop/ShopProductDetails';
// Utils
import { putFile } from '@/utils/photos/putFile';
import { makePrintFile } from '@/utils/shop/shopDrawing';
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';
import { FULL_CROP, cropBox, dpiQuality, isAvailable, pictureOrientation, printDpi, printTarget, variantFit } from '@/utils/shop/shopRules';
import { PRODUCT_WORDS, TOO_ZOOMED, itemName, qualityWords } from '@/utils/shop/shopWords';
import { SHOP_WIDTH } from '@/utils/shop/shopProductPage';

const firstChoice = (product) => ({
  variantId: product.variants[0].id,
  frame: product.frames ? product.frames[0] : null,
  layout: product.layouts ? product.layouts[0] : null,
  orientation: 'portrait',
  crop: FULL_CROP,
});

// The size to offer: the one chosen while it can be had and prints well enough, else the
// biggest that prints sharp, else the biggest it can print at all (a framed poster's in its
// frame). With no photo yet, any size that can be had prints well.
function settledVariant(product, priced, picture, choice) {
  if (!priced) return choice.variantId;
  const fit = (variant) => {
    const entry = priced.variants.find((v) => v.id === variant.id);
    if (!isAvailable(entry)) return 'poor';
    if (!picture) return 'good';
    return entry?.printFile ? variantFit(product, entry.printFile, picture, choice).quality : 'poor';
  };
  const current = product.variants.find((v) => v.id === choice.variantId);
  if (current && fit(current) !== 'poor') return current.id;
  const sizes = product.variants.filter((v) => !product.frames || v.frame === choice.frame);
  // Without a photo, the nearest size that can be had, not the biggest
  const best = picture ? [...sizes].reverse() : [...sizes].sort((a, b) => Math.abs(sizes.indexOf(a) - sizes.indexOf(current)) - Math.abs(sizes.indexOf(b) - sizes.indexOf(current)));
  return (best.find((v) => fit(v) === 'good') ?? best.find((v) => fit(v) === 'soft') ?? current ?? sizes[0]).id;
}

/**
 * One product of the print shop (docs/API.md "The print shop", HISTORY.md job 20): anyone tries
 * their photo on it; a signed-in member with a verified email orders it. The photo is read in
 * the browser and drawn on Printful's photo of the product; ordering makes the print file from
 * the photo itself, uploads it, asks the printer's price for that address, then opens Stripe.
 */
function ShopProductPage() {
  const { productKey } = useParams();
  const [params] = useSearchParams();
  const location = useLocation();
  const product = SHOP_PRODUCTS.find((p) => p.key === productKey) ?? null;
  const { isAuthenticated, user } = useAuth();
  const mustVerify = useMustVerifyEmail();
  const { catalogue, error: catalogueError, loaded } = useShopCatalogue(user?.id);
  const photo = useShopPicture();
  const sample = useShopSample();
  const { picture } = photo;
  const [choice, setChoice] = useState(() => (product ? firstChoice(product) : null));
  const uploaded = useRef(new Map());

  const priced = catalogueProduct(catalogue, productKey);
  const pricedVariant = priced?.variants?.find((v) => v.id === choice?.variantId) ?? null;
  const printFile = pricedVariant?.printFile ?? null;
  const variant = product?.variants.find((v) => v.id === choice?.variantId) ?? null;

  // A new photo: its own way round, the whole of it, and a size it prints well at
  useEffect(() => {
    if (!picture || !product) return;
    setChoice((was) => {
      const next = { ...was, orientation: pictureOrientation(picture), crop: FULL_CROP };
      return { ...next, variantId: settledVariant(product, priced, picture, next) };
    });
  }, [picture, product, priced]);

  const change = useCallback(
    (part) =>
      setChoice((was) => {
        const next = { ...was, ...part, ...(part.orientation || part.layout || part.variantId ? { crop: FULL_CROP } : {}) };
        return { ...next, variantId: settledVariant(product, priced, picture, next) };
      }),
    [product, priced, picture],
  );
  const onCrop = useCallback((crop) => setChoice((was) => ({ ...was, crop })), []);

  // How sharp the print will be as cropped now
  const sharpness = useMemo(() => {
    if (!picture || !printFile || !product) return null;
    const target = printTarget(product, printFile, choice);
    const box = cropBox(picture, target.width / target.height, choice.crop);
    return dpiQuality(printDpi(box, target, printFile.dpi));
  }, [picture, printFile, product, choice]);

  const printSignature = JSON.stringify([picture?.id ?? null, choice?.variantId, choice?.orientation, choice?.layout, choice?.crop]);

  // `fresh`: the one sent is too old or gone (the server's `field: 'printFileKey'`), so made again
  const preparePrintFile = useCallback(
    async (onStage, { fresh = false } = {}) => {
      if (fresh) uploaded.current.delete(printSignature);
      if (uploaded.current.has(printSignature)) return uploaded.current.get(printSignature);
      onStage('making');
      const file = await makePrintFile(picture.full, product, printFile, choice);
      onStage('uploading');
      const { key, upload } = await presignShopPrintFile({ contentType: file.contentType, bytes: file.blob.size });
      await putFile(upload.url, file.blob, file.contentType, undefined, file.blob.size);
      uploaded.current.set(printSignature, key);
      return key;
    },
    [printSignature, picture, product, printFile, choice],
  );

  if (!product) return <Navigate to={SHOP_PAGE_URL} replace />;

  const words = PRODUCT_WORDS[product.key];
  const name = itemName({ productKey: product.key, variantId: choice.variantId, layout: choice.layout });
  const problem = sharpness === 'poor' ? TOO_ZOOMED : '';
  const back = { from: location.pathname };

  let ordering = null;
  if (picture && catalogue) {
    if (!catalogue.open) {
      ordering = (
        <PaperCard strip title='Ordering' titleId='shop-ordering-title' data-shop-closed=''>
          <p>The shop isn’t taking orders yet. Try your photos on everything meanwhile; it won’t be long.</p>
        </PaperCard>
      );
    } else if (!isAuthenticated) {
      ordering = (
        <PaperCard strip title='Ordering' titleId='shop-ordering-title' data-shop-sign-in=''>
          <p>Sign in or make a free account to order. You’ll choose your photo again afterwards.</p>
          <div className='grid gap-3 sm:grid-cols-2'>
            <Link to={LOGIN_PAGE_URL} state={back} className='btn-poster text-center'>
              Sign in
            </Link>
            <Link to={SIGN_UP_PAGE_URL} state={back} className='btn-paper text-center'>
              Make an account
            </Link>
          </div>
        </PaperCard>
      );
    } else if (mustVerify) {
      ordering = (
        <PaperCard strip title='Ordering' titleId='shop-ordering-title' data-shop-verify=''>
          <p>Verify your email address to order. The link is in the email we sent you.</p>
        </PaperCard>
      );
    } else {
      ordering = (
        <ShopOrderCard
          order={{ productKey: product.key, variantId: choice.variantId, layout: choice.layout }}
          printSignature={printSignature}
          preparePrintFile={preparePrintFile}
          problem={problem}
        />
      );
    }
  }

  // Its number in the shop, as its card's there ("No. 05")
  const number = `No. ${String(SHOP_PRODUCTS.indexOf(product) + 1).padStart(2, '0')}`;

  return (
    <>
      <AppPageHead route={SHOP_PRODUCT_PAGE_URL} title={`${product.name}: Print Shop`} />
      {/* As wide as the shop page (19 Dec 2026, the user's wish: "a little wider like the
          bucketlist page"), the product's photo beside its buying card, then its sizes and
          prices, what you get and its questions (the user's wish: "its missing all the good
          stuff a product page needs") */}
      <AppPageShell width={SHOP_WIDTH} mainProps={{ 'aria-labelledby': 'shop-product-heading' }}>
        <nav aria-label='Breadcrumb' className='text-sm text-ground-ink' data-shop-breadcrumb=''>
          <ol className='grid grid-flow-col justify-start gap-2'>
            <li>
              <Link to={SHOP_PAGE_URL} className='underline underline-offset-2 hover:brightness-75'>
                Print shop
              </Link>
            </li>
            <li aria-hidden='true' className='text-ground-gold'>
              /
            </li>
            <li aria-current='page' className='font-semibold'>
              {product.name}
            </li>
          </ol>
        </nav>
        {params.get('cancelled') === '1' ? (
          <p role='status' className='ticket-edge bg-paper-cream px-6 py-4'>
            No payment was taken. Choose your photo again to carry on.
          </p>
        ) : null}
        <InlineAlert>{catalogueError}</InlineAlert>
        {!loaded ? (
          <PageLoading icon={<FaStore />} title='Loading the shop…' />
        ) : (
          <>
            <div className='grid items-start gap-6 lg:grid-cols-2'>
              <div className='grid gap-6 lg:sticky lg:top-4'>
                <ShopPhotoCard
                  product={product}
                  variant={variant}
                  printFile={printFile}
                  choice={choice}
                  onCrop={onCrop}
                  photo={photo}
                  sample={sample}
                  note={sharpness === 'poor' ? TOO_ZOOMED : qualityWords(sharpness)}
                  previewLabel={picture ? `Your photo on the ${name}` : `A ${product.name.toLowerCase()} with a sample photo`}
                />
              </div>
              <div className='grid gap-6'>
                <ShopBuyCard
                  product={product}
                  number={number}
                  blurb={words?.blurb}
                  variant={variant}
                  pricePence={pricedVariant?.pricePence ?? null}
                  currency={catalogue?.currency}
                  headingId='shop-product-heading'
                >
                  <ShopChoices product={product} catalogueProduct={priced} picture={picture} choice={choice} onChange={change} currency={catalogue?.currency} />
                  {picture ? null : (
                    <p className='border-t border-dashed border-atlas-gold-muted pt-4 text-sm' data-shop-photo-first=''>
                      Choose a photo to see the price for your address and order.
                    </p>
                  )}
                </ShopBuyCard>
                {ordering}
              </div>
            </div>
            <ShopProductDetails product={product} catalogueProduct={priced} variantId={choice.variantId} currency={catalogue?.currency} />
          </>
        )}
      </AppPageShell>
    </>
  );
}

export default ShopProductPage;
