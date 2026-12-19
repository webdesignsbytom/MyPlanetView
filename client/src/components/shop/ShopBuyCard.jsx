import React from 'react';
// Icons: Feather's, as the site's newer pages
import { FiGlobe, FiLock, FiPrinter } from 'react-icons/fi';
// Components
import PaperCard from '@/components/common/PaperCard';
import GoldSwash from '@/components/common/GoldSwash';
// Utils
import { formatPence } from '@/utils/shop/shopRules';
import { FRAME_WORDS } from '@/utils/shop/shopWords';
import { PRICE_NOTE, SHOP_PROMISES } from '@/utils/shop/shopProductPage';

const PROMISE_ICONS = { made: FiPrinter, posted: FiGlobe, private: FiLock };

// A punched half-circle where the header's tear line meets the card's edge, showing the page's
// ground with a gold rim, as the shop page's cards and the pricing tickets; the card clips it
const NOTCH = 'absolute -bottom-2.5 z-10 size-5 rounded-full border border-atlas-gold atlas-leather';

/**
 * A product's buying card (19 Dec 2026, the user's wish: "the style of these item pages needs
 * updating to match the site ... there is no pricing data. its missing all the good stuff a
 * product page needs"): a ticket, its top the shop's kicker and number, the product's name (the
 * page's h1, `headingId`) over the gold swash, what it is, then the price of the size chosen
 * (`variant`, `pricePence` in `currency`; data-shop-price) with what it covers (PRICE_NOTE) and a
 * barcode, and the shop's promises; torn off along a dashed line punched at both ends, then its
 * choices (`children`).
 */
function ShopBuyCard({ product, number, blurb, variant, pricePence = null, currency, headingId, children }) {
  const sizeWords = [variant?.size, variant?.frame ? `${FRAME_WORDS[variant.frame] ?? variant.frame} frame` : null].filter(Boolean).join(', ');

  return (
    <PaperCard
      aria-labelledby={headingId}
      data-shop-buy=''
      bodyClassName='gap-5'
      header={
        <header className='relative grid gap-4 border-b border-dashed border-atlas-gold-muted px-6 pb-6 pt-7 sm:px-8'>
          <p className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{`Print shop · ${number}`}</p>
          <div className='grid justify-items-start gap-2'>
            <h1 id={headingId} className='text-4xl font-bold uppercase leading-tight tracking-wide text-atlas-title sm:text-5xl'>
              {product.name}
            </h1>
            <GoldSwash className='h-3 w-44 text-atlas-gold' />
          </div>
          <p className='leading-relaxed'>{blurb}</p>
          {Number.isFinite(pricePence) ? (
            <div className='grid grid-cols-[minmax(0,1fr)_auto] items-end gap-4' data-shop-price={pricePence}>
              <p className='grid gap-0.5'>
                <span className='text-sm font-semibold text-atlas-gold' data-shop-price-size=''>
                  {sizeWords}
                </span>
                <span className='text-4xl font-bold leading-tight text-atlas-title' data-shop-price-value=''>
                  {formatPence(pricePence, currency)}
                </span>
              </p>
              <span aria-hidden='true' data-barcode='' className='atlas-barcode h-12 w-16' />
            </div>
          ) : null}
          <p className='text-sm text-atlas-muted' data-shop-price-note=''>
            {PRICE_NOTE}
          </p>
          <ul className='grid gap-3 sm:grid-cols-3' aria-label='Every order' data-shop-promises=''>
            {SHOP_PROMISES.map(({ key, label }) => {
              const Icon = PROMISE_ICONS[key];
              return (
                <li key={key} className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 text-sm' data-shop-promise={key}>
                  <span aria-hidden='true' className='grid size-8 place-items-center rounded-full border border-atlas-gold-muted text-atlas-gold'>
                    <Icon className='size-4' />
                  </span>
                  <span>{label}</span>
                </li>
              );
            })}
          </ul>
          <span aria-hidden='true' data-shop-notch='' className={`${NOTCH} -left-2.5`} />
          <span aria-hidden='true' data-shop-notch='' className={`${NOTCH} -right-2.5`} />
        </header>
      }
    >
      {children}
    </PaperCard>
  );
}

export default ShopBuyCard;
