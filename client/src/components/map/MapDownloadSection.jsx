import React from 'react';
// Components
import PrintDownload from '@/components/photos/PrintDownload';
import { SETTINGS_HEADING } from '@/components/map/settings/settingsLook';

// Settings, "Import and download" (editors; "This map" until 18 Dec 2026): every photo on the map as a zip, in a folder per country
// ("Print or download"; docs/API.md, "Downloads"). Videos stay on the map.
function MapDownloadSection({ map }) {
  return (
    <section className='grid gap-2' aria-labelledby='map-download-heading'>
      <h3 id='map-download-heading' className={SETTINGS_HEADING}>
        Download the photos
      </h3>
      <p className='text-sm opacity-80'>
        Every photo on “{map.name}” as a zip, in a folder per country: to keep a copy, or to print.
      </p>
      {/* Full width, as Settings' Save map above it (17 Nov 2026, the user's wish) */}
      <PrintDownload inMapPanel fill scope={{ mapId: map.id }} title={map.name} byCountry label='Download or print photos' />
    </section>
  );
}

export default MapDownloadSection;
