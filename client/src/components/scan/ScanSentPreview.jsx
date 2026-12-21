import React from 'react';
// Utils
import { countryName } from '@/utils/map/countries';
import { sentLine } from '@/utils/scan/scanWords';

// The photos the scan uploaded, by country (22 Dec 2026, the user's wish): each one's small copy
// from the browser's memory (utils/scan/sentPreview.js), never fetched from the bucket, and "+140"
// for the ones past what a country keeps. The pictures are for the eye; each country's line says
// how many went.
function ScanSentPreview({ preview }) {
  if (!preview?.order.length) return null;
  return (
    <div className='grid gap-3' data-scan-preview>
      {preview.order.map((code) => {
        const entry = preview.byCode[code];
        const more = entry.count - entry.photos.length;
        return (
          <div key={code} className='grid gap-2' data-scan-preview-country={code}>
            <p className='text-sm'>
              <span className='font-medium'>{countryName(code)}</span>: {sentLine(entry.count)}
            </p>
            <ul aria-hidden='true' className='grid grid-cols-[repeat(auto-fill,minmax(4rem,1fr))] gap-1.5'>
              {entry.photos.map((photo) => (
                <li key={photo.key}>
                  <img src={photo.url} alt='' className='aspect-square w-full rounded-md object-cover' data-scan-preview-photo />
                </li>
              ))}
              {more > 0 ? (
                <li
                  className='grid aspect-square place-items-center rounded-md border border-dashed border-atlas-gold-muted text-sm font-medium'
                  data-scan-preview-more={more}
                >
                  +{more.toLocaleString('en-GB')}
                </li>
              ) : null}
            </ul>
          </div>
        );
      })}
    </div>
  );
}

export default ScanSentPreview;
