import React from 'react';
// Icons
import { FiImage, FiMapPin, FiShare2 } from 'react-icons/fi';
// Data
import { pricingHero, pricingIntro } from '@/utils/data/pricingData';
import { pricingHeroPictures } from '@/utils/pricing/pricingPictures';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';
import Postmark from '@/components/common/Postmark';
import PageHero, { HERO_POSTMARK_LEFT_INWARD } from '@/components/common/PageHero';

const HIGHLIGHT_ICONS = { map: FiMapPin, photos: FiImage, share: FiShare2 };

// Two of the map loading screen's country stamps (22 Dec 2026, the user's wish: "a combination of
// these country stamps and the little stamps", in "All aboard"'s and "Bon voyage"'s places), each
// its print's country. China's, for Fanjingshan, in the middle of the left print's top edge, half
// over it (20 Dec 2026, the user's wish: "center the one of the top left half way over the first
// image"), put on that edge's middle by the translate (PageHero's left print: from sm 9% in, 44%
// wide, 8% down; on a phone at the left, 58% wide, 4% down); the United States', for Trunk Bay in
// its Virgin Islands, across the prints' feet. Half on the page, so in the cream ink in dark mode
// (.stamp-cream-in-dark)
// Beijing's a triangle, so the two city stamps differ (the United States' an oval with anchors) and
// the page has none of its band's shapes twice (23 Dec 2026, the user's wish)
const BEIJING = { ...LOADING_STAMPS.find((stamp) => stamp.code === 'CN'), shape: 'triangle', word: 'ARRIVAL' };
const CHINA_STAMP = 'absolute left-[29%] top-[4%] block h-auto w-[28%] -translate-x-1/2 -translate-y-1/2 sm:left-[31%] sm:top-[8%] sm:w-[18%]';
// "Travel plans" where every hero's right postmark goes on a phone (PageHero's
// HERO_POSTMARK_RIGHT_INWARD), and from sm higher, on the beach's sky and frame: green over the
// hills' trees it didn't read (23 Dec 2026)
export const PLANS_POSTMARK = 'absolute right-[7%] top-[8%] block h-auto w-[30%] sm:right-0 sm:top-[-11%] sm:w-[22%]';
const USA_STAMP = 'absolute bottom-[-3%] left-[41%] block h-auto w-[24%] sm:bottom-[-2%] sm:left-[44%] sm:w-[16%]';

/**
 * The Pricing page's top (19 Dec 2026, the user's design and wish: "use a photo in a frame like
 * we do on the about page"): the About page's own top (PageHero): the site's name between gold
 * lines, the page's one h1 ("Choose your travel plan"), a gold swash, a line in italics and the
 * words (#pricing-subtitle, the page's description), then two photos on deckle-edged prints, a
 * mountain and a beach (public domain and CC0, so no credit line: utils/pricing/pricingPictures.js),
 * under a blue "Boarding pass" postmark and a green "Travel plans" one (23 Dec 2026, the user's
 * wish; on phones moved in diagonally towards the prints, as About's: 20 Dec 2026), and China's and the
 * United States' country stamps (above); then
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
            <Postmark id='pricing-postmark-pass' top='BOARDING' bottom='PASS' className={`postmark-blue ${HERO_POSTMARK_LEFT_INWARD}`} data-pricing-postmark='pass' />
            <Postmark id='pricing-postmark-plans' top='TRAVEL' bottom='PLANS' waves className={`postmark-green ${PLANS_POSTMARK}`} data-pricing-postmark='plans' />
            <CountryStamp id='pricing-hero-stamp-cn' code='CN' stamp={BEIJING} ink='deep' rotate={-8} className={`stamp-cream-in-dark ${CHINA_STAMP}`} data-pricing-hero-stamp='CN' />
            <CountryStamp id='pricing-hero-stamp-us' code='US' ink='orange' rotate={8} className={`stamp-cream-in-dark ${USA_STAMP}`} data-pricing-hero-stamp='US' />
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
