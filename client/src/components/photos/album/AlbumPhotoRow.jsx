import React, { memo } from 'react';
// Icons
import { FaCheck } from 'react-icons/fa';
// Components
import PhotoThumbFace from '@/components/photos/PhotoThumbFace';
// Utils
import { photoLabel } from '@/utils/photos/photoLabel';
import { photoLine, photoName } from '@/utils/photos/albumLayout';
import { formatVideoLength } from '@/utils/photos/videoLength';

/**
 * One photo in the photo album's list (17 Dec 2026, the user's redesign: its grid or list
 * buttons): a small picture, its name (its caption, else where it was taken) and a line with
 * where and when it was taken, a video's length at its end (a hidden one's mark on its picture). Pressing it
 * opens it, or chooses it while photos are being chosen (`selecting`, `chosen`), as a tile.
 * `place` is where it was taken, as its tile says (albumLayout photoPlace).
 */
function AlbumPhotoRow({ photo, place = null, selecting = false, chosen = false, onPress }) {
  const label = photoLabel(photo);
  return (
    <button
      type='button'
      onClick={() => onPress(photo)}
      aria-label={selecting ? `Choose ${label}` : `Open ${label}`}
      aria-pressed={selecting ? chosen : undefined}
      data-album-photo={photo.id}
      className={`grid w-full cursor-pointer items-center gap-3 rounded-lg border p-2 text-left transition hover:bg-atlas-gold/10 focus-visible:outline-2 motion-reduce:transition-none ${
        selecting ? 'grid-cols-[1.75rem_5rem_minmax(0,1fr)_auto]' : 'grid-cols-[5rem_minmax(0,1fr)_auto]'
      } ${chosen ? 'border-atlas-gold-bright bg-atlas-gold/10' : 'border-atlas-gold-muted/50'}`}
    >
      {selecting ? (
        <span
          aria-hidden='true'
          className={`grid size-7 place-items-center rounded-full border-2 text-sm ${chosen ? 'border-atlas-gold-bright bg-atlas-gold-bright text-atlas-night' : 'border-atlas-gold-muted'}`}
        >
          {chosen ? <FaCheck /> : null}
        </span>
      ) : null}
      <span className='relative grid aspect-[4/3] w-20 overflow-hidden border-2 border-photo-white bg-atlas-field shadow-paper' data-album-row-photo=''>
        <PhotoThumbFace photo={photo} quiet />
      </span>
      <span className='grid min-w-0 gap-0.5'>
        <span className='truncate font-semibold text-atlas-cream'>{photoName(photo, place)}</span>
        <span className='truncate text-sm text-atlas-muted'>{photoLine(photo, place)}</span>
      </span>
      <span aria-hidden='true' className='text-sm text-atlas-muted'>
        {photo.kind === 'VIDEO' && photo.durationS ? <span className='tabular-nums'>{formatVideoLength(photo.durationS)}</span> : null}
      </span>
    </button>
  );
}

export default memo(AlbumPhotoRow);
