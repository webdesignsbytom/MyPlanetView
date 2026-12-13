import { createContext, useContext } from 'react';

// The map's one loading screen (MapLoading): what its steps (MapLoadingStep) report to, and the
// jobs that fill its bar. Null outside it: each step then draws a screen of its own.
export const MapLoadingContext = createContext(null);

// The bar's jobs (utils/map/loadingProgress.js), for the map page (MapExperience) to count its
// own on; null outside the one loading screen
export const useMapLoadingProgress = () => useContext(MapLoadingContext)?.progress ?? null;
