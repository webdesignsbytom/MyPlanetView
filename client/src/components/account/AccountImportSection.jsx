import React from 'react';
import { Link } from 'react-router-dom';
// Constants
import { IMPORT_PAGE_URL, SCAN_PAGE_URL } from '@/utils/constants/routes';
// Components
import { AccountRow, BUTTON_SIZE, PARTS } from './accountParts';

// The account page's "Bring your travels": colouring the map in from a folder of photos (the
// photo scan, job 17) and bringing your travels from Polarsteps (docs/API.md "Importing from
// Polarsteps"), each read on your own device: a row each, its words on the left and its button on
// the right (20 Dec 2026, the account page in the site's style).
function AccountImportSection() {
  return (
    <div className={PARTS}>
      <AccountRow
        id='scan'
        title='From a folder of photos'
        action={
          <Link to={SCAN_PAGE_URL} className={`btn-poster ${BUTTON_SIZE}`} data-scan-link>
            Scan a folder of photos
          </Link>
        }
      >
        <p>Colour in your map from a folder of your photos: where and when each was taken is read on your own device, and nothing is uploaded unless you choose.</p>
      </AccountRow>
      <AccountRow
        id='polarsteps'
        title='From Polarsteps'
        action={
          <Link to={IMPORT_PAGE_URL} className={`btn-paper ${BUTTON_SIZE}`}>
            Bring your travels from Polarsteps
          </Link>
        }
      >
        <p>Already on Polarsteps? Bring your trips, their photos and each step’s story to your map. Your download is read on your own device.</p>
      </AccountRow>
    </div>
  );
}

export default AccountImportSection;
