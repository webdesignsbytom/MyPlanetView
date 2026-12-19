import React, { useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
// Hooks
import useMediaQuery from '@/hooks/useMediaQuery';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import PhotoAlbumViews from './PhotoAlbumViews';
import { AlbumPickContext } from './albumPick';
// Utils
import { PHONE_QUERY } from '@/utils/layout/phone';

const NO_TRIPS = [];

/**
 * The map's photo album, opened over a form to choose its photos (18 Dec 2026, the user's wish:
 * "can it open albums in a new container. if it can open the album container we already have in
 * the menu bar that would be great"; Life's One Shots' "Albums"): the toolbar's album's own views
 * (PhotoAlbumViews: newest added, by date taken, by country, by trip, by tag, and its search) of
 * `source`'s photos, every gallery choosing (AlbumPickContext), a photo chosen in one view chosen
 * in all. `chosen` (`[{ id, thumbUrl }]`, in order) changes as it's pressed (`onChange`), up to
 * `max` (then `fullText` says so); `photosOnly` leaves videos unchosen. "Done", its close stamp or
 * Escape closes it (`onClose`), the choice kept. The whole screen but a margin on a phone, a fixed
 * size elsewhere, so it never changes size as its views do. `trips`: the map's own, for its
 * trips' folders. `title` the dialog's (the print shop's, which takes one photo: "Choose a photo").
 */
function AlbumPickerDialog({
  source,
  chosen,
  onChange,
  max,
  photosOnly = false,
  fullText = 'That’s the most you can choose.',
  trips = NO_TRIPS,
  title = 'Choose your photos',
  onClose,
}) {
  const onPhone = useMediaQuery(PHONE_QUERY);
  const [note, setNote] = useState(null);
  const ids = useMemo(() => new Set(chosen.map((photo) => photo.id)), [chosen]);

  const pick = {
    isChosen: (id) => ids.has(id),
    toggle: (photo) => {
      if (ids.has(photo.id)) {
        setNote(null);
        onChange(chosen.filter((p) => p.id !== photo.id));
        return;
      }
      if (photosOnly && photo.kind === 'VIDEO') {
        setNote('Only photos can be chosen here, not videos.');
        return;
      }
      if (chosen.length >= max) {
        setNote(fullText);
        return;
      }
      setNote(null);
      onChange([...chosen, { id: photo.id, thumbUrl: photo.thumbUrl }]);
    },
  };

  return createPortal(
    <Modal title={title} onClose={onClose} widest fill fixedBody='grid-rows-[auto_minmax(0,1fr)] nophone:h-[min(80vh,52rem)]'>
      <AlbumPickContext.Provider value={pick}>
        <PhotoAlbumViews photoSource={source} onPhone={onPhone} searchPlaceholder={onPhone ? 'Search…' : 'Search photos…'} trips={trips}>
          {({ view, viewPicker, search, body }) => (
            <>
              <div className='grid gap-3' data-album-pick-top=''>
                <div className='grid grid-cols-[minmax(0,13rem)_minmax(0,1fr)] items-center gap-3 phone:grid-cols-2' data-album-controls=''>
                  {viewPicker}
                  {search}
                </div>
                <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3'>
                  <div className='grid gap-0.5'>
                    <p role='status' className='font-semibold' data-album-pick-count={chosen.length}>
                      {`${chosen.length} of ${max} chosen`}
                    </p>
                    {note ? (
                      <p role='alert' className='text-sm text-atlas-alert'>
                        {note}
                      </p>
                    ) : null}
                  </div>
                  <Button small onClick={onClose}>
                    Done
                  </Button>
                </div>
              </div>
              <div className='grid min-h-0 grid-rows-[minmax(0,1fr)]' data-album-body='' data-album-view={view}>
                {body}
              </div>
            </>
          )}
        </PhotoAlbumViews>
      </AlbumPickContext.Provider>
    </Modal>,
    document.body,
  );
}

export default AlbumPickerDialog;
