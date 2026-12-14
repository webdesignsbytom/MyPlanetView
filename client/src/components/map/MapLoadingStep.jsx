import React, { useContext, useId, useLayoutEffect } from 'react';
// Context
import { MapLoadingContext } from './mapLoadingContext';
// Components
import MapStatusScreen from './MapStatusScreen';

/**
 * One thing the map waits on, on the map's one loading screen (MapLoading; 14 Dec 2026, the
 * user's wish): while it's drawn it tells that screen it's still waiting, and draws nothing of
 * its own. `page`: nothing else is on the page yet (the sign-in check, a page's code, the map's
 * details), so it's the page's <main>, empty under the screen, with the hidden h1 saying what's
 * opening (`heading`); the map page's own step (MapExperience, while its jobs come in) has
 * neither, the map under the screen having its own. `styleId`: the map style this browser kept,
 * so Black and white greys the screen from the start.
 * Outside MapLoading (a test, a page with none) it draws the loading screen itself, as each
 * of them did before: `progress` fills that one's bar, `inMap` puts it in the map's place (a
 * country's own map's steps).
 */
function MapLoadingStep({ page = false, inMap = false, styleId, heading, progress = null }) {
  const loading = useContext(MapLoadingContext);
  const id = useId();

  // Before the frame is drawn, so the screen never goes for one between two steps
  useLayoutEffect(() => {
    if (!loading) return undefined;
    loading.wait(id, { page, styleId });
    return () => loading.stop(id);
  }, [loading, id, page, styleId]);

  if (!loading) return <MapStatusScreen loading overlay={!page} inMap={inMap} styleId={styleId} heading={heading} progress={progress} />;
  if (!page) return null;
  return (
    <main id='main-content' tabIndex={-1} role='main' data-map-loading-step=''>
      <h1 className='sr-only'>{heading}</h1>
    </main>
  );
}

export default MapLoadingStep;
