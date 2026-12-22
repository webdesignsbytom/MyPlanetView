import React from 'react';
// Components
import CallToAction from '@/components/common/CallToAction';
// Utils
import { vsBackToMapWords } from '@/utils/vs/vsWords';

/**
 * Vs mode's closing banner (21 Dec 2026, the user's wish: "need the back to map page cta at the
 * bottom of this page"): every page's banner back to the map, a ticket with a compass on an old map
 * on its right (common/CallToAction). On Vs mode's own page to your map; on a comparison's page
 * (`myMap`) to the map that counts for you there.
 */
function VsBackToMap({ myMap = null }) {
  const words = vsBackToMapWords(myMap);
  return <CallToAction headingId='vs-back-to-map-title' title={words.title} text={words.text} link={words.link} />;
}

export default VsBackToMap;
