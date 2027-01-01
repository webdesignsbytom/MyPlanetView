import React from 'react';
// Components
import MapPanel from '@/components/map/MapPanel';
import PhotoUploader from './PhotoUploader';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
// Utils
import { countryName } from '@/utils/map/countries';

// Adding photos from the map page (optionally starting from one country). `locked`: the
// email address isn't verified yet, so it says that instead of offering the uploader.
// `uploadRules`, `photoCounts` and `videoCounts` are the map's (its owner's plan: a map
// that isn't paid for takes no photos, Economy keeps print copies, each country has a cap,
// and First Class takes videos, with a cap of their own).
// `onBatchDone(newPlaces)` runs once each batch of photos has finished (the map then checks badges and
// goals, and celebrates each place the photos made visited).
// `trips`: the map's own, so photos taken during one come with its box ticked (PhotoUploader).
// Opened from a country (its ticket's camera), the country is that one, with no field to change
// it (19 Dec 2026, the user's wish: the title already says where); photos whose own location is
// elsewhere still go there. Opened from the photo album, the uploader asks.
// `onShowUnplaced`: a photo's note's "Unplaced photos" opens the album's section of them (2 Jan
// 2027, the browser test run's finding 16).
function PhotoUploadPanel({
  mapId,
  trips = null,
  countryCode,
  locked = false,
  uploadRules = null,
  photoCounts = null,
  videoCounts = null,
  isOwner = false,
  onUploaded,
  onBatchDone,
  onShowUnplaced = null,
  onClose,
}) {
  return (
    <MapPanel title={countryCode ? `Add photos: ${countryName(countryCode)}` : 'Add photos'} onClose={onClose}>
      {locked ? (
        <VerifyFirstNote action='add photos' />
      ) : (
        <PhotoUploader
          mapId={mapId}
          trips={trips}
          countryCode={countryCode || undefined}
          uploadRules={uploadRules}
          photoCounts={photoCounts}
          videoCounts={videoCounts}
          isOwner={isOwner}
          onUploaded={onUploaded}
          onBatchDone={onBatchDone}
          onShowUnplaced={onShowUnplaced}
        />
      )}
    </MapPanel>
  );
}

export default PhotoUploadPanel;
