import React, { Suspense, lazy, useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
// Constants
import { MAP_PAGE_URL, WELCOME_PAGE_URL } from '@/utils/constants/routes';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useDefaultMap from '@/hooks/useDefaultMap';
import useTravelMap from '@/hooks/useTravelMap';
import useMapSettings from '@/hooks/useMapSettings';
import useRememberLastMap from '@/hooks/useRememberLastMap';
import { preloadPhotoPage } from '@/hooks/usePhotoPage';
import { preloadLandmarks } from '@/hooks/useLandmarks';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import MapStatusScreen from '@/components/map/MapStatusScreen';
import MapLoadingStep from '@/components/map/MapLoadingStep';
import MapCantOpen from '@/components/map/MapCantOpen';
// Utils
import { UNPLACED_PHOTOS } from '@/utils/map/mapPhotoLists';

// The map itself (the outlines and every layer: about 320 KB gzip) loads while this page asks
// for the map's data behind its loading stamps: with it imported here, the first visit to
// /map showed nothing, and asked for nothing, until it had all arrived (19 Nov 2026, the
// audit). Started as this page's code runs (a navbar prefetch too).
const mapExperience = import('@/components/map/MapExperience');
mapExperience.catch(() => {}); // a failure shows when it's drawn (the error screen)
const MapExperience = lazy(() => mapExperience);

// Your map (/map), or any map you can open (/maps/:mapId).
// Everything the map needs starts together once its id is known: the map and its trips
// (useTravelMap), its photo lists and, when pins will show, the landmarks. On /map the
// id is the one remembered from last time, checked against the map list in parallel
// (useDefaultMap: the map you last had open, else your default map, else the first you own,
// else the first you can open).
function MapPage() {
  const { mapId: routeMapId } = useParams();
  const { user } = useAuth();
  const {
    mapId: defaultMapId,
    confirmed: defaultConfirmed,
    error: lookupError,
    errorReason: lookupReason,
    noMap,
  } = useDefaultMap(!routeMapId);

  const mapId = routeMapId || defaultMapId;
  // Visits show before the server answers, unless it's sure to refuse (an unverified email)
  const travelMap = useTravelMap(mapId, { optimistic: user?.emailVerified !== false });
  const { settings, updateSetting, loaded: settingsLoaded } = useMapSettings({ remote: true });

  // The map's photo lists (and the landmarks, when pins show from the start: the landmark
  // pins setting on 'always' or 'stamped') alongside the map, not after it. A phone opens fully zoomed out, a little under desktop size, with no pins.
  const pinsAtOnce = settings.landmarkPins === 'always' || settings.landmarkPins === 'stamped';
  useEffect(() => {
    if (!mapId) return;
    preloadPhotoPage({ mapId, ...UNPLACED_PHOTOS });
  }, [mapId]);
  useEffect(() => {
    if (pinsAtOnce) preloadLandmarks();
  }, [pinsAtOnce]);
  // The map open here is the one every page with no map in its address opens (/map, the site
  // bar's "Passport", the bucket list, the scrapbook: utils/map/lastMap.js)
  useRememberLastMap(travelMap.map?.id || null);

  if (noMap) {
    return (
      <>
        <AppPageHead route={MAP_PAGE_URL} />
        <MapStatusScreen styleId={settings.style} title='No map yet' message='Set one up and start colouring in the world.'>
          <Link to={WELCOME_PAGE_URL} className='btn-poster'>
            Set up my map
          </Link>
        </MapStatusScreen>
      </>
    );
  }

  // A remembered map that fails is only an error once the list has confirmed it; a list
  // that fails doesn't matter once the remembered map is on screen. The reason goes with the
  // error shown (utils/map/mapErrorReason.js), for its look.
  const listError = lookupError && !travelMap.map ? lookupError : null;
  const mapError = routeMapId || defaultConfirmed ? travelMap.error : null;
  const error = listError || mapError;
  const errorReason = listError ? lookupReason : mapError ? travelMap.errorReason : null;
  if (error) {
    return (
      <>
        <AppPageHead route={MAP_PAGE_URL} />
        <MapCantOpen styleId={settings.style} message={error} reason={errorReason} ownMapLink={Boolean(routeMapId)} />
      </>
    );
  }

  // Steps on the map's one loading screen (MapLoading, round App's map routes): the map's
  // details, then the map's own code
  if (!travelMap.map) {
    return (
      <>
        <AppPageHead route={MAP_PAGE_URL} />
        <MapLoadingStep page styleId={settings.style} heading='Opening your map' />
      </>
    );
  }

  return (
    <>
      <AppPageHead route={MAP_PAGE_URL} title={travelMap.map.name} />
      <Suspense fallback={<MapLoadingStep page styleId={settings.style} heading='Opening your map' />}>
        <MapExperience
          key={travelMap.map.id}
          map={travelMap.map}
          trips={travelMap.trips}
          role={travelMap.map.role}
          actions={travelMap}
          currentUser={user}
          settings={settings}
          settingsLoaded={settingsLoaded}
          onChangeSetting={updateSetting}
        />
      </Suspense>
    </>
  );
}

export default MapPage;
