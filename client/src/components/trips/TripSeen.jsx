import React from 'react';
// Icons
import { FaBinoculars, FaLandmark } from 'react-icons/fa';
// Hooks
import useTripSeen from '@/hooks/useTripSeen';
// Components
import PaperCard from '@/components/common/PaperCard';
import TripSeenPicture from './TripSeenPicture';
// Utils
import { ONE_SHOT_BY_KEY } from '@/utils/oneShots/oneShotItems';
import { seenWords } from '@/utils/oneShots/oneShotWords';
import { photoCountWords } from '@/utils/photos/photoFolders';

const landmarkLine = (landmark) =>
  [
    landmark.how === 'photo' ? `Stamped by ${photoCountWords(landmark.photoCount)}` : 'Ticked as been here',
    landmark.isUnesco ? 'World Heritage Site' : null,
  ]
    .filter(Boolean)
    .join(' · ');

/**
 * What was seen on the trip (docs/API.md "Seen on a trip"; 15 Dec 2026, the user's wish: "the
 * 2015 trip i went to somewhere and saw a monument and a bear ... i also see them in my 2015
 * folder"): the landmarks its photos stamped or its stops ticked, and the Life's One Shots seen
 * on it, each with a photo of it from the trip when there's one. Nothing shows until there's
 * something to show. A share link (`shareCode`) shows the trip's.
 */
function TripSeen({ trip, shareCode = null }) {
  const { seen } = useTripSeen({ tripId: trip.id, shareCode });
  const landmarks = seen?.landmarks ?? [];
  const oneShots = (seen?.oneShots ?? []).filter((shot) => ONE_SHOT_BY_KEY.has(shot.itemKey));
  if (!landmarks.length && !oneShots.length) return null;

  return (
    <PaperCard title='Seen on this trip' titleId='trip-seen-heading'>
      <div className='grid gap-4' data-trip-seen=''>
        {landmarks.length ? (
          <section className='grid gap-2' aria-labelledby='trip-seen-landmarks'>
            <h3 id='trip-seen-landmarks' className='text-sm font-semibold uppercase tracking-wide'>
              Landmarks
            </h3>
            <ul className='grid gap-2 sm:grid-cols-2'>
              {landmarks.map((landmark) => (
                <li key={landmark.id} className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3' data-seen-landmark={landmark.slug}>
                  <TripSeenPicture photo={landmark.photo} icon={<FaLandmark />} />
                  <span className='grid'>
                    <span className='font-semibold leading-tight'>{landmark.name}</span>
                    <span className='text-xs opacity-80'>{landmarkLine(landmark)}</span>
                  </span>
                </li>
              ))}
            </ul>
          </section>
        ) : null}
        {oneShots.length ? (
          <section className='grid gap-2' aria-labelledby='trip-seen-one-shots'>
            <h3 id='trip-seen-one-shots' className='text-sm font-semibold uppercase tracking-wide'>
              Life’s One Shots
            </h3>
            <ul className='grid gap-2 sm:grid-cols-2'>
              {oneShots.map((shot) => (
                <li key={shot.itemKey} className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3' data-seen-one-shot={shot.itemKey}>
                  <TripSeenPicture photo={shot.photo} icon={<FaBinoculars />} />
                  <span className='grid'>
                    <span className='font-semibold leading-tight'>{ONE_SHOT_BY_KEY.get(shot.itemKey).name}</span>
                    <span className='text-xs opacity-80'>{seenWords(shot) || 'On this trip'}</span>
                  </span>
                </li>
              ))}
            </ul>
          </section>
        ) : null}
      </div>
    </PaperCard>
  );
}

export default TripSeen;
