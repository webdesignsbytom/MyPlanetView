import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Utils
import { usaLandmarksPicture } from '@/utils/layout/backToMapPhoto';
// Components
import CallToAction from '@/components/common/CallToAction';

// The daily landmark's closing call to action: start a map, or once signed in, open yours.
// The first render is signed out, as the pre-rendered page is. Its picture is the United States'
// map with its landmark models (21 Dec 2026, the user's wish), not the other banners' world map.
function DailyCta() {
  const { user } = useAuth();

  return (
    <CallToAction
      headingId='daily-cta-heading'
      title='Collect the ones you’ve seen'
      text='Colour in the countries you’ve been to, tick the landmarks you’ve stood at and fill a passport with stamps. It’s free to start.'
      link={{ to: user ? MAP_PAGE_URL : SIGN_UP_PAGE_URL, label: user ? 'Open your map' : 'Start your map' }}
      picture={usaLandmarksPicture()}
    />
  );
}

export default DailyCta;
