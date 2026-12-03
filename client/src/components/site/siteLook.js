import { createContext, useContext, useEffect } from 'react';

/**
 * Which look a page is drawn in (3 Dec 2026, the user's wish: the atlas look, the home page's
 * style, for the public pages; the signed-in pages keep the poster's until they move too).
 * SitePage provides 'atlas'; anywhere else it's 'poster'. The components both looks share
 * (PaperCard, PageTitleCard, TravelTicket, the footer) draw their atlas version inside it,
 * and the `atlas-paperwork` scope (src/styles/index.css) recolours everything else.
 */
export const SiteLookContext = createContext('poster');

/** Whether this component is on a page in the atlas look. */
export const useAtlasLook = () => useContext(SiteLookContext) === 'atlas';

/**
 * While a page in the atlas look is open (SitePage, the home page), <html> carries
 * data-site-look="atlas", and the stylesheet recolours all of <body> as atlas-paperwork does
 * the page: so what's drawn outside the page takes the look too, the cookie pop-up (App's)
 * and the dialogs a page opens in a portal. In an effect, so pre-rendered pages hydrate.
 */
export function useAtlasDocument() {
  useEffect(() => {
    const root = document.documentElement;
    root.dataset.siteLook = 'atlas';
    return () => {
      delete root.dataset.siteLook;
    };
  }, []);
}
