import React, { useMemo, useRef } from 'react';
import { createPortal } from 'react-dom';
// Icons
import { FiCheckCircle } from 'react-icons/fi';
// Api
import { putVisit } from '@/api/travelApi';
// Hooks
import { SplitUkProvider } from '@/hooks/useSplitUk';
import { UpgradeMapContext, upgradeMapOf } from '@/hooks/useUpgradeDialog';
// Components
import Modal from '@/components/common/Modal';
import InlineAlert from '@/components/common/InlineAlert';
import ListLoading from '@/components/common/ListLoading';
import BucketTickDialog from './BucketTickDialog';
// Utils
import { firstVisitOfTick } from '@/utils/map/firstVisit';
import { trackCountriesMarked } from '@/utils/analytics/siteActions';

/**
 * Ticking a thing off from the bucket list's own page (20 Dec 2026, the user's wish: "i should be
 * able to click the circle on the left to mark it as done. and a modal will open like on the map
 * page to add any images or info"): the map's own "Tick it off" dialog (BucketTickDialog: the
 * story, when, the trip, who, people met, photos from the albums or uploaded, where and a pin),
 * given what the map page gives it, from `mapData` (useBucketTickMap: the map's details and trips,
 * read as the page opened). While they're still on their way, the dialog's place shows the
 * loading stamp, or what went wrong. `onTick(itemId, body)` saves it (the list's tick);
 * `onTicked(answer)` hears it saved, `{ moment, item, progress }`. A country the form asked to mark
 * is marked visited after, as from the map's list (dated by the tick's own day where it has none),
 * then the map's details read again.
 */
function BucketPageTick({ item, mapId, mapData, onTick, onTicked, onClose }) {
  const { map, trips, error, reload } = mapData;
  // The country the form asked to mark, `{ status, code }`: marked once the tick is saved
  const markRef = useRef(null);
  const isOwner = map?.role === 'OWNER';
  const upgradeMap = useMemo(() => (map ? upgradeMapOf(map, { isOwner, uploadRules: map.uploadRules || null }) : null), [map, isOwner]);

  if (!map) {
    return createPortal(
      <Modal title='Tick it off' onClose={onClose} narrow plainTitle>
        {error ? <InlineAlert>{error}</InlineAlert> : <ListLoading icon={<FiCheckCircle />} words='Opening…' data-bucket-tick-loading='' />}
      </Modal>,
      document.body,
    );
  }

  const ownTrips = (trips || []).filter((trip) => !trip.linked);
  const visitOf = (code) => (map.visits || []).find((visit) => visit.countryCode === code) || null;
  // A tick's new photos, uploaded from its form: a map that takes photos (not one locked by its plan)
  const uploader =
    map.uploadRules && !map.locked
      ? { mapId, trips: ownTrips, uploadRules: map.uploadRules, photoCounts: map.photoCounts || null, videoCounts: map.videoCounts || null, isOwner, onUploaded: () => {} }
      : null;

  const markCountry = async (answer) => {
    const mark = markRef.current;
    markRef.current = null;
    if (!mark) return;
    const day = firstVisitOfTick(answer?.moment);
    const dated = day && !visitOf(mark.code)?.firstVisitedOn ? { firstVisitedOn: day } : {};
    try {
      await putVisit(mapId, mark.code, { status: mark.status, ...dated });
      trackCountriesMarked({ status: mark.status });
    } catch {
      // The tick is saved; the country can be marked on the map
    }
  };

  return (
    <SplitUkProvider value={Boolean(map.splitUk)}>
      <UpgradeMapContext.Provider value={upgradeMap}>
        <BucketTickDialog
          item={item}
          travellers={map.travellers || []}
          trips={ownTrips}
          photoSource={{ mapId }}
          uploader={uploader}
          // A place only wished for is offered as visited too: doing the thing means you went
          visitStatusOf={(code) => {
            const status = visitOf(code)?.status ?? null;
            return status === 'WANT_TO_GO' ? null : status;
          }}
          onMarkVisit={(status, code) => {
            markRef.current = { status, code };
          }}
          onTick={onTick}
          onTicked={(answer) => {
            onTicked(answer);
            markCountry(answer).finally(reload);
          }}
          onClose={() => {
            markRef.current = null;
            onClose();
          }}
        />
      </UpgradeMapContext.Provider>
    </SplitUkProvider>
  );
}

export default BucketPageTick;
