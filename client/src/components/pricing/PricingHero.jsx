import React from 'react';
// Icons
import { FiImage, FiMapPin, FiShare2 } from 'react-icons/fi';
// Data
import { pricingHero, pricingIntro } from '@/utils/data/pricingData';
import { pricingHeroPictures } from '@/utils/pricing/pricingPictures';
// Components
import Postmark from '@/components/common/Postmark';
import PageHero, { HERO_POSTMARK_FEET, HERO_POSTMARK_LEFT_INWARD, HERO_POSTMARK_RIGHT_INWARD } from '@/components/common/PageHero';

const HIGHLIGHT_ICONS = { map: FiMapPin, photos: FiImage, share: FiShare2 };

// "All aboard" in the middle of the left print's top edge, half over it, its wavy lines running
// off to the right (20 Dec 2026, the user's wish: "center the one of the top left half way over
// the first image. center on the top of the image ... with wavy lines"): its ring, the first third
// of its width, put on that edge's middle by the translate (PageHero's left print: from sm 9% in,
// 44% wide, 8% down; on a phone at the left, 58% wide, 4% down)
const ON_TOP_MARK = 'absolute left-[29%] top-[4%] block h-auto w-[21%] -translate-x-1/3 -translate-y-1/2 -rotate-[8deg] sm:left-[31%] sm:top-[8%] sm:w-[15%]';

/**
 * The Pricing page's top (19 Dec 2026, the user's design and wish: "use a photo in a frame like
 * we do on the about page"): the About page's own top (PageHero): the site's name between gold
 * lines, the page's one h1 ("Choose your travel plan"), a gold swash, a line in italics and the
 * words (#pricing-subtitle, the page's description), then two photos on deckle-edged prints, a
 * mountain and a beach (public domain and CC0, so no credit line: utils/pricing/pricingPictures.js),
 * under a brown "Boarding pass" postmark and a red "Travel plans" one (on phones moved in
 * diagonally towards the prints, as About's: 20 Dec 2026, the user's wish), and since the same day
 * (the user's wish: "need 2 more stamps") a green "All aboard" with a train and wavy lines in the
 * middle of the left print's top edge, and a blue "Bon voyage" with a ship across their feet; then
 * three things every
 * plan does, each with its icon. On the page's ground, so in its colours (light and dark mode).
 */
function PricingHero() {
  return (
    <div className='grid gap-6'>
      <PageHero
        name='pricing'
        className='pricing-paper'
        headingId='pricing-title'
        kicker={pricingHero.kicker}
        title={pricingHero.title}
        titleSize='medium'
        tagline={pricingHero.tagline}
        intro={pricingIntro}
        introId='pricing-subtitle'
        pictures={pricingHeroPictures()}
        postmarks={
          <>
            <Postmark id='pricing-postmark-pass' top='BOARDING' bottom='PASS' className={`postmark-brown ${HERO_POSTMARK_LEFT_INWARD}`} data-pricing-postmark='pass' />
            <Postmark id='pricing-postmark-plans' top='TRAVEL' bottom='PLANS' waves className={`postmark-red ${HERO_POSTMARK_RIGHT_INWARD}`} data-pricing-postmark='plans' />
            <Postmark id='pricing-postmark-aboard' top='ALL' bottom='ABOARD' middle='train' waves className={`postmark-green ${ON_TOP_MARK}`} data-pricing-postmark='aboard' />
            <Postmark id='pricing-postmark-voyage' top='BON' bottom='VOYAGE' middle='ship' className={`postmark-blue ${HERO_POSTMARK_FEET}`} data-pricing-postmark='voyage' />
          </>
        }
      />
      <ul className='pricing-paper ground-inset grid justify-center gap-3 sm:grid-cols-[repeat(3,auto)] sm:gap-12' data-pricing-highlights=''>
        {pricingHero.highlights.map(({ id, text }) => {
          const Icon = HIGHLIGHT_ICONS[id];
          return (
            <li key={id} className='grid grid-cols-[auto_auto] items-center justify-center gap-3 italic'>
              <span aria-hidden='true' className='text-2xl text-ground-gold'>
                {Icon ? <Icon /> : null}
              </span>
              <span>{text}</span>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

export default PricingHero;
