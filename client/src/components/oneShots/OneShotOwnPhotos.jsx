import React from 'react';
// Icons
import { FaImages } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
// Utils
import { ONE_SHOT_PHOTOS_MAX } from '@/utils/oneShots/oneShotRules';
import { ONE_SHOT_PHOTO_LEGEND } from '@/utils/oneShots/oneShotWords';

/**
 * A tick's own photos, written out with it (OneShotTickDetails; 18 Dec 2026, the user's wish: "we
 * still have space for the persons images to be on the ticked items"): "Your photos · 2/5", a
 * label as the form's are, centred, over the photos three to a row, each a press away from the
 * top of the dialog (`shown`, `onShow`). With none, `onAdd` (the owner and editors) offers to add
 * some, opening the form; anyone else sees nothing.
 */
function OneShotOwnPhotos({ photos, shown = 0, onShow, onAdd = null }) {
  if (!photos.length && !onAdd) return null;
  return (
    <div className='grid gap-2' data-one-shot-own-photo-list=''>
      <p className='text-center text-sm font-medium'>
        {ONE_SHOT_PHOTO_LEGEND}
        <span aria-hidden='true'>{` · ${photos.length}/${ONE_SHOT_PHOTOS_MAX}`}</span>
      </p>
      {photos.length ? (
        <ul className='grid grid-cols-3 gap-2' aria-label='Your photos of it'>
          {photos.map((photo, i) => (
            <li key={photo.id} className='grid'>
              <button
                type='button'
                aria-pressed={i === shown}
                onClick={() => onShow(i)}
                className={`relative grid aspect-square w-full overflow-hidden rounded-md border-2 bg-photo-stage ${i === shown ? 'border-(--atlas-gold-bright)' : 'border-atlas-gold-muted/50 hover:border-atlas-gold'}`}
              >
                {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' className='h-full w-full object-cover' /> : null}
                <span className='sr-only'>{`Show photo ${i + 1}`}</span>
              </button>
            </li>
          ))}
        </ul>
      ) : (
        <div className='grid justify-items-center gap-3 rounded-md border-2 border-dashed border-atlas-gold-muted/60 px-4 py-6 text-center' data-one-shot-no-photos=''>
          <FaImages aria-hidden='true' className='text-3xl text-atlas-gold' />
          <p className='text-sm'>{`None yet: add up to ${ONE_SHOT_PHOTOS_MAX} of your photos.`}</p>
          <Button quiet small onClick={onAdd}>
            <FaImages aria-hidden='true' className='self-center text-sm' />
            <span>Add photos</span>
          </Button>
        </div>
      )}
    </div>
  );
}

export default OneShotOwnPhotos;
