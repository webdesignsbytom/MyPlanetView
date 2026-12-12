import React from 'react';
import { Link } from 'react-router-dom';
// Constants
import { IMPORT_PAGE_URL, SCAN_PAGE_URL } from '@/utils/constants/routes';

// The account page's "Bring your travels": colouring the map in from a folder of photos (the
// photo scan, job 17) and bringing your travels from Polarsteps (docs/API.md "Importing from
// Polarsteps"), each read on your own device.
function AccountImportSection() {
  return (
    <div className='grid gap-4'>
      <div className='grid gap-3'>
        <p>Colour in your map from a folder of your photos: where and when each was taken is read on your own device, and nothing is uploaded unless you choose.</p>
        <Link to={SCAN_PAGE_URL} className='btn-paper justify-self-start' data-scan-link>
          Scan a folder of photos
        </Link>
      </div>
      <div className='grid gap-3'>
        <p>Already on Polarsteps? Bring your trips, their photos and each step’s story to your map. Your download is read on your own device.</p>
        <Link to={IMPORT_PAGE_URL} className='btn-paper justify-self-start'>
          Bring your travels from Polarsteps
        </Link>
      </div>
    </div>
  );
}

export default AccountImportSection;
