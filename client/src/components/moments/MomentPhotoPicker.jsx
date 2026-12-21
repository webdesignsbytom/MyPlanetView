import React, { Suspense, lazy, useState } from 'react';
// Icons
import { FaCheck, FaImages, FaUpload } from 'react-icons/fa';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
// Components
import Button from '@/components/common/Button';
import CheckboxInput from '@/components/ui/CheckboxInput';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import PhotoSourceCard from './PhotoSourceCard';
import PhotoUploadDialog from '@/components/photos/PhotoUploadDialog';
// The photo album, opened to choose from, when it's first wanted
const AlbumPickerDialog = lazy(() => import('@/components/photos/album/AlbumPickerDialog'));
// Utils
import { MOMENT_PHOTOS_MAX } from '@/utils/moments/momentKinds';
import { photoLabel } from '@/utils/photos/photoLabel';
import { PHOTO_CHOSEN_RING, PHOTO_FRAME } from '@/utils/photos/photoTile';

// Every photo in the white frame the site's photos have (the landmark cards', the album's; 21 Dec
// 2026, the user's wish: never cream), a chosen one, and the card's cover, with the album's gold
// ring outside it
const TILE = `relative grid aspect-square overflow-hidden border-4 ${PHOTO_FRAME} shadow-paper`;
// A chosen photo, compact (Life's One Shots' form)
const CHOSEN_TILE = TILE;
// Compact, each button shaped as the form's fields are: their rounded corners and their height
// (18 Dec 2026, the user's wish: "shape the buttons like the inputs as a rounded rectangle")
const FIELD_SHAPED = 'grid [&>button]:rounded-md! [&>button]:[--btn-pad-y:0.5rem]';

// A chosen photo's tile: its thumbnail, and a red check stamp in the corner
function ChosenMark() {
  return (
    <span className='absolute right-1 top-1 grid h-6 w-6 place-items-center rounded-full border-2 border-poster-cream bg-poster-red-strong text-xs text-poster-cream'>
      <FaCheck aria-hidden='true' />
    </span>
  );
}

/**
 * Up to 20 of the map's photos for a moment (nothing is uploaded). `chosen` is
 * `[{ id, thumbUrl }]` in order. The photos offered come from `source` (a country's on
 * the map, or a trip's); `wholeMap` (a map editor's) adds a switch for every photo on
 * the map. Chosen photos stay chosen whatever is listed. `max` is a pin's visit's 50
 * (components/countryMap/PinVisitForm.jsx), with `fullText` saying so. `photosOnly` leaves
 * videos out; `coverLabel` ("On the card": Life's One Shots, 26 Nov 2026) marks the first
 * chosen photo so (compact, for screen readers only), every other one a button that puts it
 * first. `legend` names the set.
 *
 * Two boxes drawn the same open its two ways in (15 Dec 2026, the user's wish: "2 containers
 * designed the same for choose from albums and one for upload images"; PhotoSourceCard):
 * "Choose from your albums", the map's photos to tick, and, when `upload` is given (the
 * form's PhotoUploader, whose new photos the form adds as they're saved), "Upload new photos".
 * One is open at a time, under them; side by side from sm, one above the other on a phone.
 * `compact` (Life's One Shots' dialog, 18 Dec 2026, the user's design): instead, two buttons side
 * by side on every screen, "Albums" and "Upload" (the site's blue ones), shaped as the form's fields
 * are (rounded rectangles, as tall), and the count beside the legend ("Your photos · 0/5"), which is
 * a label as the form's others are, centred over the buttons. Its "Albums" opens the map's photo
 * album over the form to choose in (AlbumPickerDialog: the toolbar's album's own views; the user's
 * wish: "if it can open the album container we already have in the menu bar that would be great"),
 * `trips` the map's own for its trips' folders; its "Upload" opens `upload` in a dialog of its own
 * over the form (PhotoUploadDialog; the user's wish: "a new container over the top").
 */
function MomentPhotoPicker({
  idPrefix,
  source,
  wholeMap = null,
  chosen,
  onChange,
  max = MOMENT_PHOTOS_MAX,
  fullText = 'That’s the most a moment can have. Untick one to choose another.',
  photosOnly = false,
  coverLabel = null,
  legend = 'Photos',
  upload = null,
  compact = false,
  trips = null,
}) {
  // Compact: the photo album open over the form to choose from, or the upload
  const [picking, setPicking] = useState(false);
  const [uploading, setUploading] = useState(false);
  // Which part is open under the boxes: the albums, the upload, or neither
  const [opened, setOpened] = useState(null);
  // The uploader stays mounted once opened, hidden while the albums show, so a photo on its
  // way up carries on
  const [uploadShown, setUploadShown] = useState(false);
  const open = opened === 'albums';
  const toggleOpened = (part) => {
    if (part === 'upload') setUploadShown(true);
    setOpened((now) => (now === part ? null : part));
  };
  const [everywhere, setEverywhere] = useState(false);
  const photos = usePhotoPage({ ...(everywhere && wholeMap ? wholeMap : source), enabled: open });
  const chosenIds = new Set(chosen.map((p) => p.id));
  const full = chosen.length >= max;
  const listed = photosOnly ? photos.photos.filter((p) => p.kind !== 'VIDEO') : photos.photos;
  const listedIds = new Set(listed.map((p) => p.id));
  // Chosen photos the list doesn't show (another country, say) come first
  const offered = open ? [...chosen.filter((p) => !listedIds.has(p.id)), ...listed] : [];
  const putFirst = (photo) => onChange([photo, ...chosen.filter((p) => p.id !== photo.id)]);

  const toggle = (photo) =>
    onChange(chosenIds.has(photo.id) ? chosen.filter((p) => p.id !== photo.id) : [...chosen, { id: photo.id, thumbUrl: photo.thumbUrl }]);

  return (
    <fieldset className='grid gap-2'>
      {/* Compact, a label as the form's others are, centred over its two buttons (18 Dec 2026,
          the user's wish) */}
      <legend className={compact ? 'w-full pb-2 text-center text-sm font-medium' : 'font-travel text-base uppercase tracking-wide text-poster-brown'}>
        {legend}
        {/* Out of the group's name; read out as it changes below */}
        {compact ? <span aria-hidden='true'>{` · ${chosen.length}/${max}`}</span> : null}
      </legend>
      {compact ? (
        <span className='sr-only' aria-live='polite'>
          {`${chosen.length} of ${max} chosen`}
        </span>
      ) : null}
      {!open && chosen.length ? (
        // Compact, the photos bigger, three to a row as the dialog's own list of them, in the site's
        // white photo frame, and the first one's "On the card" said to screen readers only (19 Dec
        // 2026, the user's report: "The image added is tiny. Has the wrong colour background. And i
        // dont see why we need that text saying on the card"); a press on another still puts it first
        <ul className={compact ? 'grid grid-cols-3 gap-2' : 'grid grid-cols-5 gap-1.5'} aria-label='Chosen photos' data-chosen-photos=''>
          {chosen.map((photo, i) =>
            coverLabel && i > 0 ? (
              <li key={photo.id}>
                <button
                  type='button'
                  onClick={() => putFirst(photo)}
                  title={`Put it ${coverLabel.toLowerCase()}`}
                  className={`${compact ? CHOSEN_TILE : `${TILE} hover:ring-2 hover:ring-atlas-gold-muted`} w-full`}
                >
                  {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' draggable={false} className='h-full w-full object-cover' /> : null}
                  <span className='sr-only'>{`Put photo ${i + 1} ${coverLabel.toLowerCase()}`}</span>
                </button>
              </li>
            ) : (
              <li
                key={photo.id}
                className={compact ? CHOSEN_TILE : `${TILE} ${coverLabel ? PHOTO_CHOSEN_RING : ''}`}
                data-cover-photo={coverLabel ? '' : undefined}
              >
                {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' className='h-full w-full object-cover' /> : null}
                {coverLabel ? (
                  compact ? (
                    <span className='sr-only'>{coverLabel}</span>
                  ) : (
                    <span className='absolute inset-x-0 bottom-0 bg-poster-red px-1 text-center text-2xs font-semibold leading-tight text-poster-red-ink'>{coverLabel}</span>
                  )
                ) : null}
              </li>
            ),
          )}
        </ul>
      ) : null}
      {compact ? (
        <div className='grid grid-cols-2 gap-2' data-photo-picker-actions=''>
          <span className={FIELD_SHAPED} data-photo-source='albums'>
            <Button quiet ariaLabel='Choose from your albums' onClick={() => setPicking(true)}>
              <FaImages aria-hidden='true' className='self-center text-sm' />
              <span>Albums</span>
            </Button>
          </span>
          {upload ? (
            <span className={FIELD_SHAPED} data-photo-source='upload'>
              <Button quiet ariaLabel='Upload new photos' onClick={() => setUploading(true)}>
                <FaUpload aria-hidden='true' className='self-center text-sm' />
                <span>Upload</span>
              </Button>
            </span>
          ) : null}
        </div>
      ) : (
        <div className={`grid gap-2 ${upload ? 'sm:grid-cols-2' : ''}`} data-photo-picker-actions=''>
          <PhotoSourceCard
            icon={<FaImages />}
            title='Choose from your albums'
            line={`${chosen.length} of ${max} chosen`}
            live
            expanded={open}
            controls={`${idPrefix}-albums`}
            onClick={() => toggleOpened('albums')}
            data-photo-source='albums'
          />
          {upload ? (
            <PhotoSourceCard
              icon={<FaUpload />}
              title='Upload new photos'
              line='From your phone or computer'
              expanded={opened === 'upload'}
              controls={`${idPrefix}-upload`}
              onClick={() => toggleOpened('upload')}
              data-photo-source='upload'
            />
          ) : null}
        </div>
      )}

      {uploadShown && upload && !compact ? (
        <div
          id={`${idPrefix}-upload`}
          hidden={opened !== 'upload'}
          className='grid gap-2 rounded-lg border border-atlas-gold-muted/40 p-3'
          data-photo-source-part='upload'
        >
          {upload}
        </div>
      ) : null}

      {open ? (
        <div id={`${idPrefix}-albums`} className='grid gap-2 rounded-lg border border-atlas-gold-muted/40 p-3' data-photo-source-part='albums'>
          {wholeMap ? (
            <CheckboxInput
              id={`${idPrefix}-everywhere`}
              checked={everywhere}
              onChange={(e) => setEverywhere(e.target.checked)}
              label='Show photos from anywhere on the map'
            />
          ) : null}
          {offered.length ? (
            <ul className='grid grid-cols-3 gap-2 sm:grid-cols-4'>
              {offered.map((photo) => {
                const on = chosenIds.has(photo.id);
                return (
                  <li key={photo.id}>
                    <button
                      type='button'
                      aria-pressed={on}
                      disabled={!on && full}
                      onClick={() => toggle(photo)}
                      className={`${TILE} w-full disabled:cursor-not-allowed disabled:opacity-40 ${on ? PHOTO_CHOSEN_RING : ''}`}
                    >
                      {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' draggable={false} className='h-full w-full object-cover' /> : null}
                      <span className='sr-only'>{photo.caption !== undefined ? photoLabel(photo) : 'A chosen photo'}</span>
                      {on ? <ChosenMark /> : null}
                    </button>
                  </li>
                );
              })}
            </ul>
          ) : photos.loading ? null : (
            <p className='text-sm opacity-80'>{photos.error || 'No photos here yet.'}</p>
          )}
          {photos.loading ? (
            <div className='grid place-items-center py-2' role='status'>
              <LoadingSpinner />
              <span className='sr-only'>Loading photos…</span>
            </div>
          ) : null}
          {photos.nextCursor && !photos.loading ? (
            <button type='button' onClick={photos.loadMore} className='justify-self-start text-sm font-medium underline underline-offset-2'>
              Show more photos
            </button>
          ) : null}
          {full ? <p className='text-xs'>{fullText}</p> : null}
        </div>
      ) : null}
      {uploading && upload ? (
        <PhotoUploadDialog count={chosen.length} max={max} fullText={fullText} onClose={() => setUploading(false)}>
          {upload}
        </PhotoUploadDialog>
      ) : null}
      {picking ? (
        <Suspense fallback={null}>
          <AlbumPickerDialog
            source={source}
            chosen={chosen}
            onChange={onChange}
            max={max}
            photosOnly={photosOnly}
            fullText={fullText}
            trips={trips || undefined}
            onClose={() => setPicking(false)}
          />
        </Suspense>
      ) : null}
    </fieldset>
  );
}

export default MomentPhotoPicker;
