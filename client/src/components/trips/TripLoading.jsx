import React from 'react';
// Icons
import { FaSuitcaseRolling } from 'react-icons/fa';
// Components
import PanelEmptyState from '@/components/map/PanelEmptyState';
import { useAtlasLook } from '@/components/site/siteLook';

/**
 * The trip page while its trip loads (20 Dec 2026, the user's report: "the trips page loads with
 * the boring loading spinner and not one of the custom ones we make"): the photo album's loading
 * page, a dashed ring turning round the trips' suitcase stamp over faint passport stamps, in the
 * gold-edged card the album's panel has (the atlas card), as the passport page's
 * (components/passport/PassportLoading.jsx). A status: "Opening the trip…".
 */
function TripLoading() {
  const atlas = useAtlasLook();
  return (
    <div data-trip-loading='' className={`${atlas ? 'atlas-card' : 'ticket-edge bg-paper-cream'} grid w-full p-5`}>
      <PanelEmptyState busy icon={<FaSuitcaseRolling />} title='Opening the trip…' />
    </div>
  );
}

export default TripLoading;
