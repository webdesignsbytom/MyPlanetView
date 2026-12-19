import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Components
import CallToAction from '@/components/common/CallToAction';
import { CtaFlightPath, CtaMountains } from '@/components/about/AboutCtaArt';

/**
 * "Start your map", at the foot of the country guides: sign up, or open your map once
 * signed in. The first render is signed out, as the pre-rendered page is. `named` is the
 * country as a sentence says it ("the United States"); none on the index. `picture` is a photo
 * for CallToAction to fade in at its side (the index's, 19 Dec 2026), none on a guide. `centred`
 * draws it as About's closing banner, the words in the middle with gold mountains and a plane
 * climbing away (a guide's, the same day: the guides' new look). `headingId` only for the design
 * lab, which draws it three times on one page.
 */
function CountryStartMap({ named, picture = null, centred = false, headingId = 'country-start-heading' }) {
  const { user } = useAuth();
  const text = named
    ? `Colour in ${named} and every other country you've been to, add your photos and plan the next trip. Your map is private and free to start.`
    : "Colour in every country you've been to, add your photos and plan the next trip. Your map is private and free to start.";

  return (
    <CallToAction
      headingId={headingId}
      title={user ? (named ? 'Add it to your map' : 'Back to your map') : 'Start your map'}
      text={text}
      link={{ to: user ? MAP_PAGE_URL : SIGN_UP_PAGE_URL, label: user ? 'Open your map' : 'Start your map' }}
      picture={picture}
      centred={centred}
      art={centred ? <CtaMountains className='block h-auto w-full text-atlas-gold' /> : null}
      ornament={centred ? <CtaFlightPath className='block h-auto w-full text-atlas-gold' /> : null}
    />
  );
}

export default CountryStartMap;
