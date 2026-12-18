import React from 'react';
// Components
import { SECTION_HEADING_CLASS } from '@/components/map/TicketFoldHeading';
// Utils
import { landmarkLine } from '@/utils/photos/landmarkLine';

// The landmarks matched to a photo, to read ("About this photo"): each by name, a suggestion from
// the photo's location with how far off it is. Nothing when there are none. An editor changes
// them in the edit form, where Save sends every change (PhotoLandmarkFields; 19 Dec 2026, the
// user's wish). Its heading as a country ticket's (a capital at the start only).
function PhotoLandmarkList({ photo }) {
  const matched = photo.landmarks || [];
  if (!matched.length) return null;

  return (
    <section className='grid gap-2' aria-labelledby={`photo-landmarks-${photo.id}`}>
      <h3 id={`photo-landmarks-${photo.id}`} className={SECTION_HEADING_CLASS}>
        Landmarks
      </h3>
      <ul className='grid gap-2 text-sm'>
        {matched.map((landmark) => (
          <li key={landmark.id} className='break-words'>
            {landmarkLine(landmark)}
          </li>
        ))}
      </ul>
    </section>
  );
}

export default PhotoLandmarkList;
