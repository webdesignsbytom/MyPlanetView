import React from 'react';

/**
 * A seen thing's ticket stub (TripSeen): its photo from the trip, reaching the ticket's dashed
 * line with no frame (20 Dec 2026, the user's wish: "the images should be edge to edge with no
 * border"), else `icon` as a gold rubber stamp on the stub.
 */
function TripSeenPicture({ photo, icon }) {
  return photo?.thumbUrl ? (
    <span className='relative block min-h-20 overflow-hidden rounded-l-[7px] bg-atlas-deep' data-seen-picture='photo'>
      <img src={photo.thumbUrl} alt='' loading='lazy' className='absolute inset-0 size-full object-cover' />
    </span>
  ) : (
    <span className='grid min-h-20 place-items-center' data-seen-picture='icon'>
      <span aria-hidden='true' className='grid size-11 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-lg text-atlas-gold'>
        {icon}
      </span>
    </span>
  );
}

export default TripSeenPicture;
