import React from 'react';
// Components
import CallToAction from '@/components/common/CallToAction';
// Utils
import { backToMapWords } from '@/utils/trips/backToMap';

/**
 * The trip page's closing banner (20 Dec 2026, the user's wish: "we need a return to map cta at the
 * bottom of a trip page"): every page's banner back to the map, a ticket with a compass on an old
 * map on its right (common/CallToAction, the same day, the user's wish). Never through a share link
 * (TripView).
 */
function TripBackToMap({ trip }) {
  const words = backToMapWords(trip);
  return <CallToAction headingId='trip-back-to-map-title' title={words.title} text={words.text} link={words.link} />;
}

export default TripBackToMap;
