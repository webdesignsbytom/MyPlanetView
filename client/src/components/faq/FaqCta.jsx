import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, PRICING_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { faqCta } from '@/utils/data/faqData';
// Utils
import { faqBannerPicture } from '@/utils/faq/faqPictures';
// Components
import CallToAction from '@/components/common/CallToAction';
import CompassRose from '@/components/common/CompassRose';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';

/**
 * The FAQ's foot (3 Dec 2026, the user's wish: signing up and the plans at the bottom; since
 * 17 Dec 2026, the user's design, a navy card with a mountain lake fading in on its left and a
 * gold compass rose on its right): the pages' closing call to action, to sign up (or open your map
 * once signed in) and to compare the plans. The first render is signed out, as the pre-rendered
 * page is. "Still have a question?" is beside the questions (FaqContactCard).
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
        link={user ? { to: MAP_PAGE_URL, label: 'Open your map' } : { to: SIGN_UP_PAGE_URL, label: 'Start your map, free' }}
        secondLink={{ to: PRICING_PAGE_URL, label: 'Compare the plans' }}
        picture={faqBannerPicture()}
        ornament={<CompassRose className='size-28 text-atlas-gold' />}
      />
    </div>
  );
}

export default FaqCta;
