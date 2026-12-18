import React from 'react';
// Icons
import { FaCheck, FaTimes } from 'react-icons/fa';
// Hooks
import useLandmarks from '@/hooks/useLandmarks';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import MapIconButton from '@/components/map/MapIconButton';
import { SECTION_HEADING_CLASS } from '@/components/map/TicketFoldHeading';
// Utils
import { chooseLandmark, confirmLandmark, draftedLandmarks, hasConfirmedLandmark, removeLandmark } from '@/utils/photos/photoEditDraft';
import { landmarkLine } from '@/utils/photos/landmarkLine';

/**
 * A photo's landmarks in its edit form (PhotoEditForm; 19 Dec 2026, the user's wish: "having to
 * press the + icon to save a landmark makes no sense … have the save button do all the saving"):
 * nothing here saves. A suggestion from the photo's location is said to be right with its tick, a
 * landmark taken off with its cross, and one of the country's (`countryCode`, the form's) chosen in
 * the box; the form's Save sends them all (`draft`, utils/photos/photoEditDraft.js, changed with
 * `onDraft`). A photo is taken at one landmark, so once it has one the box goes; taking that off
 * brings it back. `landmarks` are the photo's own, as saved.
 */
function PhotoLandmarkFields({ photoId, landmarks = [], draft, onDraft, countryCode }) {
  const { landmarks: available } = useLandmarks(countryCode, { enabled: Boolean(countryCode) });
  const shown = draftedLandmarks(landmarks, draft);
  const addable = available.filter((landmark) => !shown.some((match) => match.id === landmark.id));
  const hasOne = hasConfirmedLandmark(landmarks, draft);
  const headingId = `photo-landmarks-${photoId}`;

  return (
    <section className='grid gap-2' aria-labelledby={headingId} data-photo-landmark-fields=''>
      <h3 id={headingId} className={SECTION_HEADING_CLASS}>
        Landmarks
      </h3>
      {shown.length ? (
        <ul className='grid gap-2'>
          {shown.map((landmark) => (
            <li key={landmark.id} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 text-sm' data-photo-landmark={landmark.id}>
              <span className='break-words'>{landmarkLine(landmark)}</span>
              <span className='grid grid-flow-col gap-1.5'>
                {!landmark.confirmed ? (
                  <MapIconButton quiet small label={`That's right: ${landmark.name}`} onClick={() => onDraft(confirmLandmark(draft, landmark.id))}>
                    <FaCheck aria-hidden='true' />
                  </MapIconButton>
                ) : null}
                <MapIconButton quiet small label={`Remove ${landmark.name}`} onClick={() => onDraft(removeLandmark(draft, landmark.id))}>
                  <FaTimes aria-hidden='true' />
                </MapIconButton>
              </span>
            </li>
          ))}
        </ul>
      ) : (
        <p className='text-sm opacity-80'>No landmarks matched yet.</p>
      )}
      {!hasOne && addable.length ? (
        <PlainOptionSelect
          id={`add-landmark-${photoId}`}
          value={draft.add}
          onChange={(e) => onDraft(chooseLandmark(draft, e.target.value))}
          placeholder='Add a landmark'
          ariaLabel='Add a landmark'
          options={addable.map((landmark) => ({ value: landmark.id, label: landmark.name }))}
        />
      ) : null}
    </section>
  );
}

export default PhotoLandmarkFields;
