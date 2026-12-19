import React, { useId } from 'react';
import { createPortal } from 'react-dom';
// Icons
import { FaSuitcaseRolling } from 'react-icons/fa';
// Hooks
import useMapTripList from '@/hooks/useMapTripList';
// Components
import Modal from '@/components/common/Modal';
import InlineAlert from '@/components/common/InlineAlert';
import ListLoading from '@/components/common/ListLoading';
import TripCard from './TripCard';
// Utils
import { tripListGroups } from '@/utils/trips/tripList';

// One group of trips under its heading
function TripGroup({ group, currentId }) {
  const headingId = useId();
  return (
    <section aria-labelledby={headingId} className='grid gap-2' data-trip-group={group.key}>
      <h3 id={headingId} className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
        {group.title}
      </h3>
      <ul className='grid gap-2'>
        {group.trips.map((trip) => (
          <TripCard key={trip.id} trip={trip} current={trip.id === currentId} />
        ))}
      </ul>
    </section>
  );
}

/**
 * Every trip on the trip's map, from its page (15 Dec 2026, the user's report: "on this page i
 * have no way to see my other trips or planned trips. im stuck on this one page"): "Coming up"
 * and "Past trips" (tripListGroups), each a card opening its trip, this one marked. The list
 * was fetched as the page opened (useMapTripList), so it shows at once and is asked again
 * quietly. Opening a trip closes it. In the page's <body>, so it's over the site bar: inside the
 * page it was under it, its title strip and close stamp hidden (19 Dec 2026, the user's report).
 */
function TripListDialog({ mapId, mapName, currentId, onClose }) {
  const { trips, error } = useMapTripList(mapId);
  const groups = tripListGroups(trips);
  // A card's link opens its trip, which this page then shows
  const closeOnLink = (event) => {
    if (event.target.closest('a')) onClose();
  };

  return createPortal(
    <Modal title={mapName ? `Trips on ${mapName}` : 'All trips'} onClose={onClose}>
      {/* A card's link pressed (or Enter on it, which is a click too) closes the list as its trip opens */}
      <div className='grid gap-5' onClick={closeOnLink} data-trip-list=''>
        {error ? <InlineAlert>{error}</InlineAlert> : null}
        {!trips && !error ? (
          // The site's list loader, never a plain spinner (20 Dec 2026, the user's report)
          <ListLoading icon={<FaSuitcaseRolling />} words='Loading the trips…' />
        ) : null}
        {groups.map((group) => (
          <TripGroup key={group.key} group={group} currentId={currentId} />
        ))}
      </div>
    </Modal>,
    document.body,
  );
}

export default TripListDialog;
