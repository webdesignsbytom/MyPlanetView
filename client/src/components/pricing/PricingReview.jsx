import React from 'react';
// Components
import AppAnchor from '@/components/common/AppAnchor';
// Utils
import { reviewByline, starWords } from '@/utils/members/membersSay';

const STARS = [1, 2, 3, 4, 5];

/**
 * A member's review on the Pricing page, as posted on a review site (utils/data/membersSayData.js):
 * their stars, their words, and who and where, linked to the review itself.
 */
function PricingReview({ review }) {
  return (
    <figure data-member-review={review.rating} className='grid h-full content-start gap-3 rounded-xl border border-atlas-gold/40 bg-atlas-deep px-5 py-4'>
      <p className='text-lg leading-none text-atlas-gold-bright'>
        <span aria-hidden='true' className='tracking-widest'>
          {STARS.map((star) => (star <= review.rating ? '★' : '☆')).join('')}
        </span>
        <span className='sr-only'>{starWords(review.rating)}</span>
      </p>
      <blockquote className='leading-relaxed text-atlas-cream'>
        <p>{review.words}</p>
      </blockquote>
      <figcaption className='text-sm text-atlas-gold'>
        <AppAnchor href={review.url} target='_blank' className='underline hover:brightness-125'>
          {reviewByline(review)}
          <span className='sr-only'> (opens in a new tab)</span>
        </AppAnchor>
      </figcaption>
    </figure>
  );
}

export default PricingReview;
