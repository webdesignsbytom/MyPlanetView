import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { ACCOUNT_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { pricingCta } from '@/utils/data/pricingData';
import { pricingPicture } from '@/utils/pricing/pricingPictures';
// Components
import CallToAction from '@/components/common/CallToAction';

// The closing call to action (19 Dec 2026, the user's design: "Start mapping your world today", Ha
// Long Bay on its right): sign up, or once signed in, your plan on the account page. Since 20 Dec
// 2026 (the user's wish) the ticket every page's closing banner is (common/CallToAction), keeping its
// own photo, as its button goes to the plans, not the map. The first render is signed out, as the
// pre-rendered page is.
function PricingCta() {
  const { user } = useAuth();

  return (
    <CallToAction
      headingId='pricing-cta-heading'
      title={pricingCta.title}
      text={pricingCta.text}
      picture={pricingPicture('banner')}
      link={{ to: user ? ACCOUNT_PAGE_URL : SIGN_UP_PAGE_URL, label: user ? 'See your plan' : 'Start your map' }}
    />
  );
}

export default PricingCta;
