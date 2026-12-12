import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Components
import CallToAction from '@/components/common/CallToAction';

// The daily landmark's closing call to action: start a map, or once signed in, open yours.
// The first render is signed out, as the pre-rendered page is.
function DailyCta() {
  const { user } = useAuth();

  return (
    <CallToAction
      headingId='daily-cta-heading'
      title='Collect the ones you’ve seen'
      text='Colour in the countries you’ve been to, tick the landmarks you’ve stood at and fill a passport with stamps. It’s free to start.'
      link={{ to: user ? MAP_PAGE_URL : SIGN_UP_PAGE_URL, label: user ? 'Open your map' : 'Start your map' }}
    />
  );
}

export default DailyCta;
