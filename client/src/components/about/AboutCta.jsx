import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { aboutCta } from '@/utils/data/aboutData';
// Components
import CallToAction from '@/components/common/CallToAction';
import { CtaFlightPath, CtaMountains } from './AboutCtaArt';

/**
 * The About page's closing banner (17 Dec 2026, the user's design: "Start your map" in the middle
 * of a navy banner, gold mountains on its left and a plane climbing away on its right): sign up,
 * or once signed in, back to your map.
 */
function AboutCta() {
  const { user } = useAuth();
  const signedIn = Boolean(user);

  return (
    <CallToAction
      headingId='about-cta-title'
      title={signedIn ? aboutCta.signedInTitle : aboutCta.title}
      text={signedIn ? aboutCta.signedInText : aboutCta.text}
      centred
      art={<CtaMountains className='block h-auto w-full text-atlas-gold' />}
      ornament={<CtaFlightPath className='block h-auto w-full text-atlas-gold' />}
      link={{
        to: signedIn ? MAP_PAGE_URL : SIGN_UP_PAGE_URL,
        label: signedIn ? 'Open your map' : 'Start your map',
        description: signedIn ? 'Go to your My Planet View map' : 'Sign up for a free My Planet View map',
      }}
    />
  );
}

export default AboutCta;
