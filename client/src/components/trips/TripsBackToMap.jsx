import React from 'react';
// Components
import CallToAction from '@/components/common/CallToAction';
// Utils
import { tripsBackToMapWords } from '@/utils/trips/mapTripsPage';

/**
 * The map's trips page's closing banner (21 Dec 2026, the user's wish: "add the back to map cta at
 * the bottom"): every page's banner back to the map, a ticket with a compass on an old map on its
 * right (common/CallToAction), as the trip page's (TripBackToMap). `map` is the trips' map
 * (`{ id, name }`); `ownMap` for your own map's page (/trips), whose way back is /map.
 */
function TripsBackToMap({ map, ownMap = false }) {
  const words = tripsBackToMapWords(map, { ownMap });
  return <CallToAction headingId='trips-back-to-map-title' title={words.title} text={words.text} link={words.link} />;
}

export default TripsBackToMap;
