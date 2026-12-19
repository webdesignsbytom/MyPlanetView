import React from 'react';
// Icons
import { FiImage, FiMapPin, FiShare2 } from 'react-icons/fi';
// Data
import { pricingHero, pricingIntro } from '@/utils/data/pricingData';
import { pricingHeroPictures } from '@/utils/pricing/pricingPictures';
// Components
import Postmark from '@/components/common/Postmark';
import PageHero, { HERO_POSTMARK_LEFT, HERO_POSTMARK_RIGHT } from '@/components/common/PageHero';

const HIGHLIGHT_ICONS = { map: FiMapPin, photos: FiImage, share: FiShare2 };

/**
 * The Pricing page's top (19 Dec 2026, the user's design and wish: "use a photo in a frame like
 * we do on the about page"): the About page's own top (PageHero): the site's name between gold
 * lines, the page's one h1 ("Choose your travel plan"), a gold swash, a line in italics and the
 * words (#pricing-subtitle, the page's description), then two photos on deckle-edged prints, a
 * mountain and a beach (public domain and CC0, so no credit line: utils/pricing/pricingPictures.js),
 * under a brown "Boarding pass" postmark and a red "Travel plans" one; then three things every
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
            <Postmark id='pricing-postmark-pass' top='BOARDING' bottom='PASS' className={`postmark-brown ${HERO_POSTMARK_LEFT}`} data-pricing-postmark='pass' />
            <Postmark id='pricing-postmark-plans' top='TRAVEL' bottom='PLANS' waves className={`postmark-red ${HERO_POSTMARK_RIGHT}`} data-pricing-postmark='plans' />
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
