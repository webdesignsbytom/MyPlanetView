import React from 'react';
// Components
import CallToAction from '@/components/common/CallToAction';
import { CtaFlightPath, CtaMountains } from '@/components/about/AboutCtaArt';
// Utils
import { backToMapWords } from '@/utils/trips/backToMap';

/**
 * The trip page's closing banner (20 Dec 2026, the user's wish: "we need a return to map cta at the
 * bottom of a trip page. we have several designed already grab any of them"): About's, the words
 * and button in the middle, gold mountains along its bottom left and a plane on a dashed path at
 * its right (from lg). Never through a share link (TripView).
 */
function TripBackToMap({ trip }) {
  const words = backToMapWords(trip);
  return (
    <CallToAction
      headingId='trip-back-to-map-title'
      title={words.title}
      text={words.text}
      centred
      art={<CtaMountains className='block h-auto w-full text-atlas-gold' />}
      ornament={<CtaFlightPath className='block h-auto w-full text-atlas-gold' />}
      link={words.link}
    />
  );
}

export default TripBackToMap;
