import { createContext, useContext } from 'react';

// Whether the map shows places in their own language and script (the viewer's setting
// `ownCountryNames`, utils/map/mapSettings.js; 13 Dec 2026, the user's wish): the map page
// and share links provide it, so the hover card and the country ticket follow it without it
// being passed down. Outside one, the English names.
const OwnCountryNamesContext = createContext(false);

export const OwnCountryNamesProvider = OwnCountryNamesContext.Provider;

export default function useOwnCountryNames() {
  return useContext(OwnCountryNamesContext);
}
