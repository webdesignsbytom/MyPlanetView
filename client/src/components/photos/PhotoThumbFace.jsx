import React from 'react';
// Icons
import { IoEyeOff } from 'react-icons/io5';
import { FaFilm, FaPlay } from 'react-icons/fa';
// Utils
import { formatVideoLength } from '@/utils/photos/videoLength';

// What a photo tile shows (PhotoThumb, and the tiles being rearranged): the thumbnail,
// and marks for a photo hidden from viewers and a landmark suggestion still waiting
// for a yes. A video (First Class) has a play mark and its length ("1:30"); the tile's
// own label says "Video, 1 minute 30 seconds" (photoLabel), so the marks are hidden from
// screen readers. A video Cloudflare is still converting has no thumbnail yet: a film card
// says "Preparing…" (or "Couldn't prepare" when it failed), as its label does. The
// thumbnail can't be dragged out of the page as an image.
const VIDEO_STATE_MARKS = { PROCESSING: 'Preparing…', FAILED: 'Couldn’t prepare' };
// The photo album's tiles have their place written along the foot (17 Dec 2026, the user's
// redesign): `marksAtTop` puts a video's length and "Landmark?" in the top right instead, and
// `quiet` leaves them off (a tile being chosen has its tick there)

function PhotoThumbFace({ photo, marksAtTop = false, quiet = false }) {
  const waiting = photo.landmarks?.some((l) => !l.confirmed);
  const video = photo.kind === 'VIDEO';
  const stateMark = video ? VIDEO_STATE_MARKS[photo.videoState] : null;
  return (
    <>
      {photo.thumbUrl ? (
        <img src={photo.thumbUrl} alt='' loading='lazy' decoding='async' draggable={false} className='h-full w-full object-cover' />
      ) : video ? (
        <span aria-hidden='true' className='grid h-full w-full content-center justify-items-center gap-1 bg-poster-cream p-1 text-center text-poster-ink'>
          <FaFilm className={`text-2xl ${photo.videoState === 'FAILED' ? 'text-status-critical' : 'text-poster-red'}`} />
          {stateMark ? <span className='text-2xs font-semibold'>{stateMark}</span> : null}
        </span>
      ) : null}
      {video && !stateMark ? (
        <>
          <span
            aria-hidden='true'
            className='absolute left-1/2 top-1/2 grid h-9 w-9 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full border-2 border-poster-cream bg-poster-red-strong text-sm text-poster-cream shadow-paper'
          >
            <FaPlay className='translate-x-px' />
          </span>
          {photo.durationS && !quiet ? (
            <span aria-hidden='true' className={`absolute rounded bg-poster-ink/75 px-1.5 text-2xs font-semibold tabular-nums text-poster-cream ${marksAtTop ? 'right-1.5 top-1.5' : 'bottom-1 left-1'}`}>
              {formatVideoLength(photo.durationS)}
            </span>
          ) : null}
        </>
      ) : null}
      {photo.hidden ? (
        <span className='absolute left-1 top-1 grid h-6 w-6 place-items-center rounded-full bg-colour1 text-colour4' title='Hidden from viewers'>
          <IoEyeOff aria-hidden='true' />
          <span className='sr-only'>Hidden from viewers</span>
        </span>
      ) : null}
      {waiting && !quiet ? (
        <span className={`absolute rounded-full bg-colour1 px-2 text-2xs font-medium text-colour6 ${marksAtTop ? 'right-1.5 top-1.5' : 'bottom-1 right-1'}`}>
          Landmark?
        </span>
      ) : null}
    </>
  );
}

export default PhotoThumbFace;
