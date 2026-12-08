import React from 'react';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { MAP_ERROR_REASONS } from '@/utils/mapErrorDraft/mapErrorReasons';
// Hooks
import useMapSettings from '@/hooks/useMapSettings';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import MapCantOpen from '@/components/map/MapCantOpen';

/**
 * Dev server only: the map page's "This map can't be opened" screen, a page for each reason it
 * shows (`reason`, a key of MAP_ERROR_REASONS: /dev/map-error/session, /not-found, /offline;
 * 9 Dec 2026, the user's wish: to try ideas for a better look). It draws the map page's own
 * screen (MapCantOpen) in that reason's look, with its words, as /maps/<id> shows it, with the
 * link back to your own map, so a change to the screen shows here and on the map page alike.
 * The map style is this browser's (Black and white greys it, as on the map page).
 */
function MapErrorDraftPage({ reason }) {
  const { path, message } = MAP_ERROR_REASONS[reason];
  const pageHelmet = helmetData[path];
  const { settings } = useMapSettings();

  return (
    <>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={path} />
      <MapCantOpen styleId={settings.style} message={message} reason={reason} ownMapLink />
    </>
  );
}

export default MapErrorDraftPage;
