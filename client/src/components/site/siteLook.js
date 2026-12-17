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

// How many mounted components want the atlas look on <html>: the map page's loading screen
// goes while the map page under it stays, and must not take the look away with it
let atlasUsers = 0;
// How many of them are the site's pages (SitePage), which have a light and a dark mode
let sitePageUsers = 0;

/**
 * While a page in the atlas look is open (SitePage, the home page, the map page and its loading
 * screen), <html> carries data-site-look="atlas", and the stylesheet recolours all of <body> as
 * atlas-paperwork does the page: so what's drawn outside the page takes the look too, the cookie
 * pop-up (App's) and the dialogs a page opens in a portal. In an effect, so pre-rendered pages
 * hydrate; counted, so it goes only when the last one using it does.
 * `sitePage` (SitePage's): <html> also carries data-site-pages, so in dark mode those dialogs
 * are cream as the page's cards are (17 Dec 2026, light mode and dark mode; never the map's).
 */
export function useAtlasDocument({ sitePage = false } = {}) {
  useEffect(() => {
    const root = document.documentElement;
    atlasUsers += 1;
    root.dataset.siteLook = 'atlas';
    if (sitePage) {
      sitePageUsers += 1;
      root.dataset.sitePages = '';
    }
    return () => {
      atlasUsers -= 1;
      if (atlasUsers === 0) delete root.dataset.siteLook;
      if (sitePage) {
        sitePageUsers -= 1;
        if (sitePageUsers === 0) delete root.dataset.sitePages;
      }
    };
  }, [sitePage]);
}
