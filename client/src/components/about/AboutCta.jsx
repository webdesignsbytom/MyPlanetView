import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { aboutCta } from '@/utils/data/aboutData';
// Components
import CallToAction from '@/components/common/CallToAction';

/**
 * The About page's closing banner: sign up, or once signed in, back to your map. Since 20 Dec 2026
 * (the user's wish) every page's banner back to the map is the same ticket, a compass on an old map
 * on its right (common/CallToAction).
 */
function AboutCta() {
  const { user } = useAuth();
  const signedIn = Boolean(user);

  return (
    <CallToAction
      headingId='about-cta-title'
      title={signedIn ? aboutCta.signedInTitle : aboutCta.title}
      text={signedIn ? aboutCta.signedInText : aboutCta.text}
      link={{
        to: signedIn ? MAP_PAGE_URL : SIGN_UP_PAGE_URL,
        label: signedIn ? 'Open your map' : 'Start your map',
        description: signedIn ? 'your My Planet View map' : 'Sign up for a free My Planet View map',
      }}
    />
  );
}

export default AboutCta;
