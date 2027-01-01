import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { MAP_PAGE_URL, PRICING_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { homeCta, homeFree } from '@/utils/data/homeData';
// Utils
import { homeShot } from '@/utils/home/homeShots';
// Components
import CallToAction from '@/components/common/CallToAction';

// The celebration in its 3:2 screenshot: Thailand in its stars, its landmarks and the boarding pass,
// drawn big from lg (26 Dec 2026, the user's wish: "less empty black space" round it)
const CELEBRATION_FOCUS = Object.freeze({ aspect: 3 / 2, x: 150 / 640, y: 125 / 427, width: 360 / 640, height: 180 / 427 });

/**
 * "Your map is free" between the features (21 Dec 2026, the user's wish: "stress the free map"):
 * the site's ticket banner (common/CallToAction) with a country's celebration on its right,
 * Thailand's (24 Dec 2026), cropped to the words' height (`photoFitsWords`). Signed in it opens
 * the map. The first render is signed out, as the pre-rendered page is.
 */
export function HomeFree() {
  const { user } = useAuth();
  // Thailand's celebration (24 Dec 2026, the user's choice: not a map, as the planning row below shows one)
  const celebration = homeShot('celebrate');
  return (
    <CallToAction
      name='home-free'
      headingId='home-free-heading'
      kicker={homeFree.kicker}
      title={homeFree.title}
      text={homeFree.text}
      link={user ? { to: MAP_PAGE_URL, label: homeFree.linkSignedIn } : { to: SIGN_UP_PAGE_URL, label: homeFree.link }}
      secondLink={{ to: PRICING_PAGE_URL, label: homeFree.secondLink }}
      picture={celebration ? { ...celebration, position: 'center' } : null}
      // As tall as its words, never its picture (24 Dec 2026, the user's wish: no empty space below the buttons)
      photoFitsWords
      photoFocus={celebration ? CELEBRATION_FOCUS : null}
    />
  );
}

/**
 * The page's foot: every page's banner back to the map (common/CallToAction, a compass on an old
 * map), to start a map or, signed in, to open it, and to the plans.
 */
export function HomeCta() {
  const { user } = useAuth();
  return (
    <CallToAction
      name='home-cta'
      headingId='home-cta-heading'
      title={user ? homeCta.signedInTitle : homeCta.title}
      text={user ? homeCta.signedInText : homeCta.text}
      link={user ? { to: MAP_PAGE_URL, label: homeCta.linkSignedIn } : { to: SIGN_UP_PAGE_URL, label: homeCta.link }}
      secondLink={{ to: PRICING_PAGE_URL, label: homeCta.secondLink }}
    />
  );
}
