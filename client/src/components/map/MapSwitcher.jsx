import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FaPlus } from 'react-icons/fa';
import { IoMap } from 'react-icons/io5';
// Api
import { createMap } from '@/api/travelApi';
import { getBilling } from '@/api/plansApi';
import { getMyTripOffers } from '@/api/tripOffersApi';
// Constants
import { mapPath, sentTripPath } from '@/utils/constants/routes';
// Components
import MapPanel from './MapPanel';
import MapSwitcherItem from './MapSwitcherItem';
import MapBinSection from './MapBinSection';
import NewMapForm from './NewMapForm';
import VerifyFirstNote from './VerifyFirstNote';
import TripCard from '@/components/trips/TripCard';
import ExtraMapDialog from '@/components/plans/ExtraMapDialog';
import PanelEmptyState from './PanelEmptyState';
// Utils
import { forgetMapLists, myMaps, sharedTrips as sharedTripList } from '@/utils/map/mapListCache';
import { newMapPriceText } from '@/utils/plans/billing';

// Every map you can open (yours, then ones shared with you), trips people sent you to save (their
// page, SentTripPage), group trips (trips you were added to on their own), a new map, and the maps deleted lately (MapBinSection: restore or keep). The lists from earlier in the session show at once, and are
// asked for again behind them (utils/map/mapListCache.js).
// A new map needs a free map slot: when every one is used (402), the extra-map dialog
// offers to pay for another, then makes the map (or, after Stripe's checkout, the
// account page does).
// Laid out as the user drew it (19 Dec 2026): the title as written, in cream, each map a ticket
// (MapSwitcherItem), then "+ New map" as the burgundy button.
function MapSwitcher({ currentMapId, userId, userName, locked = false, onClose }) {
  const navigate = useNavigate();
  const [maps, setMaps] = useState(() => myMaps.peek(userId));
  const [sharedTrips, setSharedTrips] = useState(() => sharedTripList.peek(userId) || []);
  const [error, setError] = useState(null);
  // Trips people sent you, waiting to be saved (docs/API.md "Sending a trip")
  const [sentToYou, setSentToYou] = useState([]);
  const [creating, setCreating] = useState(false);
  // The new map's body while its extra map is being paid for
  const [paying, setPaying] = useState(null);
  // What a new map costs once every map slot is used, on the form's button (2 Jan 2027, the
  // browser test run's finding 35: the cost showed only after "Create map" was pressed). Asked
  // for as the form opens; without an answer the button keeps its usual words and the server's
  // 402 still opens the dialog
  const [newMapPrice, setNewMapPrice] = useState(null);
  useEffect(() => {
    if (!creating) return undefined;
    let live = true;
    getBilling()
      .then((billing) => live && setNewMapPrice(newMapPriceText(billing)))
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [creating]);

  useEffect(() => {
    let cancelled = false;
    Promise.all([myMaps.load(userId), sharedTripList.load(userId).catch(() => [])])
      .then(([list, trips]) => {
        if (cancelled) return;
        setMaps(list);
        setSharedTrips(trips);
      })
      .catch((err) => {
        // A list already on screen stays; only an empty switcher says so
        if (!cancelled) setError((prev) => prev || err.friendlyMessage || 'Your maps could not be loaded.');
      });
    return () => {
      cancelled = true;
    };
  }, [userId]);

  useEffect(() => {
    let live = true;
    getMyTripOffers()
      .then(({ offers }) => live && setSentToYou(offers || []))
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [userId]);

  const create = async (body) => {
    const { map } = await createMap(body);
    forgetMapLists();
    onClose();
    navigate(mapPath(map.id));
  };

  // Every map slot is in use (402): pay for another first
  const createOrPay = async (body) => {
    try {
      await create(body);
    } catch (err) {
      if (err.response?.status !== 402) throw err;
      setPaying(body);
    }
  };

  const own = (maps || []).filter((m) => m.role === 'OWNER');
  const shared = (maps || []).filter((m) => m.role !== 'OWNER');
  const list = (items) => (
    <ul className='grid gap-3'>
      {items.map((map) => (
        <MapSwitcherItem key={map.id} map={map} current={map.id === currentMapId} onPick={onClose} />
      ))}
    </ul>
  );

  return (
    <MapPanel title='Your maps' plainTitle fit onClose={onClose}>
      {error ? (
        <p role='alert' className='text-sm text-status-critical'>
          {error}
        </p>
      ) : null}
      {!maps && !error ? (
        <PanelEmptyState busy shape='card' icon={<IoMap />} title='Loading your maps…' />
      ) : null}

      {own.length ? list(own) : null}

      {locked && maps ? (
        <VerifyFirstNote action='make another map' />
      ) : creating ? (
        <NewMapForm firstTraveller={userName} price={newMapPrice} onCancel={() => setCreating(false)} onCreate={createOrPay} />
      ) : maps ? (
        <button type='button' onClick={() => setCreating(true)} data-new-map='' className='btn-poster grid-flow-col items-center justify-center gap-2.5'>
          <FaPlus aria-hidden='true' className='size-4' />
          New map
        </button>
      ) : null}

      {sentToYou.length ? (
        <section className='grid gap-2' aria-labelledby='trips-sent-heading' data-sent-to-you=''>
          <h3 id='trips-sent-heading' className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
            Sent to you
          </h3>
          <ul className='grid gap-2'>
            {sentToYou.map((offer) => (
              <li key={offer.id} className='grid'>
                <Link to={sentTripPath(offer.id)} onClick={onClose} className='btn-paper grid justify-items-start gap-0.5 text-left' data-sent-to-you-trip=''>
                  <span className='font-semibold'>{offer.trip.title}</span>
                  <span className='text-sm'>From {offer.from}: save it to your map</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      ) : null}

      {shared.length ? (
        <section className='grid gap-2' aria-labelledby='maps-shared-heading'>
          <h3 id='maps-shared-heading' className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
            Shared with you
          </h3>
          {list(shared)}
        </section>
      ) : null}

      {sharedTrips.length ? (
        <section className='grid gap-2' aria-labelledby='trips-shared-heading'>
          <h3 id='trips-shared-heading' className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
            Group trips
          </h3>
          <ul className='grid gap-2'>
            {sharedTrips.map((trip) => (
              <TripCard key={trip.id} trip={trip} subtitle={trip.mapName} />
            ))}
          </ul>
        </section>
      ) : null}

      {maps ? <MapBinSection userId={userId} locked={locked} onOpened={onClose} /> : null}

      {paying ? (
        <ExtraMapDialog
          reason='new'
          pendingMap={paying}
          onClose={() => setPaying(null)}
          onPaid={async () => {
            const body = paying;
            setPaying(null);
            try {
              await create(body);
            } catch (err) {
              setError(err.friendlyMessage || 'The map could not be created.');
            }
          }}
        />
      ) : null}
    </MapPanel>
  );
}

export default MapSwitcher;
