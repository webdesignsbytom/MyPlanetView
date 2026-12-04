import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { homeCta } from '@/utils/data/homeData';
// Components
import CallToAction from '@/components/common/CallToAction';

// The closing call to action, the last part of How it works (so no box of its own): sign up,
// or open your map once signed in.
function HowItWorksCta() {
  const { user } = useAuth();
  const signedIn = Boolean(user);

  return (
    <CallToAction
      headingId='how-cta-title'
      title={homeCta.title}
      text={homeCta.text}
      framed={false}
      link={{
        to: signedIn ? MAP_PAGE_URL : SIGN_UP_PAGE_URL,
        label: signedIn ? 'Open your map' : 'Start your map',
        description: signedIn ? 'Go to your My Planet View map' : 'Sign up for a free My Planet View map',
      }}
    />
  );
}

export default HowItWorksCta;
