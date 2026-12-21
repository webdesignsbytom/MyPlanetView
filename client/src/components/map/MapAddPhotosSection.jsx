import React from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaCamera, FaFolderOpen } from 'react-icons/fa';
// Components
import MapActionButton from '@/components/map/MapActionButton';
// Utils
import { mapActionClass } from '@/utils/map/mapActionClass';
import { SETTINGS_HEADING } from '@/components/map/settings/settingsLook';

// Settings, "Import and download" (22 Dec 2026, the user's wish: "just in case people get lost on
// such a big site"; first in the part): the ways to put photos on the map, as the account page
// offers them. "Add photos" opens the upload panel (`onAddPhotos`, its editors; closing it comes
// back here), "Scan a folder of photos" the photo scan for this map (`scanHref`, the owner and
// co-owners, as the country list's). Nothing without either.
function MapAddPhotosSection({ map, onAddPhotos = null, scanHref = null }) {
  if (!onAddPhotos && !scanHref) return null;
  return (
    <section className='grid gap-2' aria-labelledby='map-add-photos-heading' data-settings-add-photos=''>
      <h3 id='map-add-photos-heading' className={SETTINGS_HEADING}>
        Add your photos
      </h3>
      <p className='text-sm opacity-80'>
        Each photo goes on “{map.name}” in the country it was taken in.
        {scanHref ? ' Scan a whole folder and its countries are added too, each from the day of its first photo.' : ''}
      </p>
      <div className='grid grid-cols-[repeat(auto-fit,minmax(11rem,1fr))] gap-3'>
        {onAddPhotos ? (
          <MapActionButton onClick={onAddPhotos} iconStart>
            <FaCamera aria-hidden='true' />
            <span>Add photos</span>
          </MapActionButton>
        ) : null}
        {scanHref ? (
          <Link to={scanHref} className={mapActionClass({ quiet: true, iconStart: true })} data-scan-link=''>
            <FaFolderOpen aria-hidden='true' />
            <span>Scan a folder of photos</span>
          </Link>
        ) : null}
      </div>
    </section>
  );
}

export default MapAddPhotosSection;
