import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, PRICING_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { faqCta } from '@/utils/data/faqData';
// Components
import CallToAction from '@/components/common/CallToAction';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';

/**
 * The FAQ's foot (3 Dec 2026, the user's wish: signing up and the plans at the bottom): the pages'
 * closing banner, to sign up (or open your map once signed in) and to compare the plans. Since
 * 20 Dec 2026 (the user's wish) every page's banner back to the map is the same ticket, a compass on
 * an old map on its right (common/CallToAction). The first render is signed out, as the
 * pre-rendered page is. "Still have a question?" is beside the questions (FaqContactCard).
 */
function FaqCta() {
  const { user } = useAuth();

  return (
    // Set well apart from the questions (the user's wish)
    <div className={`grid pt-10 sm:pt-16 ${UNDER_HERO_WIDTH}`} data-faq-cta=''>
      <CallToAction
        headingId='faq-cta-heading'
        title={user ? faqCta.signedInTitle : faqCta.title}
        text={user ? faqCta.signedInText : faqCta.text}
        // Short, so the two fit side by side on one line each (21 Dec 2026, the user's wish:
        // "Open your map" wrapped onto two lines); signed out "Start your free map" (the same day,
        // the user's wish: it said "Start your map, free")
        link={user ? { to: MAP_PAGE_URL, label: 'Open map' } : { to: SIGN_UP_PAGE_URL, label: 'Start your free map' }}
        secondLink={{ to: PRICING_PAGE_URL, label: 'Compare plans' }}
      />
    </div>
  );
}

export default FaqCta;
