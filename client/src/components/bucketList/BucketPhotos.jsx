import React, { useState } from 'react';
// Utils
import { PHOTO_CHOSEN_RING, PHOTO_FRAME } from '@/utils/photos/photoTile';

/**
 * A ticked item's photos (a bucket list item done): the one shown large, the rest a press
 * away beneath it, as Life's One Shots' own photos, each in the site's white frame, the one
 * shown with the white chosen ring (PHOTO_CHOSEN_RING). `photos` are the tick's, `[{ id, thumbUrl, displayUrl }]`;
 * videos show their picture.
 */
function BucketPhotos({ photos, title }) {
  const [shown, setShown] = useState(0);
  if (!photos?.length) return null;
  const at = Math.min(shown, photos.length - 1);
  const current = photos[at];
  return (
    <figure className='grid gap-2' data-bucket-photos={photos.length}>
      <img
        src={current.displayUrl || current.thumbUrl}
        alt={`Photo ${at + 1} of ${photos.length}: ${title}`}
        className={`aspect-[4/3] w-full border-4 ${PHOTO_FRAME} object-cover shadow-paper`}
      />
      {photos.length > 1 ? (
        <ul className='grid grid-cols-5 gap-1.5' aria-label='Its photos'>
          {photos.map((photo, i) => (
            <li key={photo.id}>
              <button
                type='button'
                aria-pressed={i === at}
                onClick={() => setShown(i)}
                className={`relative grid aspect-square w-full overflow-hidden border-4 ${PHOTO_FRAME} shadow-paper ${i === at ? PHOTO_CHOSEN_RING : ''}`}
              >
                {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' className='h-full w-full object-cover' /> : null}
                <span className='sr-only'>{`Show photo ${i + 1}`}</span>
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </figure>
  );
}

export default BucketPhotos;
