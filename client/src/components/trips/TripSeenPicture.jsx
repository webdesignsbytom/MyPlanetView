import React from 'react';

/** A small square picture of something seen on a trip: its photo from the trip, else `icon`. */
function TripSeenPicture({ photo, icon }) {
  return photo?.thumbUrl ? (
    <img src={photo.thumbUrl} alt='' loading='lazy' className='aspect-square w-14 rounded-md bg-field object-cover' />
  ) : (
    <span aria-hidden='true' className='grid aspect-square w-14 place-items-center rounded-md bg-field text-xl opacity-70'>
      {icon}
    </span>
  );
}

export default TripSeenPicture;
