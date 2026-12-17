import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
// Api
import { keepMap, restoreMap } from '@/api/travelApi';
// Constants
import { mapPath } from '@/utils/constants/routes';
// Components
import MapActionButton from './MapActionButton';
import VerifyFirstNote from './VerifyFirstNote';
import ExtraMapDialog from '@/components/plans/ExtraMapDialog';
// Utils
import { binnedMaps, forgetMapLists } from '@/utils/map/mapListCache';
import { MAP_BIN_DAYS, binDaysWords } from '@/utils/map/mapBin';

// "Recently deleted" in Your maps (docs/API.md "Deleting a map"; 14 Dec 2026, the user's wish): the
// maps you own or co-own that were deleted, each with its days left in the bin. Its owner restores
// one (it needs a free map slot, as a new map does: with none, the extra-map dialog offers to pay
// for one, then restores it); a co-owner keeps it, and it becomes theirs. Either way the map opens.
// Nothing shows while the bin is empty. The list from earlier in the session shows at once.
function MapBinSection({ userId, locked = false, onOpened }) {
  const navigate = useNavigate();
  const [maps, setMaps] = useState(() => binnedMaps.peek(userId) || []);
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState(null);
  // The map waiting on an extra map paid for
  const [paying, setPaying] = useState(null);

  useEffect(() => {
    let cancelled = false;
    binnedMaps
      .load(userId)
      .then((list) => {
        if (!cancelled) setMaps(list);
      })
      .catch(() => {
        // The bin is extra: a failure leaves what's shown (usually nothing)
      });
    return () => {
      cancelled = true;
    };
  }, [userId]);

  const open = (map) => {
    forgetMapLists();
    onOpened?.();
    navigate(mapPath(map.id));
  };

  const bringBack = async (map) => {
    setBusyId(map.id);
    setError(null);
    try {
      await (map.canRestore ? restoreMap(map.id) : keepMap(map.id));
      open(map);
    } catch (err) {
      setBusyId(null);
      if (map.canRestore && err.response?.status === 402) setPaying(map);
      else setError(err.friendlyMessage || 'The map could not be brought back.');
    }
  };

  if (!maps.length) return null;

  return (
    <section className='grid gap-2' aria-labelledby='maps-bin-heading' data-map-bin>
      <h3 id='maps-bin-heading' className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
        Recently deleted
      </h3>
      <p className='text-sm opacity-80'>Deleted maps are kept {MAP_BIN_DAYS} days, then deleted for good.</p>
      <ul className='grid gap-2'>
        {maps.map((map) => (
          <li key={map.id} className='paper-aged grid gap-2 border-2 border-dashed border-poster-brown/60 px-3 py-2' data-binned-map={map.id}>
            <span className='grid gap-0.5'>
              <span className='font-travel text-lg uppercase leading-tight tracking-wide'>{map.name}</span>
              <span className='text-xs opacity-80'>
                {[map.ownerName ? `Deleted by ${map.ownerName}` : null, binDaysWords(map.daysLeft)].filter(Boolean).join(' · ')}
              </span>
            </span>
            {locked ? (
              <VerifyFirstNote action={map.canRestore ? 'restore a map' : 'keep a map'} />
            ) : map.canRestore || map.canKeep ? (
              <MapActionButton quiet busy={busyId === map.id} disabled={Boolean(busyId) && busyId !== map.id} onClick={() => bringBack(map)}>
                {/* The words the email says to press */}
                {map.canRestore ? 'Restore' : 'Keep the map'}
              </MapActionButton>
            ) : null}
          </li>
        ))}
      </ul>
      {error ? (
        <p role='alert' className='text-sm text-status-critical'>
          {error}
        </p>
      ) : null}
      {paying ? (
        <ExtraMapDialog
          reason='restore'
          onClose={() => setPaying(null)}
          onPaid={async () => {
            const map = paying;
            setPaying(null);
            await bringBack(map);
          }}
        />
      ) : null}
    </section>
  );
}

export default MapBinSection;
