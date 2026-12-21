import React, { useState } from 'react';
// Icons
import { FiCheck } from 'react-icons/fi';
// Constants
import { SHOP_ORDERS_PAGE_URL } from '@/utils/constants/routes';
// Components
import PaperCard from '@/components/common/PaperCard';
import AppLink from '@/components/common/AppLink';
import LinedKicker from '@/components/common/LinedKicker';
import FaqItem from '@/components/faq/FaqItem';
// Utils
import { formatPence } from '@/utils/shop/shopRules';
import { NOT_AVAILABLE } from '@/utils/shop/shopWords';
import { frameHeading, priceRows, productDetails, shopQuestions } from '@/utils/shop/shopProductPage';
// Styles: the FAQ page's cards and questions
import '@/styles/faq.css';

// Each question's own id, `faq-` first as the FAQ page's are (an ad blocker's page rules can hide
// an element by the start of its id)
const questionId = (id) => `faq-shop-${id}`;

/**
 * Under a product's photo and buying card (19 Dec 2026, the user's wish: "its missing all the good
 * stuff a product page needs"): "Sizes and prices", every size with its price for one (a framed
 * poster's by frame; the one chosen, `variantId`, marked; one Printful doesn't make said so;
 * data-shop-price-table), beside "What you get" (productDetails, each with a gold tick;
 * data-shop-details); then the product's questions in the FAQ page's card and rows, one answer
 * open at a time (data-shop-questions).
 */
function ShopProductDetails({ product, catalogueProduct, variantId, currency }) {
  const { frames, rows } = priceRows(product, catalogueProduct);
  const questions = shopQuestions(product);
  const [openId, setOpenId] = useState(null);
  const toggle = (id) => setOpenId((open) => (open === id ? null : id));
  const priceText = (pence) => (pence === null ? NOT_AVAILABLE : formatPence(pence, currency));

  return (
    <>
      <div className='grid items-start gap-6 lg:grid-cols-2'>
        <PaperCard strip title='Sizes and prices' titleId='shop-prices-title' kicker='For one, before postage' data-shop-price-table=''>
          <table className='w-full border-collapse text-left text-sm sm:text-base'>
            <caption className='sr-only'>{`${product.name} sizes and their prices for one, before postage`}</caption>
            <thead>
              <tr className='border-b border-atlas-gold-muted text-2xs uppercase tracking-xl text-atlas-gold'>
                <th scope='col' className='py-2 pr-3 font-bold'>
                  Size
                </th>
                {frames.length ? (
                  frames.map((frame) => (
                    <th key={frame} scope='col' className='px-1 py-2 text-right font-bold sm:px-2'>
                      {frameHeading(frame)}
                    </th>
                  ))
                ) : (
                  <th scope='col' className='py-2 pl-3 text-right font-bold'>
                    Price
                  </th>
                )}
              </tr>
            </thead>
            <tbody>
              {rows.map(({ size, cells }) => {
                const chosen = cells.some((cell) => cell.variantId === variantId);
                return (
                  <tr
                    key={size}
                    className={`border-b border-dashed border-atlas-gold-muted/50 ${chosen ? 'bg-atlas-raised' : ''}`}
                    data-shop-price-row={size}
                    data-chosen={chosen ? 'true' : undefined}
                  >
                    <th scope='row' className='min-w-24 py-2.5 pl-2 pr-2 font-semibold sm:pr-3'>
                      {size}
                      {chosen ? <span className='sr-only'> (chosen)</span> : null}
                    </th>
                    {cells.map((cell) => (
                      <td
                        key={cell.variantId}
                        className={`whitespace-nowrap px-1 py-2.5 text-right tabular-nums sm:px-2 ${cell.pricePence === null ? 'text-xs text-atlas-muted' : ''} ${cell.variantId === variantId ? 'font-bold text-atlas-title' : ''}`}
                      >
                        {priceText(cell.pricePence)}
                      </td>
                    ))}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </PaperCard>

        <PaperCard strip title='What you get' titleId='shop-details-title' data-shop-details=''>
          <ul className='grid gap-3'>
            {productDetails(product).map((line) => (
              <li key={line} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3'>
                <span aria-hidden='true' className='grid size-6 place-items-center rounded-full bg-atlas-gold text-atlas-deep'>
                  <FiCheck className='size-3.5' strokeWidth={3} />
                </span>
                <span>{line}</span>
              </li>
            ))}
          </ul>
        </PaperCard>
      </div>

      <section aria-labelledby='shop-questions-heading' className='faq-card grid content-start gap-6 px-4 py-8 sm:px-10 sm:py-10' data-shop-questions=''>
        <header className='grid justify-items-start gap-3 px-1 sm:px-0'>
          <LinedKicker size='small' className='text-atlas-gold'>
            {`${questions.length} questions`}
          </LinedKicker>
          <h2 id='shop-questions-heading' className='text-3xl font-bold leading-tight sm:text-4xl'>
            Questions about ordering
          </h2>
          <p className='faq-muted max-w-prose leading-relaxed'>Postage, presents, photos and what happens after you pay, answered.</p>
        </header>
        <div className='grid gap-3'>
          {questions.map(({ id, question, answer }) => (
            <div key={id} data-shop-question={id} className='grid'>
              <FaqItem id={questionId(id)} question={question} answer={answer} isOpen={openId === questionId(id)} onToggle={toggle} />
            </div>
          ))}
        </div>
        <p className='px-1 leading-relaxed sm:px-0'>
          Ordered already? <AppLink to={SHOP_ORDERS_PAGE_URL} label='See your orders' />
        </p>
      </section>
    </>
  );
}

export default ShopProductDetails;
