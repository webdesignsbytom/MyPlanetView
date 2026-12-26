import React from 'react';
// Hooks
import useCommunityCounts from '@/hooks/useCommunityCounts';
// Components
import AppAnchor from '@/components/common/AppAnchor';
import PricingQuote from './PricingQuote';
import PricingReview from './PricingReview';
import PricingHeading from './PricingHeading';
// Utils
import { colouredInText, reviewSiteLine } from '@/utils/members/membersSay';
import { SHOWN_MEMBER_WORDS } from '@/utils/members/shownMemberWords';

/**
 * Under the plans (docs/history/HISTORY.md job 15): how many countries members have coloured in (docs/API.md
 * "Community counts"), then "What members say": the review site's rating, members' quotes and
 * their reviews (utils/data/membersSayData.js). Each part shows only once there's something
 * real: no quotes, reviews or review site, no card; a count below the server's minimum, no line.
 * In development, while the file has nothing, the test site's samples (utils/members/shownMemberWords.js).
 * The words are in the first render (the build saves them); the count arrives after it.
 * The lists are props for the tests; the page passes nothing.
 * Since 19 Dec 2026 (the user's design) its heading is on the page between gold lines and each
 * quote and review a card of its own, three to a row from lg.
 */
function PricingMembersSay({ quotes = SHOWN_MEMBER_WORDS.quotes, reviews = SHOWN_MEMBER_WORDS.reviews, site = SHOWN_MEMBER_WORDS.site }) {
  const counts = useCommunityCounts();
  const colouredIn = counts?.countriesColouredIn ?? null;
  const hasWords = quotes.length > 0 || reviews.length > 0 || Boolean(site);

  // Nothing to show takes no room on the page (its parts' gap)
  if (colouredIn === null && !hasWords) return null;

  return (
    <div className='grid gap-8'>
      {colouredIn !== null ? (
        <p data-community-count='' className='ground-inset text-center text-lg tracking-wide text-ground-title sm:text-xl'>
          {colouredInText(colouredIn)}
        </p>
      ) : null}
      {hasWords ? (
        <section aria-labelledby='pricing-members-heading' className='grid gap-8' data-members-say=''>
          <PricingHeading id='pricing-members-heading' title='What members say' />
          {site ? (
            <p data-review-site='' className='pricing-paper ground-inset text-center'>
              <AppAnchor href={site.url} target='_blank' className='inline-block py-0.5 underline hover:brightness-125'>
                {reviewSiteLine(site)}
                <span className='sr-only'> (opens in a new tab)</span>
              </AppAnchor>
            </p>
          ) : null}
          {quotes.length > 0 || reviews.length > 0 ? (
            // The cards' own gap, across and down, and the same between the quotes and the reviews
            <div className='grid gap-4'>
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
            </div>
          ) : null}
        </section>
      ) : null}
    </div>
  );
}

export default PricingMembersSay;
