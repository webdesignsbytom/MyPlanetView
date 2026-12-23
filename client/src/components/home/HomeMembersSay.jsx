import React from 'react';
// Hooks
import useCommunityCounts from '@/hooks/useCommunityCounts';
// Utils
import { colouredInText, homeQuote, quoteByline } from '@/utils/members/membersSay';
import { SHOWN_MEMBER_WORDS } from '@/utils/members/shownMemberWords';

/**
 * Under the home page's buttons (docs/JOBS.md job 15; components/home/HomeHero.jsx): one member's
 * quote, the one marked `home` in utils/data/membersSayData.js (else the first), and how many
 * countries members have coloured in (docs/API.md "Community counts"). Nothing until each is real.
 * In the band's colours (the --ground-* tokens), in from the page's edge on a phone as the words
 * above. The quote is in the first render; the count arrives after it, so it hangs under the
 * words, out of the flow (their column is `relative`), and moves nothing when it comes. In
 * development, while the file has nothing, the test site's samples (utils/members/
 * shownMemberWords.js). `quotes` is a prop for the tests.
 */
export default function HomeMembersSay({ quotes = SHOWN_MEMBER_WORDS.quotes }) {
  const counts = useCommunityCounts();
  const quote = homeQuote(quotes);
  const colouredIn = counts?.countriesColouredIn ?? null;

  return (
    <>
      {quote ? (
        <figure className='home-quote ground-inset grid max-w-md gap-1.5' data-member-quote=''>
          <blockquote>
            <p className='text-balance text-lg italic leading-snug text-ground-ink'>“{quote.words}”</p>
          </blockquote>
          <figcaption className='text-sm font-semibold tracking-wide text-ground-gold'>{quoteByline(quote)}</figcaption>
        </figure>
      ) : null}
      {colouredIn !== null ? (
        <p className='home-count ground-inset absolute inset-x-0 top-full pt-3 text-sm font-semibold tracking-wide text-ground-gold' data-community-count=''>
          {colouredInText(colouredIn)}
        </p>
      ) : null}
    </>
  );
}
