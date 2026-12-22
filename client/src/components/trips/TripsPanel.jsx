import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FaCameraRetro, FaFlagCheckered, FaMapMarkedAlt, FaSuitcaseRolling } from 'react-icons/fa';
// Components
import MapPanel from '@/components/map/MapPanel';
import MapActionButton from '@/components/map/MapActionButton';
import TripCard from './TripCard';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import PanelEmptyState from '@/components/map/PanelEmptyState';
// Utils
import { mapActionClass } from '@/utils/map/mapActionClass';

// The map's trips, planned and done, with the group trips added to it from other maps
// (marked as such); editors can start a new one (`locked`: once their email address is
// verified). `onRemoveLinked(tripId)` (the map's owner) takes a group trip off the map. With
// no trips yet, a passport page waiting for its first stamp (PanelEmptyState) says what a
// trip does, with "Plan a new trip" on it for an editor. `onPlan` opens the planning panel
// (PlanTripPanel; 15 Dec 2026, the user's wish: its form was here, at the top of the list).
// `onFlights` opens the flight log (scanning a boarding pass fills in a trip; 23 Nov 2026).
// `pageHref`: the map's trips page, every trip on a page of its own (21 Dec 2026, the user's wish:
// "add a see page button on the modal as well to go from the map to the full page"); for anyone on
// the map, never through a share link, and not while there are no trips to see.
function TripsPanel({ trips, canEdit, locked = false, onPlan = null, noLinks = false, onRemoveLinked = null, onFlights = null, pageHref = null, onClose }) {
  const [removingId, setRemovingId] = useState(null);
  const [error, setError] = useState(null);

  const remove = async (trip) => {
    setRemovingId(trip.id);
    setError(null);
    try {
      await onRemoveLinked(trip.id);
    } catch (err) {
      setError(err.friendlyMessage || 'The trip could not be taken off the map.');
    } finally {
      setRemovingId(null);
    }
  };

  const empty = !trips.length;
  const planButton = canEdit && onPlan ? <MapActionButton onClick={onPlan}>Plan a new trip</MapActionButton> : null;
  const pageLink =
    pageHref && !empty ? (
      // A link drawn as the panel's buttons, quiet as the flight log's
      <Link to={pageHref} className={mapActionClass({ quiet: true })} data-trips-page-link=''>
        See the trips page
      </Link>
    ) : null;
  const actions = Boolean((canEdit && (planButton || onFlights)) || pageLink);

  return (
    <MapPanel title='Trips' onClose={onClose} fill={empty}>
      <div className={`grid gap-4 ${empty ? (locked || error ? 'grid-rows-[auto_minmax(0,1fr)]' : 'grid-rows-[minmax(0,1fr)]') : 'content-start'}`}>
      {actions && !empty ? (
        // Half the panel's gap between them (24 Nov 2026, the user's wish)
        <div className='grid gap-2' data-trip-actions>
          {canEdit ? planButton : null}
          {canEdit && onFlights ? (
            // Named for where it goes (15 Dec 2026, the user's wish: "Scan a boarding pass" opened the log)
            <MapActionButton quiet onClick={onFlights}>
              Flight log
            </MapActionButton>
          ) : null}
          {pageLink}
        </div>
      ) : null}
      {/* An editor who can't plan yet says why (with no trips, in the empty page's place) */}
      {locked && !(canEdit && !empty) ? <VerifyFirstNote action='plan a trip' /> : null}

      {error ? (
        <p role='alert' className='text-sm text-status-critical'>
          {error}
        </p>
      ) : null}
      {trips.length ? (
        <ul className='grid gap-2'>
          {trips.map((trip) => (
            <TripCard
              key={trip.id}
              trip={trip}
              noLink={noLinks}
              onRemove={trip.linked && onRemoveLinked ? () => remove(trip) : undefined}
              removing={removingId === trip.id}
            />
          ))}
        </ul>
      ) : empty ? (
        <PanelEmptyState
          icon={<FaSuitcaseRolling />}
          title={canEdit || locked ? 'Where to next?' : 'No trips yet'}
          text={
            canEdit || locked
              ? 'A trip keeps where you went, when, and who came along.'
              : 'When trips are added to this map, they show up here.'
          }
          steps={
            canEdit || locked
              ? [
                  { icon: <FaMapMarkedAlt />, text: 'Add its stops: countries, landmarks and places, with dates.' },
                  { icon: <FaCameraRetro />, text: 'Add its photos, and they become the trip’s album.' },
                  { icon: <FaFlagCheckered />, text: 'Mark it completed, and its countries are marked visited.' },
                ]
              : []
          }
        >
          {canEdit ? planButton : null}
        </PanelEmptyState>
      ) : null}
      </div>
    </MapPanel>
  );
}

export default TripsPanel;
