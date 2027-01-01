import React from 'react';
// Components
import AppAnchor from '@/components/common/AppAnchor';
import { AFTER_TEAR, TearLine } from './TicketParts';
// Utils
import { reviewByline, starWords } from '@/utils/members/membersSay';
import useUsDates from '@/hooks/useUsDates';

const STARS = [1, 2, 3, 4, 5];

/**
 * A member's review on the Pricing page, as posted on a review site (utils/data/membersSayData.js):
 * their stars, their words, and who and where, linked to the review itself. Since 20 Dec 2026 (the
 * user's wish: "into our cool style and ticket theme") one of the page's tickets
 * (styles/pricing.css .pricing-ticket, navy in light mode and cream in dark): the stars in gold and
 * a barcode over the words, then a tear line punched at both ends and the stub with the link. The
 * words take the room, so the stubs of a row's tickets line up.
 */
function PricingReview({ review }) {
  const us = useUsDates();
  return (
    <figure data-member-review={review.rating} className='pricing-ticket relative grid h-full grid-rows-[1fr_auto] overflow-hidden rounded-2xl text-atlas-cream'>
      <div className='grid content-start gap-4 px-6 pb-6 pt-6 sm:px-7'>
        <p className='grid grid-cols-[auto_auto] items-center justify-between gap-4 text-xl leading-none text-atlas-gold'>
          <span aria-hidden='true' className='tracking-widest'>
            {STARS.map((star) => (star <= review.rating ? '★' : '☆')).join('')}
          </span>
          <span className='sr-only'>{starWords(review.rating)}</span>
          <span aria-hidden='true' data-barcode='' className='atlas-barcode h-8 w-12' />
        </p>
        <blockquote className='leading-relaxed'>
          <p>{review.words}</p>
        </blockquote>
      </div>
      <figcaption className={`${AFTER_TEAR} grid px-6 py-4 text-sm text-atlas-gold sm:px-7`}>
        <TearLine />
        <AppAnchor href={review.url} target='_blank' className='py-0.5 underline hover:brightness-125'>
          {reviewByline(review, { us })}
          <span className='sr-only'> (opens in a new tab)</span>
        </AppAnchor>
      </figcaption>
    </figure>
  );
}

export default PricingReview;
