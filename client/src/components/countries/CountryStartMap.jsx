import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Components
import CallToAction from '@/components/common/CallToAction';

/**
 * "Start your map", at the foot of the country guides: sign up, or open your map once
 * signed in. The first render is signed out, as the pre-rendered page is. `named` is the
 * country as a sentence says it ("the United States"); none on the index.
 */
function CountryStartMap({ named }) {
  const { user } = useAuth();
  const text = named
    ? `Colour in ${named} and every other country you've been to, add your photos and plan the next trip. Your map is private and free to start.`
    : "Colour in every country you've been to, add your photos and plan the next trip. Your map is private and free to start.";

  return (
    <CallToAction
      headingId='country-start-heading'
      title={user ? (named ? 'Add it to your map' : 'Back to your map') : 'Start your map'}
      text={text}
      link={{ to: user ? MAP_PAGE_URL : SIGN_UP_PAGE_URL, label: user ? 'Open your map' : 'Start your map' }}
    />
  );
}

export default CountryStartMap;
