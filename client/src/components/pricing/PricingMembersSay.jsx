import React from 'react';
// Hooks
import useCommunityCounts from '@/hooks/useCommunityCounts';
// Components
import AppAnchor from '@/components/common/AppAnchor';
import PaperCard from '@/components/common/PaperCard';
import PricingQuote from './PricingQuote';
import PricingReview from './PricingReview';
// Utils
import { colouredInText, reviewSiteLine } from '@/utils/members/membersSay';
import { SHOWN_MEMBER_WORDS } from '@/utils/members/shownMemberWords';

/**
 * Under the plans (docs/JOBS.md job 15): how many countries members have coloured in (docs/API.md
 * "Community counts"), then "What members say": the review site's rating, members' quotes and
 * their reviews (utils/data/membersSayData.js). Each part shows only once there's something
 * real: no quotes, reviews or review site, no card; a count below the server's minimum, no line.
 * In development, while the file has nothing, the test site's samples (utils/members/shownMemberWords.js).
 * The words are in the first render (the build saves them); the count arrives after it.
 * The lists are props for the tests; the page passes nothing.
 */
function PricingMembersSay({ quotes = SHOWN_MEMBER_WORDS.quotes, reviews = SHOWN_MEMBER_WORDS.reviews, site = SHOWN_MEMBER_WORDS.site }) {
  const counts = useCommunityCounts();
  const colouredIn = counts?.countriesColouredIn ?? null;
  const hasWords = quotes.length > 0 || reviews.length > 0 || Boolean(site);

  return (
    <>
      {colouredIn !== null ? (
        <p data-community-count='' className='text-center text-lg tracking-wide text-ground-title sm:text-xl'>
          {colouredInText(colouredIn)}
        </p>
      ) : null}
      {hasWords ? (
        <PaperCard title='What members say' titleId='pricing-members-heading' bodyClassName='gap-6' data-members-say=''>
          {site ? (
            <p data-review-site='' className='text-atlas-cream'>
              <AppAnchor href={site.url} target='_blank' className='underline hover:brightness-125'>
                {reviewSiteLine(site)}
                <span className='sr-only'> (opens in a new tab)</span>
              </AppAnchor>
            </p>
          ) : null}
          {quotes.length > 0 ? (
            <ul className='grid gap-4 md:grid-cols-2 lg:grid-cols-3'>
              {quotes.map((quote) => (
                <li key={`${quote.name}-${quote.words}`}>
                  <PricingQuote quote={quote} />
                </li>
              ))}
            </ul>
          ) : null}
          {reviews.length > 0 ? (
            <ul aria-label='Reviews' className='grid gap-4 md:grid-cols-2 lg:grid-cols-3'>
              {reviews.map((review) => (
                <li key={review.url}>
                  <PricingReview review={review} />
                </li>
              ))}
            </ul>
          ) : null}
        </PaperCard>
      ) : null}
    </>
  );
}

export default PricingMembersSay;
