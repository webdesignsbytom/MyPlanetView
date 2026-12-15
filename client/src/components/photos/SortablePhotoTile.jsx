import React from 'react';
import { useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
// Components
import PhotoThumbFace from './PhotoThumbFace';
// Utils
import { photoLabel } from '@/utils/photos/photoLabel';
import { photoTileLook } from '@/utils/photos/photoTile';

// One photo while its gallery is being rearranged: picked up with the mouse, a long
// press on a touch screen, or Space/Enter from the keyboard (SortablePhotoGrid). A
// lifted photo tilts and casts a deeper shadow. No long-press menu or text selection
// on touch screens, and a short swipe still scrolls the panel. `plain`: no cream frame, as
// PhotoThumb's.
function SortablePhotoTile({ photo, plain = false }) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({
    id: photo.id,
    attributes: { roleDescription: 'movable photo' },
  });
  return (
    <li
      ref={setNodeRef}
      style={{ transform: CSS.Transform.toString(transform), transition }}
      className={isDragging ? 'relative z-10' : 'relative'}
    >
      <div
        {...attributes}
        {...listeners}
        aria-label={photoLabel(photo)}
        className={`relative grid aspect-square cursor-grab touch-manipulation select-none overflow-hidden [-webkit-touch-callout:none] focus-visible:outline-2 ${
          photoTileLook(plain)
        } ${isDragging ? 'rotate-2 scale-105 cursor-grabbing shadow-lift' : 'shadow-paper'}`}
        data-plain-photo={plain ? '' : undefined}
      >
        <PhotoThumbFace photo={photo} />
      </div>
    </li>
  );
}

export default SortablePhotoTile;
