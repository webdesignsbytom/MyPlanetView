import React, { useId, useRef } from 'react';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
// Utils
import { count } from '@/utils/scan/scanWords';

// The photo scan from a folder, step 1 (job 17): choosing the folder (or some photos), then
// reading them here, with how far it's got and Stop. Says first that nothing leaves the
// device (the camera's location setting is the card above it, ScanLocationCard). Phones come
// later: their pickers can take the location off a photo.
function ScanPickCard({ scanning, progress, result, error, onPick, onStop }) {
  const uid = useId();
  const folderRef = useRef(null);
  const photosRef = useRef(null);
  const picked = (e) => {
    const files = e.target.files;
    if (files?.length) onPick([...files]);
    e.target.value = '';
  };
  const share = progress?.total ? Math.round((progress.read / progress.total) * 100) : 0;

  return (
    <PaperCard strip title='Your photos' titleId={`${uid}-title`} kicker='Step 1'>
      <p>
        Choose the folder you keep your photos in. Each photo’s date and the place it was taken are read here, on your device,
        and we find the country. Nothing is uploaded unless you choose to, country by country, after.
      </p>
      <p className='text-sm opacity-80'>
        It reads JPEG and HEIC photos (an iPhone’s). A computer works best: a phone’s photo picker can take the location off.
      </p>
      <input
        ref={folderRef}
        type='file'
        webkitdirectory=''
        directory=''
        multiple
        className='sr-only'
        tabIndex={-1}
        aria-label='Choose a folder of photos'
        data-scan-folder
        onChange={picked}
      />
      <input
        ref={photosRef}
        type='file'
        accept='image/jpeg,image/heic,image/heif,.heic,.heif,image/png,image/webp'
        multiple
        className='sr-only'
        tabIndex={-1}
        aria-label='Choose photos'
        data-scan-photos
        onChange={picked}
      />
      {scanning ? (
        <div className='grid gap-2' data-scan-reading>
          <p role='status' aria-live='polite' className='font-medium'>
            {progress?.total
              ? `Read ${progress.read.toLocaleString('en-GB')} of ${count(progress.total, 'photo')}, ${progress.found.toLocaleString('en-GB')} with a place…`
              : 'Looking through the folder…'}
          </p>
          <progress max={100} value={share} className='h-3 w-full accent-poster-red' aria-label='Photos read' />
          <Button quiet onClick={onStop}>
            Stop
          </Button>
        </div>
      ) : (
        <div className='grid gap-2 sm:grid-cols-2'>
          <Button onClick={() => folderRef.current?.click()}>{result ? 'Choose another folder' : 'Choose a folder'}</Button>
          <Button quiet onClick={() => photosRef.current?.click()}>
            Choose photos
          </Button>
        </div>
      )}
      {result && !scanning ? (
        <ul className='grid gap-0.5 text-sm' data-scan-summary>
          <li>
            {result.stopped
              ? `Stopped after ${result.read.toLocaleString('en-GB')} of ${count(result.total, 'photo')}: the countries below are from those.`
              : `Read ${count(result.total, 'photo')}.`}
          </li>
          <li data-scan-found={result.found.length}>{count(result.found.length, 'photo')} with a place on the map.</li>
          {result.noLocation ? <li>{count(result.noLocation, 'photo')} with no location.</li> : null}
          {result.atSea ? <li>{count(result.atSea, 'photo')} taken at sea.</li> : null}
          {result.others ? <li>{count(result.others, 'other file')}, not photos, left alone.</li> : null}
        </ul>
      ) : null}
      <InlineAlert>{error}</InlineAlert>
    </PaperCard>
  );
}

export default ScanPickCard;
