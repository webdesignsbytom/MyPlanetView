import React, { useEffect, useId, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { FaCameraRetro, FaImages, FaUpload } from 'react-icons/fa';
// Api
import { updatePet, updateTravellerPassport } from '@/api/travelApi';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import RangeInput from '@/components/ui/RangeInput';
import PassportPortrait from './PassportPortrait';
// Utils
import { PORTRAIT_ZOOM_MAX, PORTRAIT_ZOOM_MIN, dragFocus } from '@/utils/passport/travellerDetails';
import { NOT_A_PICTURE, preparePortrait, uploadPortrait } from '@/utils/passport/uploadPortrait';
import { photoLabel } from '@/utils/photos/photoLabel';
import { PHOTO_FRAME } from '@/utils/photos/photoTile';
import { clamp } from '@/utils/functions/numbers';

// Each of the map's photos in the site's white photo frame (21 Dec 2026, the user's wish: every
// photo's frame white), a white ring round it under the pointer
const TILE = `relative grid aspect-square w-full overflow-hidden border-4 ${PHOTO_FRAME} shadow-paper`;
const STEP = 0.02;
// A new photo starts in the middle, not zoomed
const START = { focusX: 0.5, focusY: 0.5, zoom: 1 };

/**
 * Where the photo sits in the passport's box: dragged with a finger or the mouse (the photo
 * follows), the arrow keys, and zoomed with a slider; its focus stays put as it's zoomed
 * (utils/passport/travellerDetails.js). `crop` is `{ focusX, focusY, zoom }`.
 */
function PortraitCropper({ name, url, crop, onChange }) {
  const id = useId();
  const dragRef = useRef(null);
  const start = (e) => {
    e.currentTarget.setPointerCapture?.(e.pointerId);
    dragRef.current = { x: e.clientX, y: e.clientY, crop, width: e.currentTarget.clientWidth, height: e.currentTarget.clientHeight };
  };
  const move = (e) => {
    const drag = dragRef.current;
    if (!drag) return;
    onChange({ ...crop, ...dragFocus(drag.crop, { dx: e.clientX - drag.x, dy: e.clientY - drag.y, width: drag.width, height: drag.height }) });
  };
  const end = () => {
    dragRef.current = null;
  };
  // The arrow keys move the photo as a drag would: the focus the other way
  const onKeyDown = (e) => {
    const step = STEP / crop.zoom;
    const moves = { ArrowLeft: [step, 0], ArrowRight: [-step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] };
    if (!moves[e.key]) return;
    e.preventDefault();
    const [x, y] = moves[e.key];
    onChange({ ...crop, focusX: clamp(crop.focusX + x, 0, 1), focusY: clamp(crop.focusY + y, 0, 1) });
  };

  return (
    <div className='grid justify-items-center gap-3'>
      <div
        role='group'
        tabIndex={0}
        aria-label={`${name}’s passport photo: drag it, or use the arrow keys, to move it in the box`}
        onPointerDown={start}
        onPointerMove={move}
        onPointerUp={end}
        onPointerCancel={end}
        onKeyDown={onKeyDown}
        data-portrait-cropper=''
        className='grid w-48 cursor-grab touch-none select-none active:cursor-grabbing'
      >
        <PassportPortrait name={name} photo={{ source: 'MAP', url, ...crop }} className='aspect-[3/4] w-48' />
      </div>
      <div className='grid w-full max-w-xs grid-cols-[auto_minmax(0,1fr)] items-center gap-3'>
        <label htmlFor={`${id}-zoom`} className='text-sm'>
          Zoom
        </label>
        <RangeInput
          id={`${id}-zoom`}
          min={PORTRAIT_ZOOM_MIN}
          max={PORTRAIT_ZOOM_MAX}
          step='0.05'
          value={crop.zoom}
          aria-valuetext={`${crop.zoom.toFixed(1)} times`}
          onChange={(e) => onChange({ ...crop, zoom: Number(e.target.value) })}
        />
      </div>
    </div>
  );
}

/**
 * The map's photos to pick the passport photo from (not a video or a hidden one). Loaded only
 * once it's opened, from "Pick from the album" (25 Dec 2026, the user's wish: the dialog "should
 * give me the option to upload a photo or pick from the album", not open on the photos).
 */
function PortraitAlbum({ mapId, onPick, onBack, onClose }) {
  const headingRef = useRef(null);
  const photos = usePhotoPage({ mapId, display: true, limit: 60 });
  const offered = photos.photos.filter((photo) => photo.kind !== 'VIDEO' && !photo.hidden);
  // The button that opened it is gone: the heading takes the focus
  useEffect(() => headingRef.current?.focus(), []);

  return (
    <div className='grid gap-4' data-portrait-album=''>
      <div className='grid gap-3'>
        <h3 ref={headingRef} tabIndex={-1} className='text-sm font-semibold'>
          Choose one of the map’s photos
        </h3>
        {offered.length ? (
          <ul className='grid grid-cols-3 gap-2 sm:grid-cols-4' aria-label='The map’s photos'>
            {offered.map((photo) => (
              <li key={photo.id}>
                <button
                  type='button'
                  onClick={() => onPick({ kind: 'map', id: photo.id, url: photo.displayUrl || photo.thumbUrl })}
                  className={`${TILE} hover:ring-2 hover:ring-photo-white/70`}
                  data-portrait-choice={photo.id}
                >
                  {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' draggable={false} className='h-full w-full object-cover' /> : null}
                  <span className='sr-only'>{photoLabel(photo)}</span>
                </button>
              </li>
            ))}
          </ul>
        ) : photos.loading ? null : (
          <p className='text-sm opacity-80'>{photos.error || 'No photos on the map yet.'}</p>
        )}
        {photos.loading ? <PanelEmptyState busy shape='row' icon={<FaCameraRetro />} title='Loading photos…' /> : null}
        {photos.nextCursor && !photos.loading ? (
          <button type='button' onClick={photos.loadMore} className='justify-self-start text-sm font-medium underline underline-offset-2'>
            Show more photos
          </button>
        ) : null}
      </div>
      <div className='grid gap-2 sm:grid-cols-2'>
        <Button quiet onClick={onBack}>
          Back
        </Button>
        <Button quiet onClick={onClose}>
          Cancel
        </Button>
      </div>
    </div>
  );
}

/**
 * A traveller's passport photo (25 Nov 2026, the user's wish: "improve passport page for user
 * avatars and info"; docs/API.md "Passport"): a photo uploaded from the device for it alone (11
 * Dec 2026, the user's wish: "i should also be allowed to upload one": utils/passport/
 * uploadPortrait.js, sent only once it's saved), or one picked from the map's photos
 * (PortraitAlbum), then where it sits in the passport's box (PortraitCropper). It opens on the
 * two choices, with the photo it has, "Move or zoom this photo" and "Take the photo off" (back
 * to their account's picture or initials). The album stays open, hidden, while a photo from it
 * is placed, so "Choose another photo" goes back to it. Saved for the map's editors; `onSaved`
 * gets the traveller as the passport shows them. Portalled, so it sits over the whole page.
 * `forPet` (1 Jan 2027, pets on the passport): `traveller` is a pet, saved through its own
 * route, and `onSaved` gets the pet as the passport shows it.
 */
function TravellerPhotoDialog({ mapId, traveller, onSaved, onClose, forPet = false }) {
  const fileId = useId();
  const fileRef = useRef(null);
  // The photo it has, uploaded or the map's (an account's picture has no crop to change)
  const current = ['MAP', 'UPLOAD'].includes(traveller.photo?.source) ? traveller.photo : null;
  // { kind: 'current'|'map'|'file', url, id?, blob?, contentType? }
  const [chosen, setChosen] = useState(null);
  const [crop, setCrop] = useState(START);
  const [reading, setReading] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  // "Pick from the album" pressed: the map's photos are shown (and loaded) only then
  const [browsing, setBrowsing] = useState(false);

  // A picture read from the device lives as an object URL until it's replaced or the dialog goes
  const fileUrl = chosen?.kind === 'file' ? chosen.url : null;
  useEffect(() => (fileUrl ? () => URL.revokeObjectURL(fileUrl) : undefined), [fileUrl]);

  const place = (next, startCrop = START) => {
    setError('');
    setChosen(next);
    setCrop(startCrop);
  };
  const pickFile = async (e) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    setReading(true);
    setError('');
    try {
      const picture = await preparePortrait(file);
      place({ kind: 'file', ...picture });
    } catch (err) {
      setError(err?.message || NOT_A_PICTURE);
    } finally {
      setReading(false);
    }
  };
  const send = async (photo) => {
    setBusy(true);
    setError('');
    try {
      const reply = forPet ? await updatePet(mapId, traveller.id, { photo }) : await updateTravellerPassport(mapId, traveller.id, { photo });
      onSaved(forPet ? reply.pet : reply.traveller);
      onClose();
    } catch (err) {
      setError(err?.friendlyMessage || 'The photo couldn’t be saved.');
      setBusy(false);
    }
  };
  const save = async () => {
    if (chosen.kind === 'current') return send({ current: true, ...crop });
    if (chosen.kind === 'map') return send({ photoId: chosen.id, ...crop });
    setBusy(true);
    setError('');
    let key;
    try {
      key = await uploadPortrait(mapId, traveller.id, chosen, { pet: forPet });
    } catch (err) {
      setError(err?.friendlyMessage || 'The photo couldn’t be uploaded. Please try again.');
      setBusy(false);
      return undefined;
    }
    return send({ key, ...crop });
  };

  return createPortal(
    <Modal title={`${traveller.name}’s passport photo`} onClose={onClose}>
      {browsing ? (
        <div hidden={Boolean(chosen)}>
          <PortraitAlbum mapId={mapId} onPick={place} onBack={() => setBrowsing(false)} onClose={onClose} />
        </div>
      ) : null}
      {chosen || browsing ? null : (
        <div className='grid gap-4' data-portrait-choose=''>
          {current ? (
            <div className='grid grid-cols-[4.5rem_minmax(0,1fr)] items-center gap-4' data-portrait-current={current.source}>
              <PassportPortrait name={traveller.name} photo={current} className='aspect-[3/4] w-[4.5rem]' />
              <div className='grid justify-items-start gap-2'>
                <p className='text-sm'>The photo in {traveller.name}’s passport now.</p>
                <button
                  type='button'
                  onClick={() => place({ kind: 'current', url: current.url }, { focusX: current.focusX, focusY: current.focusY, zoom: current.zoom })}
                  className='text-sm font-medium underline underline-offset-2'
                >
                  Move or zoom this photo
                </button>
              </div>
            </div>
          ) : null}
          <div className='grid gap-2'>
            <p className='text-sm'>Upload a photo of {traveller.name}, or pick one from the map’s album. You’ll fit it in the passport’s photo box next.</p>
            <input
              ref={fileRef}
              id={fileId}
              type='file'
              accept='image/jpeg,image/png,image/webp'
              onChange={pickFile}
              className='sr-only'
              tabIndex={-1}
              aria-hidden='true'
              data-portrait-file=''
            />
            <div className='grid gap-2 sm:grid-cols-2'>
              <Button busy={reading} onClick={() => fileRef.current?.click()} ariaLabel={`Upload a photo of ${traveller.name}`}>
                <FaUpload aria-hidden='true' />
                <span>Upload a photo</span>
              </Button>
              <Button onClick={() => setBrowsing(true)}>
                <FaImages aria-hidden='true' />
                <span>Pick from the album</span>
              </Button>
            </div>
            <p className='text-xs opacity-80'>An uploaded photo is kept for the passport alone, never added to the map’s photos.</p>
          </div>
          <InlineAlert>{error}</InlineAlert>
          <div className='grid gap-2 sm:grid-cols-2'>
            {current ? (
              <Button quiet danger busy={busy} onClick={() => send(null)}>
                Take the photo off
              </Button>
            ) : null}
            <Button quiet onClick={onClose}>
              Cancel
            </Button>
          </div>
        </div>
      )}
      {chosen ? (
        <div className='grid gap-4'>
          <PortraitCropper name={traveller.name} url={chosen.url} crop={crop} onChange={setCrop} />
          <button type='button' onClick={() => place(null)} className='justify-self-center text-sm font-medium underline underline-offset-2'>
            Choose another photo
          </button>
          <InlineAlert>{error}</InlineAlert>
          <div className='grid gap-2 sm:grid-cols-2'>
            <Button quiet onClick={onClose}>
              Cancel
            </Button>
            <Button busy={busy} onClick={save}>
              Save the photo
            </Button>
          </div>
        </div>
      ) : null}
    </Modal>,
    document.body,
  );
}

export default TravellerPhotoDialog;
