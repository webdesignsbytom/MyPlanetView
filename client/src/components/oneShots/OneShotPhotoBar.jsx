import React from 'react';
// Icons
import { FaImages, FaPlus } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
// Utils
import { ONE_SHOT_PHOTOS_MAX } from '@/utils/oneShots/oneShotRules';
import { PHOTO_CHOSEN_RING } from '@/utils/photos/photoTile';

/**
 * A tick's own photos as a bar joined under its dialog's photo (22 Dec 2026, the user's pick from
 * the design lab, "the photo bar from 5"), on the lighter strip: small photos with no frame (the
 * same day, the user's wish: "remove the white borders from the images uploaded"), the one showing
 * at the top (`shown`) ringed in white (never gold), each a press away (`onShow`). The owner and editors
 * (`onAdd`, which opens the form) get a dashed frame with a plus after them while there's room,
 * and with none yet "None of yours yet: up to 5." and Add. Anyone else sees the photos alone, and
 * no bar when there are none. Wider than a phone its end is left empty for the seen stamp, which
 * hangs over it.
 */
function OneShotPhotoBar({ photos, shown = 0, onShow, onAdd = null }) {
  if (!photos.length && !onAdd) return null;
  const theirs = Boolean(onAdd);
  return (
    <div className='grid border-b border-atlas-gold-muted/50 bg-atlas-raised py-3 pl-5 pr-5 nophone:pr-40' data-one-shot-photo-bar=''>
      {photos.length ? (
        <ul className='grid auto-cols-[minmax(0,4rem)] grid-flow-col justify-start gap-2' aria-label={theirs ? 'Your photos of it' : 'Photos of it'}>
          {photos.map((photo, i) => (
            <li key={photo.id} className='grid'>
              <button
                type='button'
                aria-pressed={i === shown}
                onClick={() => onShow(i)}
                className={`relative grid aspect-square w-full overflow-hidden bg-photo-stage shadow-paper ${i === shown ? PHOTO_CHOSEN_RING : 'hover:ring-2 hover:ring-photo-white/70'}`}
                data-one-shot-bar-photo=''
              >
                {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' className='h-full w-full object-cover' /> : null}
                <span className='sr-only'>{`Show photo ${i + 1}`}</span>
              </button>
            </li>
          ))}
          {theirs && photos.length < ONE_SHOT_PHOTOS_MAX ? (
            <li className='grid'>
              <button
                type='button'
                onClick={onAdd}
                aria-label='Add photos'
                className='grid aspect-square w-full place-items-center rounded-sm border-2 border-dashed border-atlas-gold-muted/60 text-atlas-gold hover:border-atlas-gold'
                data-one-shot-add-photo=''
              >
                <FaPlus aria-hidden='true' />
              </button>
            </li>
          ) : null}
        </ul>
      ) : (
        <div className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3' data-one-shot-no-photos=''>
          <FaImages aria-hidden='true' className='text-xl text-atlas-gold' />
          <p className='text-sm'>{`None of yours yet: up to ${ONE_SHOT_PHOTOS_MAX}.`}</p>
          <Button quiet small onClick={onAdd} ariaLabel='Add photos'>
            <FaPlus aria-hidden='true' className='self-center text-xs' />
            <span>Add</span>
          </Button>
        </div>
      )}
    </div>
  );
}

export default OneShotPhotoBar;
