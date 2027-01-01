import React from 'react';
import { Link } from 'react-router-dom';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useShopCatalogue, { catalogueProduct } from '@/hooks/useShopCatalogue';
import useShopSample from '@/hooks/useShopSample';
// Constants
import { SHOP_ORDERS_PAGE_URL, SHOP_PAGE_URL, shopProductPath } from '@/utils/constants/routes';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import PageNote from '@/components/common/PageNote';
import ShopPreview from '@/components/shop/ShopPreview';
// Utils
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';
import { formatPence, fromPrice } from '@/utils/shop/shopRules';
import { CLAIMS_WORDS, PRODUCT_WORDS } from '@/utils/shop/shopWords';
import { SHOP_WIDTH } from '@/utils/shop/shopProductPage';

// A punched half-circle where the stub's tear line meets the card's edge, showing the page's
// ground with a gold rim, as the pricing tickets' (components/pricing/PricingPlanCard.jsx); the
// card clips it
const NOTCH = 'absolute -top-2.5 z-10 size-5 rounded-full border border-atlas-gold atlas-navy';

// Each card's ticket number over its name, "No. 01", as the site's tickets have (StubTicket)
const ticketNumber = (index) => `No. ${String(index + 1).padStart(2, '0')}`;

/**
 * The print shop (HISTORY.md job 20; docs/API.md "The print shop"; 11 Dec 2026, the user's wish:
 * "get the store going on its own pages"): your own travel photos printed by Printful and posted
 * anywhere, each product shown wearing a sample, with its lowest price for one.
 */
function ShopPage() {
  const { isAuthenticated, user } = useAuth();
  const { catalogue, error } = useShopCatalogue(user?.id);
  const sampleImage = useShopSample();

  return (
    <>
      <AppPageHead route={SHOP_PAGE_URL} />
      {/* As wide as the bucket list page's cards (19 Dec 2026, the user's wish: "a little wider") */}
      <AppPageShell width={SHOP_WIDTH} mainProps={{ 'aria-labelledby': 'shop-page-heading' }}>
        <PageTitleCard
          page='Print shop'
          title='Your travels, printed'
          headingId='shop-page-heading'
          subtitle='Your own photos as posters, framed posters, canvases, mugs and postcards, printed for you and posted anywhere in the world. A lovely present for the people back home.'
        />
        <InlineAlert>{error}</InlineAlert>
        {catalogue && !catalogue.open ? (
          <PageNote role='status' data-shop-closed=''>
            The shop isn’t taking orders yet. You can try your photos on everything meanwhile.
          </PageNote>
        ) : null}
        <ul className='grid gap-6 sm:grid-cols-2 lg:grid-cols-3' aria-label='What we print'>
          {SHOP_PRODUCTS.map((product, index) => {
            const priced = catalogueProduct(catalogue, product.key);
            const variant = product.variants[0];
            const printFile = priced?.variants?.find((v) => v.id === variant.id)?.printFile ?? null;
            const price = fromPrice(priced);
            return (
              <li key={product.key} className='grid' data-shop-product={product.key}>
                {/* Laid out alike (19 Dec 2026, the user's wish: "always matching"): every
                    product in a white box of one shape, so the buttons and words start level
                    across a row, and the price at the card's foot */}
                <PaperCard
                  strip
                  as='article'
                  title={product.name}
                  titleId={`shop-${product.key}-title`}
                  headingLevel={2}
                  kicker={ticketNumber(index)}
                  className='grid-rows-[auto_1fr]'
                  bodyClassName='gap-4 grid-rows-[auto_1fr_auto]'
                >
                  <Link to={shopProductPath(product.key)} className='grid gap-3' aria-describedby={`shop-${product.key}-blurb`}>
                    <span className='relative block aspect-[4/5] overflow-hidden rounded-md bg-photo-white shadow-lift-sm' data-shop-picture-box=''>
                      <ShopPreview
                        source={sampleImage}
                        product={product}
                        variant={variant}
                        printFile={printFile}
                        orientation={product.key === 'postcard' ? 'landscape' : 'portrait'}
                        layout={product.layouts ? 'wrap' : null}
                        label={`A ${product.name.toLowerCase()} with a sample photo`}
                        fill
                      />
                    </span>
                    <span className='btn-poster text-center'>Try your photo</span>
                  </Link>
                  <p id={`shop-${product.key}-blurb`}>{PRODUCT_WORDS[product.key]?.blurb}</p>
                  {price !== null ? (
                    // The price on the ticket's stub (19 Dec 2026, the user's wish: "just needs a
                    // tiny bit of the sites style"): torn off along a dashed line across the whole
                    // card, punched at both ends, "From" in gold over the price, and a barcode
                    <div
                      className='relative -mx-6 grid grid-cols-[minmax(0,1fr)_auto] items-end gap-4 border-t border-dashed border-atlas-gold-muted px-6 pt-5 sm:-mx-8 sm:px-8'
                      data-shop-stub=''
                    >
                      <span aria-hidden='true' data-shop-notch='' className={`${NOTCH} -left-2.5`} />
                      <span aria-hidden='true' data-shop-notch='' className={`${NOTCH} -right-2.5`} />
                      <p className='grid' data-shop-from={price}>
                        <span className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>From </span>
                        <span className='text-2xl font-bold leading-tight text-atlas-title'>{formatPence(price, catalogue?.currency)}</span>
                      </p>
                      <span aria-hidden='true' data-barcode='' className='atlas-barcode h-10 w-14' />
                    </div>
                  ) : null}
                </PaperCard>
              </li>
            );
          })}
        </ul>
        <PaperCard strip title='How it works' titleId='shop-how-title'>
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
