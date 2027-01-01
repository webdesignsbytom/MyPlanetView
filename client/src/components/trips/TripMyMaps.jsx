import React, { useEffect, useState } from 'react';
// Icons
import { FaMapMarkedAlt, FaPlus } from 'react-icons/fa';
// Api
import { addTripToMap, getTrip, removeTripFromMap } from '@/api/travelApi';
// Components
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import TicketPartHeading from '@/components/common/TicketPartHeading';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import ListLoading from '@/components/common/ListLoading';
// Utils
import { forgetMapLists, myMaps } from '@/utils/map/mapListCache';
import { forgetMap } from '@/utils/data/panelCache';

// A map in its lists: a dashed gold row, its name in capitals and its button at the end
const MAP_ROW = 'grid grid-cols-rev items-center gap-3 rounded-md border border-dashed border-atlas-gold-muted px-3 py-2';

const canAddTo = (map) => map.role === 'OWNER' || map.role === 'CO_OWNER' || map.role === 'EDITOR';

/**
 * A group trip on your own maps (docs/API.md "Group trips"): which of your maps show it
 * (`trip.onMyMaps`), each with "Take it off" where you may (you added it, or own that
 * map), and "Add to my map", which lists the maps you own or edit. Nothing is copied: the
 * trip and its photos stay here; once it's done, its countries are marked on those maps
 * too. `locked`: an unverified email address (adding and taking off need a verified one).
 * Since 20 Dec 2026 (the user's wish: "merge these two and style them better") it's a half of the
 * trip's people ticket (TripHeader's `data-trip-people`), beside who went: a region named by its
 * heading, the ticket giving its frame and the perforation (`className`).
 */
function TripMyMaps({ trip, userId, locked = false, onTripChange, className = '' }) {
  const [open, setOpen] = useState(false);
  const [maps, setMaps] = useState(() => myMaps.peek(userId));
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState(null);
  const [done, setDone] = useState(null);
  const onMyMaps = trip.onMyMaps || [];

  useEffect(() => {
    if (!open) return undefined;
    let cancelled = false;
    myMaps
      .load(userId)
      .then((list) => {
        if (!cancelled) setMaps(list);
      })
      .catch((err) => {
        if (!cancelled) setError(err.friendlyMessage || 'Your maps could not be loaded.');
      });
    return () => {
      cancelled = true;
    };
  }, [open, userId]);

  const showing = new Set(onMyMaps.map((link) => link.mapId));
  const choices = (maps || []).filter((map) => canAddTo(map) && map.id !== trip.mapId);

  const add = async (map) => {
    setBusyId(map.id);
    setError(null);
    setDone(null);
    try {
      const { trip: updated } = await addTripToMap(trip.id, map.id);
      forgetMapLists();
      // What the map page kept of that map goes too: its trips and countries now have this one
      // (1 Jan 2027, the browser test run's finding 31)
      forgetMap(map.id);
      onTripChange(updated);
      setOpen(false);
      setDone(
        trip.status === 'COMPLETED'
          ? `Added to ${map.name}, with its countries marked there.`
          : `Added to ${map.name}. Its countries are marked there once the trip is done.`,
      );
    } catch (err) {
      setError(err.friendlyMessage || 'The trip could not be added to that map.');
    } finally {
      setBusyId(null);
    }
  };

  const remove = async (link) => {
    setBusyId(link.mapId);
    setError(null);
    setDone(null);
    try {
      await removeTripFromMap(trip.id, link.mapId);
      forgetMapLists();
      forgetMap(link.mapId);
      const { trip: updated } = await getTrip(trip.id);
      onTripChange(updated);
      setDone(`Taken off ${link.name}. The countries it marked there stay.`);
    } catch (err) {
      setError(err.friendlyMessage || 'The trip could not be taken off that map.');
    } finally {
      setBusyId(null);
    }
  };

  return (
    <section aria-labelledby='trip-my-maps-heading' className={`grid content-start gap-4 ${className}`} data-trip-people-part='maps'>
      <TicketPartHeading as='h2' id='trip-my-maps-heading' icon={<FaMapMarkedAlt />}>
        On your maps
      </TicketPartHeading>
      <p className='max-w-prose text-sm leading-relaxed'>
        Add this trip to a map of your own: it shows in that map’s trips, and once it’s done its countries are marked there
        too. The trip and its photos stay here.
      </p>

      {onMyMaps.length ? (
        <ul aria-label='Your maps showing this trip' className='grid gap-2'>
          {onMyMaps.map((link) => (
            <li key={link.mapId} className={MAP_ROW}>
              <span className='font-bold uppercase tracking-wide text-atlas-title'>{link.name}</span>
              {link.canRemove && !locked ? (
                <Button small quiet busy={busyId === link.mapId} onClick={() => remove(link)} ariaLabel={`Take it off ${link.name}`}>
                  Take it off
                </Button>
              ) : (
                <span />
              )}
            </li>
          ))}
        </ul>
      ) : null}

      {locked ? (
        <VerifyFirstNote action='add this trip to your maps' />
      ) : trip.canAddToMyMap ? (
        <div className='grid gap-3'>
          <div className='grid justify-items-start'>
            <Button quiet ariaExpanded={open} onClick={() => setOpen((on) => !on)}>
              <FaPlus aria-hidden='true' />
              Add to my map
            </Button>
          </div>
          {open ? (
            maps ? (
              <ul aria-label='Your maps' className='grid gap-2'>
                {choices.map((map) => (
                  <li key={map.id} className={MAP_ROW}>
                    <span className='font-bold uppercase tracking-wide text-atlas-title'>{map.name}</span>
                    {showing.has(map.id) ? (
                      <span className='text-xs'>Already on it</span>
                    ) : (
                      <Button small busy={busyId === map.id} onClick={() => add(map)} ariaLabel={`Add to ${map.name}`}>
                        Add
                      </Button>
                    )}
                  </li>
                ))}
              </ul>
            ) : error ? null : (
              // The site's list loader, never a plain spinner (20 Dec 2026, the user's report)
              <ListLoading icon={<FaMapMarkedAlt />} words='Loading your maps…' />
            )
          ) : null}
        </div>
      ) : null}

      <InlineAlert>{error}</InlineAlert>
      <InlineAlert tone='good'>{done}</InlineAlert>
    </section>
  );
}

export default TripMyMaps;
