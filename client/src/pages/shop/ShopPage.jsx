import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useShopCatalogue, { catalogueProduct } from '@/hooks/useShopCatalogue';
// Constants
import { SHOP_ORDERS_PAGE_URL, SHOP_PAGE_URL, shopProductPath } from '@/utils/constants/routes';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import ShopPreview from '@/components/shop/ShopPreview';
// Utils
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';
import { productPicture } from '@/utils/shop/shopDrawing';
import { formatPence, fromPrice } from '@/utils/shop/shopRules';
import { CLAIMS_WORDS, PRODUCT_WORDS } from '@/utils/shop/shopWords';
// The sample on each product: the home page's travel collage (the user's own artwork)
import sample from '@/assets/home/hero-1683.webp';

// The sample picture, loaded once
function useSample() {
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

/**
 * The print shop (JOBS.md job 20; docs/API.md "The print shop"; 11 Dec 2026, the user's wish:
 * "get the store going on its own pages"): your own travel photos printed by Printful and posted
 * anywhere, each product shown wearing a sample, with its lowest price for one.
 */
function ShopPage() {
  const { isAuthenticated } = useAuth();
  const { catalogue, error } = useShopCatalogue();
  const sampleImage = useSample();

  return (
    <>
      <AppPageHead route={SHOP_PAGE_URL} />
      <AppPageShell width='max-w-6xl' mainProps={{ 'aria-labelledby': 'shop-page-heading' }}>
        <PageTitleCard
          page='Print shop'
          title='Your travels, printed'
          headingId='shop-page-heading'
          subtitle='Your own photos as posters, framed posters, canvases, mugs and postcards, printed for you and posted anywhere in the world. A lovely present for the people back home.'
        />
        <InlineAlert>{error}</InlineAlert>
        {catalogue && !catalogue.open ? (
          <p role='status' className='ticket-edge bg-paper-cream px-6 py-4' data-shop-closed=''>
            The shop isn’t taking orders yet. You can try your photos on everything meanwhile.
          </p>
        ) : null}
        <ul className='grid gap-6 sm:grid-cols-2 lg:grid-cols-3' aria-label='What we print'>
          {SHOP_PRODUCTS.map((product) => {
            const priced = catalogueProduct(catalogue, product.key);
            const variant = product.variants[0];
            const printFile = priced?.variants?.find((v) => v.id === variant.id)?.printFile ?? null;
            const price = fromPrice(priced);
            return (
              <li key={product.key} className='grid' data-shop-product={product.key}>
                <PaperCard as='article' title={product.name} titleId={`shop-${product.key}-title`} headingLevel={2}>
                  <Link to={shopProductPath(product.key)} className='grid gap-3' aria-describedby={`shop-${product.key}-blurb`}>
                    <ShopPreview
                      source={sampleImage}
                      product={product}
                      variant={variant}
                      printFile={printFile}
                      orientation={product.key === 'postcard' ? 'landscape' : 'portrait'}
                      layout={product.layouts ? 'wrap' : null}
                      label={`A ${product.name.toLowerCase()} with a sample photo`}
                      className='rounded-md'
                    />
                    <span className='btn-poster text-center'>Try your photo</span>
                  </Link>
                  <p id={`shop-${product.key}-blurb`}>{PRODUCT_WORDS[product.key]?.blurb}</p>
                  {price !== null ? (
                    <p className='font-semibold' data-shop-from={price}>
                      From {formatPence(price, catalogue?.currency)}
                    </p>
                  ) : null}
                </PaperCard>
              </li>
            );
          })}
        </ul>
        <PaperCard title='How it works' titleId='shop-how-title'>
          <ol className='grid list-decimal gap-2 pl-5'>
            <li>Choose a product and one of your photos. It stays on your device while you try it.</li>
            <li>Choose the size; we only offer the sizes your photo has the pixels for, and say when one may look soft.</li>
            <li>Say where it goes: to you, or straight to someone as a present, with a note.</li>
            <li>See the printer’s price for that address, pay, and it’s printed and posted, with tracking.</li>
          </ol>
          <p>{CLAIMS_WORDS}</p>
          {isAuthenticated ? (
            <p>
              <Link to={SHOP_ORDERS_PAGE_URL} className='text-colour6 underline underline-offset-2 hover:brightness-75'>
                Your orders
              </Link>
            </p>
          ) : null}
        </PaperCard>
      </AppPageShell>
    </>
  );
}

export default ShopPage;
