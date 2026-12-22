import React from 'react';
// Data
import { homeMembers } from '@/utils/data/homeData';
// Utils
import { homeQuote } from '@/utils/members/membersSay';
import { SHOWN_MEMBER_WORDS } from '@/utils/members/shownMemberWords';
// Components
import PricingQuote from '@/components/pricing/PricingQuote';
import HomeHeading from './HomeHeading';
// Styles: the Pricing page's tickets (.pricing-ticket)
import '@/styles/pricing.css';

// The most the section shows
const MOST = 3;

/**
 * What members say (21 Dec 2026, the user's wish: "a few reviews"): members' own quotes, the
 * Pricing page's own quote cards (components/pricing/PricingQuote.jsx; the same day, the user's
 * wish: they didn't match the Pricing page's): the quote mark and a barcode over the words, a tear
 * line punched at both ends, then who said it beside their plan's class stamp. Three to a row from
 * lg. Only real ones (utils/data/membersSayData.js; never made up, no rating markup: the SEO
 * playbook's M4), so nothing until there are some; the one the hero shows (homeQuote) isn't shown
 * twice. In development, while the file has nothing, the test site's samples. `quotes` is a prop for
 * the tests.
 */
function HomeQuotes({ quotes = SHOWN_MEMBER_WORDS.quotes }) {
  const inHero = homeQuote(quotes);
  const shown = quotes.filter((quote) => quote !== inHero).slice(0, MOST);
  if (!shown.length) return null;

  return (
    <section aria-labelledby='home-members-heading' data-home-members='' className='grid justify-items-center gap-10'>
      <HomeHeading id='home-members-heading' kicker='Members' title={homeMembers.title} centred />
      {/* The Pricing page's gaps, across and down */}
      <ul className='grid w-full gap-4 md:grid-cols-2 lg:grid-cols-3'>
        {shown.map((quote) => (
          <li key={`${quote.name}-${quote.words}`} data-home-quote=''>
            <PricingQuote quote={quote} />
          </li>
        ))}
      </ul>
    </section>
  );
}

export default HomeQuotes;
