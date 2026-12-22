import React, { Suspense, lazy, useId, useState } from 'react';
// Icons
import { FiImage, FiUpload, FiX } from 'react-icons/fi';
// Components
import TickLabel from './TickLabel';
import Button from '@/components/common/Button';
import PhotoUploadDialog from '@/components/photos/PhotoUploadDialog';
// The photo album, opened over the form to choose in, when it's first wanted
const AlbumPickerDialog = lazy(() => import('@/components/photos/album/AlbumPickerDialog'));
// Utils
import { MOMENT_PHOTOS_MAX } from '@/utils/moments/momentKinds';
import { PHOTO_FRAME } from '@/utils/photos/photoTile';

// The two buttons, as tall as the form's fields and as rounded, each filling its half
const SOURCE = 'grid [&>button]:w-full [&>button]:items-center [&>button]:rounded-md! [&>button]:[--btn-pad-y:0.55rem]';
const FULL_TEXT = 'That’s the most one tick can have. Take one off to choose another.';

/**
 * The tick's photos (18 Dec 2026, the user's design): "Photos" with its picture and the count on
 * the row's right ("0 / 20"), the ones chosen as small tiles (each with a cross to take it off),
 * then two buttons, side by side from sm (one above the other on a phone): "Choose from albums",
 * which opens the map's photo album over the form to choose in (AlbumPickerDialog), and, given
 * `upload` (the form's PhotoUploader, whose new photos join the tick as they're saved), "Upload
 * photos", which opens it in a dialog of its own over the form (PhotoUploadDialog, as Life's One
 * Shots' tick: 19 Dec 2026, the user's wish), with how many are chosen of the 20, small previews
 * and "Done"; photos still on their way when it closes carry on and join the tick.
 * `chosen` is `[{ id, thumbUrl }]` in order; `trips` the map's own, for the album's trips' folders.
 */
function BucketTickPhotos({ source, chosen, onChange, upload = null, trips = null }) {
  const uid = useId();
  const [picking, setPicking] = useState(false);
  const [uploading, setUploading] = useState(false);
  const full = chosen.length >= MOMENT_PHOTOS_MAX;

  return (
    <div role='group' aria-labelledby={`${uid}-name`} className='grid content-start gap-3' data-tick-photos=''>
      <TickLabel
        as='span'
        id={`${uid}-name`}
        icon={<FiImage />}
        end={
          <span aria-hidden='true' className='text-base text-atlas-cream' data-tick-photo-count=''>
            {`${chosen.length} / ${MOMENT_PHOTOS_MAX}`}
          </span>
        }
      >
        Photos
      </TickLabel>
      {/* Read out as it changes, in words */}
      <span className='sr-only' aria-live='polite'>
        {`${chosen.length} of ${MOMENT_PHOTOS_MAX} chosen`}
      </span>

      {chosen.length ? (
        <ul className='grid grid-cols-5 gap-2 sm:grid-cols-6' aria-label='Chosen photos'>
          {chosen.map((photo, i) => (
            <li key={photo.id} className={`relative grid aspect-square overflow-hidden border-2 ${PHOTO_FRAME} shadow-paper`} data-tick-photo={photo.id}>
              {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' className='h-full w-full object-cover' /> : null}
              <button
                type='button'
                onClick={() => onChange(chosen.filter((p) => p.id !== photo.id))}
                aria-label={`Take photo ${i + 1} off`}
                title='Take it off'
                className='absolute right-1 top-1 grid size-6 place-items-center rounded-full border border-atlas-gold bg-atlas-panel text-xs text-atlas-cream transition hover:bg-atlas-gold hover:text-atlas-panel'
              >
                <FiX aria-hidden='true' />
              </button>
            </li>
          ))}
        </ul>
      ) : null}
      {full ? <p className='text-xs text-atlas-muted'>{FULL_TEXT}</p> : null}

      <div className={`grid gap-3 ${upload ? 'sm:grid-cols-2' : ''}`} data-photo-picker-actions=''>
        <span className={SOURCE} data-photo-source='albums'>
          <Button quiet ariaLabel='Choose from your albums' onClick={() => setPicking(true)}>
            <FiImage aria-hidden='true' className='self-center text-lg' />
            <span>Choose from albums</span>
          </Button>
        </span>
        {upload ? (
          <span className={SOURCE} data-photo-source='upload'>
            <Button quiet ariaLabel='Upload new photos' onClick={() => setUploading(true)}>
              <FiUpload aria-hidden='true' className='self-center text-lg' />
              <span>Upload photos</span>
            </Button>
          </span>
        ) : null}
      </div>

      {uploading && upload ? (
        <PhotoUploadDialog count={chosen.length} max={MOMENT_PHOTOS_MAX} fullText={FULL_TEXT} onClose={() => setUploading(false)}>
          {upload}
        </PhotoUploadDialog>
      ) : null}

      {picking ? (
        <Suspense fallback={null}>
          <AlbumPickerDialog
            source={source}
            chosen={chosen}
            onChange={onChange}
            max={MOMENT_PHOTOS_MAX}
            fullText={FULL_TEXT}
            trips={trips || undefined}
            onClose={() => setPicking(false)}
          />
        </Suspense>
      ) : null}
    </div>
  );
}

export default BucketTickPhotos;
