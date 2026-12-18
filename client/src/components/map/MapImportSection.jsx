import React from 'react';
import { Link } from 'react-router-dom';
// Utils
import { importPath } from '@/utils/constants/routes';
import { mapActionClass } from '@/utils/map/mapActionClass';
import { SETTINGS_HEADING } from '@/components/map/settings/settingsLook';

// Settings, "Import and download" (editors; "This map" until 18 Dec 2026): bringing trips, photos and stories from Polarsteps to this
// map (docs/API.md "Importing from Polarsteps"), on its own page, as it runs a while.
function MapImportSection({ map }) {
  return (
    <section className='grid gap-2' aria-labelledby='map-import-heading'>
      <h3 id='map-import-heading' className={SETTINGS_HEADING}>
        Bring trips from Polarsteps
      </h3>
      <p className='text-sm opacity-80'>Your Polarsteps trips, their photos and each step’s story, onto “{map.name}”. Nothing is brought twice.</p>
      {/* The same size as the panel's other buttons (MapActionButton), not a full-size btn-paper */}
      <Link to={importPath(map.id)} className={mapActionClass({ quiet: true })}>
        Bring trips from Polarsteps
      </Link>
    </section>
  );
}

export default MapImportSection;
