import { useEffect } from 'react';

/**
 * While the map page is open, <html> carries data-map-open, so the stylesheet can reach all of
 * the page, the dialogs it portals into <body> too (index.css: on a touch screen, no scrollbars
 * there; 18 Dec 2026, the user's wish: "People know to use their fingers to scroll. Hide them
 * all on the map page only."). In an effect; counted, so it goes only when the last one using
 * it does.
 */
let mapPageUsers = 0;

export default function useMapPageDocument() {
  useEffect(() => {
    const root = document.documentElement;
    mapPageUsers += 1;
    root.dataset.mapOpen = '';
    return () => {
      mapPageUsers -= 1;
      if (mapPageUsers === 0) delete root.dataset.mapOpen;
    };
  }, []);
}
