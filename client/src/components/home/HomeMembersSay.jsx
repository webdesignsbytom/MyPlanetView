import React from 'react';
// Hooks
import useCommunityCounts from '@/hooks/useCommunityCounts';
// Utils
import { colouredInText, homeQuote, quoteByline } from '@/utils/members/membersSay';
import { SHOWN_MEMBER_WORDS } from '@/utils/members/shownMemberWords';

/**
 * Under the home page's button (docs/JOBS.md job 15): one member's quote, the one marked `home`
 * in utils/data/membersSayData.js (else the first), and how many countries members have coloured
 * in (docs/API.md "Community counts"). Nothing until each is real. The quote is in the first
 * render; the count arrives after it, so it's placed out of the flow (styles/home.css
 * `.home-count`), and moves nothing when it comes. In development, while the file has nothing,
 * the test site's samples (utils/members/shownMemberWords.js). `quotes` is a prop for the tests.
 */
export default function HomeMembersSay({ quotes = SHOWN_MEMBER_WORDS.quotes }) {
  const counts = useCommunityCounts();
  const quote = homeQuote(quotes);
  const colouredIn = counts?.countriesColouredIn ?? null;

  return (
    <>
      {quote ? (
        <figure className='home-quote' data-member-quote=''>
          <blockquote>
            <p>“{quote.words}”</p>
          </blockquote>
          <figcaption>{quoteByline(quote)}</figcaption>
        </figure>
      ) : null}
      {colouredIn !== null ? (
        <p className='home-count' data-community-count=''>
          {colouredInText(colouredIn)}
        </p>
      ) : null}
    </>
  );
}
