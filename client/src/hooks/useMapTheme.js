import { useEffect } from 'react';
// Utils
import { isMonoStyle } from '@/utils/map/mapStyles';

/**
 * Black and white's greys for everything on the page (index.css :root[data-mono]): the
 * attribute on <html> while the component is mounted and the style is Black and white, for
 * what sits outside the map page's greyscale filter: the photo viewer's and slideshow's frames
 * (their photos keep their colour) and portalled dialogs. The map page (MapExperience) and its
 * loading and error screens (MapStatusScreen, from the settings this browser kept, so the first
 * screen is already grey rather than changing once the map arrives). Nothing when `styleId` is
 * undefined. The other styles change only the map's drawing: the containers over the map are
 * the site's atlas look in every style (4 Dec 2026, the user's wish: "all the containers need
 * to match the rest of the site"; they followed the style from 19 Nov 2026).
 * Counted: the map's one loading screen (MapLoading) can stay up over a map that wants it too,
 * and the attribute goes only when the last one asking for it does.
 */
let monoUsers = 0;

export default function useMapTheme(styleId) {
  const mono = styleId !== undefined && isMonoStyle(styleId);
  useEffect(() => {
    if (!mono) return undefined;
    monoUsers += 1;
    document.documentElement.setAttribute('data-mono', '');
    return () => {
      monoUsers -= 1;
      if (monoUsers === 0) document.documentElement.removeAttribute('data-mono');
    };
  }, [mono]);
}
