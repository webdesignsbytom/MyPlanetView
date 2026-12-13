import React, { useState } from 'react';
// Utils
import { keptMapSettings } from '@/utils/map/mapSettings';
// Components
import MapLoadingStep from './MapLoadingStep';

// The first things the map waits on, before the map page can say so itself: the map page's code
// downloading, and the guard reading the session (App's map routes, AuthenticateUser's
// `waiting`). There was a spinner page first, the guard's or the app's "The content is loading,
// please wait..." (13 Dec 2026, the user's wish: straight into the map's own loading screen, its
// code ready to go). So it's in the site's first code (App imports it), never a chunk to wait
// for, and it imports nothing heavy: the style is read straight from what this browser kept (not
// useMapSettings, which brings the travel API), so Black and white is grey from the first frame,
// as on the map page. A step on the map's one loading screen (MapLoading, round App's map
// routes; 14 Dec 2026, the user's wish: one screen, not one per step).
function MapLoadingScreen() {
  const [style] = useState(() => keptMapSettings().style);
  return <MapLoadingStep page styleId={style} heading='Opening your map' />;
}

export default MapLoadingScreen;
