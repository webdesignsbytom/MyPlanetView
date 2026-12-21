import React, { memo } from 'react';
// Icons
import { FaCheck } from 'react-icons/fa';
// Components
import PhotoThumbFace from '@/components/photos/PhotoThumbFace';
// Utils
import { photoLabel } from '@/utils/photos/photoLabel';
import { PHOTO_TILE_PLAIN } from '@/utils/photos/photoTile';

/**
 * One photo in the photo album's tiles (17 Dec 2026, the user's redesign): the picture alone,
 * edge to edge, square-cornered, touching the tiles round it (21 Dec 2026, the user's wish: no
 * white frame and no gap; a print in the landmark cards' white frame from 19 Dec), where it was
 * taken along its foot over a shade (`caption`). A focused one is raised over its neighbours, or
 * they'd cover its ring. Pressing it opens it (`onPress(photo)`); while photos are being chosen
 * (`selecting`) it's chosen or not instead (`aria-pressed`), a gold tick in its corner and a gold
 * ring just inside its edge when it is (inside, as a ring outside would lie under its neighbours).
 */
function AlbumPhotoTile({ photo, caption = null, selecting = false, chosen = false, onPress }) {
  const label = photoLabel(photo);
  return (
    <button
      type='button'
      onClick={() => onPress(photo)}
      aria-label={selecting ? `Choose ${label}` : `Open ${label}`}
      aria-pressed={selecting ? chosen : undefined}
      data-album-photo={photo.id}
      className={`relative grid aspect-[4/3] w-full cursor-pointer overflow-hidden focus-visible:outline-2 ${PHOTO_TILE_PLAIN}`}
    >
      <PhotoThumbFace photo={photo} marksAtTop quiet={selecting} />
      {caption ? (
        <span
          aria-hidden='true'
          data-album-caption=''
          className='pointer-events-none absolute inset-x-0 bottom-0 truncate bg-linear-to-t from-photo-stage/80 via-photo-stage/45 to-transparent px-2.5 pb-1.5 pt-7 text-left text-sm font-semibold text-atlas-cream'
        >
          {caption}
        </span>
      ) : null}
      {selecting ? (
        <span
          aria-hidden='true'
          className={`absolute right-1.5 top-1.5 grid size-7 place-items-center rounded-full border-2 text-sm ${
            chosen ? 'border-atlas-gold-bright bg-atlas-gold-bright text-atlas-night' : 'border-atlas-cream bg-photo-stage/40'
          }`}
        >
          {chosen ? <FaCheck /> : null}
        </span>
      ) : null}
      {/* Last, so the caption's shade never dims it */}
      {chosen ? <span aria-hidden='true' data-album-chosen-ring='' className='pointer-events-none absolute inset-0 ring-4 ring-atlas-gold-bright ring-inset' /> : null}
    </button>
  );
}

export default memo(AlbumPhotoTile);
