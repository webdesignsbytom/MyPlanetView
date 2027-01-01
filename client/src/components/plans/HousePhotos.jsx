import React from 'react';
// Icons
import { FaPlay } from 'react-icons/fa';
// Utils
import { PHOTO_FRAME } from '@/utils/photos/photoTile';

// Each photo's tilt, a little either way, as photos dropped on a desk
const TILTS = ['-rotate-3', 'rotate-2', 'rotate-3', '-rotate-2', 'rotate-2', '-rotate-3', '-rotate-1', 'rotate-3'];

/**
 * Lots of little travel photos on an advert (`photos`, each `{ webp, avif }`, and `video: true` for
 * one drawn as a video; 29 Dec 2026, the user's wish: "lots of little images all angled
 * slightly"), each in the site's white photo frame, as the gallery's, and tilted a little, laid out
 * by `className` (the grid's columns and room). A video wears the gallery's own play mark
 * (components/photos/PhotoThumbFace.jsx). Not the heroes' deckle-edged prints: this small, their
 * scallops read as a stamp's perforations.
 */
function HousePhotos({ photos, className = 'grid-cols-4 content-center gap-3 p-4 sm:grid-cols-2 sm:gap-4 sm:p-6' }) {
  return (
    <span className={`grid ${className}`} data-house-art='photos'>
      {photos.map((photo, at) => (
        <span key={photo.webp} className={`relative block ${TILTS[at % TILTS.length]}`}>
          <picture className={`block aspect-[3/2] overflow-hidden border-4 shadow-lift ${PHOTO_FRAME}`}>
            <source type='image/avif' srcSet={photo.avif} />
            <img src={photo.webp} alt='' loading='lazy' decoding='async' draggable={false} className='block size-full object-cover' />
          </picture>
          {photo.video ? (
            <span
              data-house-video=''
              className='absolute left-1/2 top-1/2 grid size-7 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full border-2 border-poster-cream bg-poster-red-strong text-xs text-poster-cream shadow-paper sm:size-9 sm:text-sm'
            >
              <FaPlay className='translate-x-px' />
            </span>
          ) : null}
        </span>
      ))}
    </span>
  );
}

export default HousePhotos;
