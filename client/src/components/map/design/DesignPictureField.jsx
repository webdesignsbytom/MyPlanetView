import React, { useId, useRef } from 'react';
// Icons
import { FaRegImage } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
// Utils
import { DESIGN_PICTURE_ACCEPT } from '@/utils/map/mapDesign';
import { SETTINGS_SUBHEADING } from '@/components/map/settings/settingsLook';

// A map design's sea picture (docs/API.md "Map designs"): "Ocean Background" (21 Dec 2026, the
// user's wish: it said "The sea") over a dashed box (18 Dec 2026, the user's design) holding what's
// there now, or a picture icon and "No picture selected",
// with a button to choose one (a new one replaces the old, whose file is deleted) and one to
// remove it. Uploading needs a verified email (`locked`), removing doesn't.
function DesignPictureField({ picture, busy, progress, locked, onChoose, onRemove }) {
  const inputRef = useRef(null);
  const uid = useId();
  return (
    <div className='grid gap-3' role='group' aria-labelledby={`${uid}-label`} data-design-picture-field=''>
      <p id={`${uid}-label`} className={SETTINGS_SUBHEADING}>
        Ocean Background
      </p>
      <div className='grid justify-items-center gap-3 rounded-md border-2 border-dashed border-poster-brown/60 px-4 py-5 text-center'>
        {picture ? (
          <img src={picture.url} alt='The picture on this map’s sea' className='aspect-[2/1] w-full rounded-sm object-cover' />
        ) : (
          <span className='grid justify-items-center gap-2'>
            <FaRegImage aria-hidden='true' className='h-10 w-10 text-atlas-gold' />
            <span className='text-sm'>No picture selected</span>
          </span>
        )}
        {locked ? <VerifyFirstNote action='add a picture' /> : null}
        <input
          ref={inputRef}
          type='file'
          accept={DESIGN_PICTURE_ACCEPT}
          aria-label='Choose a picture for the sea'
          tabIndex={-1}
          className='sr-only'
          data-design-picture-input
          onChange={(e) => {
            const file = e.target.files?.[0];
            e.target.value = '';
            if (file) onChoose(file);
          }}
        />
        <div className='grid justify-center gap-2 sm:grid-flow-col' data-design-picture-buttons=''>
          <Button small quiet busy={busy} disabled={locked} onClick={() => inputRef.current?.click()}>
            {picture ? 'Change the picture' : 'Choose a picture'}
          </Button>
          {picture ? (
            <Button small quiet disabled={busy} onClick={onRemove}>
              Remove the picture
            </Button>
          ) : null}
        </div>
        {busy ? (
          <p className='text-sm' aria-live='polite'>
            {progress > 0 ? `Uploading the picture: ${Math.round(progress * 100)}%` : 'Getting the picture ready…'}
          </p>
        ) : null}
      </div>
    </div>
  );
}

export default DesignPictureField;
