import React from 'react';
// Components
import Button from '@/components/common/Button';

// The photo scan's first step, "Before you start" (21 Dec 2026, the user's wish, after their own
// phone's photos had none: "we should make a note on the page warning people about this"; its own
// step since 22 Dec 2026, whose header has the pin): a photo only says where it was taken when the
// camera's location setting was on, and it's often off. Each phone on its own line. "Choose my
// photos" (`onNext`) opens the next step.
function ScanLocationTip({ onNext }) {
  return (
    <div className='grid gap-4' data-scan-location-note>
      <div className='grid gap-2'>
        <p className='font-medium'>Is your camera saving the location?</p>
        <p>A photo only says where it was taken if the camera’s location setting was on, and phones often have it switched off. To turn it on:</p>
        <ul className='grid gap-1 text-sm' data-scan-location-phones>
          <li>
            <span className='font-semibold'>Samsung:</span> Camera › Settings › Location tags
          </li>
          <li>
            <span className='font-semibold'>iPhone:</span> Settings › Privacy &amp; Security › Location Services › Camera › While Using the App
          </li>
        </ul>
        <p className='text-sm opacity-80'>
          A photo taken with it off never gets its location back, but after the scan you can choose a country for a whole folder of them.
        </p>
      </div>
      <Button onClick={onNext}>Choose my photos</Button>
    </div>
  );
}

export default ScanLocationTip;
