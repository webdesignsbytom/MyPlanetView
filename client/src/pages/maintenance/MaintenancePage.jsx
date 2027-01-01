import React from 'react';
// Constants
import { MAINTENANCE_PAGE_URL } from '@/utils/constants/routes';
import { tryAgainAfterMaintenance } from '@/utils/navigation/tryAgain';
// Data
import { helmetData } from '@/utils/data/helmetData';
import {
  maintenancePageAdditionalMeta,
  maintenancePageStructuredData,
} from '@/utils/data/metaData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import SitePage from '@/components/site/SitePage';
import CabinNotice from '@/components/utils/CabinNotice';

/**
 * Shown while the site is down for maintenance, in the look of the error screen and the map's
 * "can't be opened" screens (1 Jan 2027, the user's wish: it was a plain title card, nothing like
 * them): "Grounded", a lit "Maintenance in progress" sign with the plane parked under it
 * (CabinNotice, CabinSign), and "Try again". No bar, no footer: none of their pages would open.
 */
function MaintenancePage() {
  const pageHelmet = helmetData[MAINTENANCE_PAGE_URL];

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={maintenancePageAdditionalMeta}
        structuredData={maintenancePageStructuredData}
        canonicalPath={MAINTENANCE_PAGE_URL}
      />

      <SitePage bar={false} layout='middle' mainProps={{ 'aria-labelledby': 'maintenance-heading', 'aria-describedby': 'maintenance-message' }}>
        <CabinNotice
          sign='maintenance'
          kicker='Ground crew'
          title='Grounded'
          headingId='maintenance-heading'
          message='The site is down for maintenance for a little while.'
          messageId='maintenance-message'
          more='Our ground crew are working on it; your map and photos are safe. Please try again soon.'
          cardProps={{ 'data-maintenance': '' }}
          actions={
            <button type='button' className='btn-atlas' onClick={() => tryAgainAfterMaintenance()}>
              Try again
            </button>
          }
        />
      </SitePage>
    </>
  );
}

export default MaintenancePage;
