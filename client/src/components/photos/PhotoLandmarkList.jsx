import React, { useState } from 'react';
// Icons
import { FaCheck, FaPlus, FaTimes } from 'react-icons/fa';
// Api
import { addPhotoLandmark, confirmPhotoLandmark, removePhotoLandmark } from '@/api/travelApi';
// Hooks
import useLandmarks from '@/hooks/useLandmarks';
import useLandmarkMarks from '@/hooks/useLandmarkMarks';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import InlineAlert from '@/components/common/InlineAlert';
import MapIconButton from '@/components/map/MapIconButton';
import { SECTION_HEADING_CLASS } from '@/components/map/TicketFoldHeading';
// Utils
import { trackLandmarkMarked } from '@/utils/analytics/siteActions';

const distanceText = (m) => (m == null ? '' : m < 1000 ? ` (${m} m away)` : ` (${(m / 1000).toFixed(1)} km away)`);

// The landmarks matched to a photo. Matches from the photo's location wait for a yes;
// an editor can also add one by hand, from the photo's country. Either stamps the passport:
// on the map page that's told (useLandmarkMarks' onPhotoStamped), for its celebration.
// Its buttons are small round icons, named for screen readers and in their tooltips (15 Dec
// 2026, the user's wish: the photo viewer's buttons were huge), its heading as a country
// ticket's (a capital at the start only).
function PhotoLandmarkList({ photo, canEdit, onChanged }) {
  const { onPhotoStamped } = useLandmarkMarks();
  const [busy, setBusy] = useState(null);
  const [error, setError] = useState(null);
  const [adding, setAdding] = useState('');
  const { landmarks: available } = useLandmarks(photo.countryCode, { enabled: canEdit && Boolean(photo.countryCode) });

  // `stamps`: the landmark this action confirms, if any
  const run = async (key, action, stamps = null) => {
    setBusy(key);
    setError(null);
    try {
      const { photo: updated } = await action();
      onChanged(updated);
      if (stamps && updated?.landmarks?.some((l) => l.id === stamps && l.confirmed)) {
        trackLandmarkMarked('photo');
        onPhotoStamped?.(stamps, updated);
      }
    } catch (err) {
      setError(err.friendlyMessage || 'That change could not be saved.');
    } finally {
      setBusy(null);
    }
  };

  const matched = photo.landmarks || [];
  const addable = available.filter((l) => !matched.some((m) => m.id === l.id));

  if (!matched.length && !canEdit) return null;

  return (
    <section className='grid gap-2' aria-labelledby={`photo-landmarks-${photo.id}`}>
      <h3 id={`photo-landmarks-${photo.id}`} className={SECTION_HEADING_CLASS}>
        Landmarks
      </h3>
      {matched.length ? (
        <ul className='grid gap-2'>
          {matched.map((landmark) => (
            <li key={landmark.id} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 text-sm'>
              <span className='break-words'>
                {landmark.name}
                {landmark.confirmed ? '' : ` — suggested${distanceText(landmark.distanceM)}`}
              </span>
              {canEdit ? (
                <span className='grid grid-flow-col gap-1.5'>
                  {!landmark.confirmed ? (
                    <MapIconButton
                      quiet
                      small
                      busy={busy === `c${landmark.id}`}
                      label={`That's right: ${landmark.name}`}
                      onClick={() => run(`c${landmark.id}`, () => confirmPhotoLandmark(photo.id, landmark.id), landmark.id)}
                    >
                      <FaCheck aria-hidden='true' />
                    </MapIconButton>
                  ) : null}
                  <MapIconButton
                    quiet
                    small
                    busy={busy === `r${landmark.id}`}
                    label={`Remove ${landmark.name}`}
                    onClick={() => run(`r${landmark.id}`, () => removePhotoLandmark(photo.id, landmark.id))}
                  >
                    <FaTimes aria-hidden='true' />
                  </MapIconButton>
                </span>
              ) : null}
            </li>
          ))}
        </ul>
      ) : (
        <p className='text-sm opacity-80'>No landmarks matched yet.</p>
      )}
      {canEdit && addable.length ? (
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2'>
          <PlainOptionSelect
            id={`add-landmark-${photo.id}`}
            value={adding}
            onChange={(e) => setAdding(e.target.value)}
            placeholder='Add a landmark'
            ariaLabel='Add a landmark'
            options={addable.map((l) => ({ value: l.id, label: l.name }))}
          />
          <MapIconButton
            quiet
            label='Add'
            disabled={!adding}
            busy={busy === 'add'}
            onClick={() =>
              run(
                'add',
                async () => {
                  const result = await addPhotoLandmark(photo.id, adding);
                  setAdding('');
                  return result;
                },
                adding,
              )
            }
          >
            <FaPlus aria-hidden='true' />
          </MapIconButton>
        </div>
      ) : null}
      <InlineAlert>{error}</InlineAlert>
    </section>
  );
}

export default PhotoLandmarkList;
