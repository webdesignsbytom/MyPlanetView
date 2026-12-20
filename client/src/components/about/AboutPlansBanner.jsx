import React from 'react';
// Constants
import { PRICING_PAGE_URL } from '@/utils/constants/routes';
// Data
import { aboutPlans } from '@/utils/data/aboutData';
import { plansPicture } from '@/utils/about/aboutPictures';
// Components
import CallToAction from '@/components/common/CallToAction';

/**
 * The banner to the plans (19 Dec 2026, the user's wish: "a cta to the pricing page that looks
 * cool like this start your map example"). Since 20 Dec 2026 (the user's wish: "make it match the
 * style more") a ticket, as "What you can keep" and "Who it is for" above it: its kicker and h2,
 * a dashed line under them running across to the photo's part, then its words, the burgundy button
 * and (from sm) a barcode; the photo (a traveller at an airport's departure boards,
 * utils/about/aboutPictures.js; its licence asks for no credit) in its own part on the right from
 * lg, across the top on a phone. Since the same day every page's closing banner is this ticket
 * (common/CallToAction, the user's wish), so it's drawn by that, its marks `data-about-plans…`.
 * After "Who it is for", as the plans follow from the kind of map.
 */
function AboutPlansBanner() {
  return (
    <CallToAction
      name='about-plans'
      headingId='about-plans-title'
      kicker={aboutPlans.kicker}
      title={aboutPlans.title}
      text={aboutPlans.text}
      link={{ to: PRICING_PAGE_URL, label: aboutPlans.link }}
      picture={{ ...plansPicture(), position: '50% 35%' }}
    />
  );
}

export default AboutPlansBanner;
