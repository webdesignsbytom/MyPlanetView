import React, { useId } from 'react';
import { FaMapMarkerAlt } from 'react-icons/fa';
// Components
import PaperCard from '@/components/common/PaperCard';

// The photo scan's warning, before Step 1 (21 Dec 2026, the user's wish, after their own phone's
// photos had none: "we should make a note on the page warning people about this"; a card of its
// own above Step 1 since 22 Dec 2026, so Step 1 stays short): a photo only says where it was
// taken when the camera's location setting was on, and it's often off. Each phone on its own line.
function ScanLocationCard() {
  const uid = useId();
  return (
    <PaperCard strip title='Is your camera saving the location?' titleId={`${uid}-title`} kicker='Before you start' data-scan-location-note>
      <div className='grid grid-cols-[auto_minmax(0,1fr)] gap-x-3'>
        <FaMapMarkerAlt aria-hidden='true' className='mt-1 text-atlas-gold' />
        <div className='grid gap-2'>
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
      </div>
    </PaperCard>
  );
}

export default ScanLocationCard;
