import React, { memo } from 'react';
// Components
import PhotoThumbFace from './PhotoThumbFace';
// Utils
import { photoLabel } from '@/utils/photos/photoLabel';
import { photoTileLook } from '@/utils/photos/photoTile';

// One photo in a grid: opens the viewer. Marks photos hidden from viewers, and
// landmark suggestions still waiting for a yes (PhotoThumbFace).
// `plain` (a country's ticket; 16 Dec 2026, the user's wish: only its landmarks are prints): the
// photo alone, edge to edge, with no cream frame round it.
function PhotoThumb({ photo, onOpen, plain = false }) {
  return (
    <button
      type='button'
      onClick={() => onOpen(photo)}
      className={`relative grid aspect-square overflow-hidden shadow-paper focus-visible:outline-2 ${photoTileLook(plain)}`}
      aria-label={`Open ${photoLabel(photo)}`}
      data-plain-photo={plain ? '' : undefined}
    >
      <PhotoThumbFace photo={photo} />
    </button>
  );
}

export default memo(PhotoThumb);
