import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Components
import CallToAction from '@/components/common/CallToAction';

/**
 * "Start your map", at the foot of the country guides, their index and the month pages: sign up,
 * or open your map once signed in. The first render is signed out, as the pre-rendered page is.
 * `named` is the country as a sentence says it ("the United States"); none on the index or a month.
 * Since 20 Dec 2026 (the user's wish) every page's banner back to the map is the same ticket, a
 * compass on an old map on its right (common/CallToAction). `headingId` only for the design lab,
 * which draws it three times on one page.
 */
function CountryStartMap({ named, headingId = 'country-start-heading' }) {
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
    />
  );
}

export default CountryStartMap;
