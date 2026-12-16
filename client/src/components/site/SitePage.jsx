import React from 'react';
import SiteHeader from './SiteHeader';
import { SiteLookContext, useAtlasDocument } from './siteLook';
import FooterComponent from '@/components/footer/FooterComponent';

// The main's two layouts: one card centred in the room below the bar (the sign-in pages; on
// phones under the bar, the page's edges as its margin), or a column of cards (the public
// pages: About, FAQ, Pricing, the guides…), long text keeping its own line length inside them
const LAYOUTS = {
  centred: 'relative isolate grid min-w-0 items-start justify-items-center px-4 py-8 sm:px-8 lg:items-center lg:py-12',
  column: 'relative isolate mx-auto grid w-full min-w-0 content-start gap-6 px-4 py-8 sm:px-8 lg:py-12',
};

/**
 * A page in the atlas look (3 Dec 2026, the user's wish: the home page's style for the site's
 * pages): the site's top bar (the home page's), then the page's one <main> on the textured
 * navy over its `backdrop` (the login page's torn photo corners; none by default), then the
 * footer when asked for. Everything inside is in the atlas look: SiteLookContext tells the
 * shared components, and `atlas-paperwork` recolours the poster look's paperwork (on <html>
 * too while it's open: useAtlasDocument).
 * `layout` is 'centred' (one card) or 'column' (a column of cards `width` wide at most).
 * `mainProps` carries the page's own aria-labelledby / aria-describedby / aria-busy. `bar`
 * false leaves the bar out (the error screen, drawn outside the router and the sign-in).
 * `ground` is 'leather' (the textured navy) or 'paper' (cream: the bucket list's, the user's
 * picture, 16 Dec 2026; its cards stay navy, and what's drawn straight on it sets its own navy).
 */
export default function SitePage({
  children,
  mainProps = {},
  backdrop = null,
  layout = 'centred',
  width = 'max-w-6xl',
  footer = false,
  bar = true,
  ground = 'leather',
}) {
  useAtlasDocument();
  return (
    <SiteLookContext.Provider value='atlas'>
      <div data-site-page='' data-ground={ground} className='atlas-page atlas-paperwork grid min-h-svh grid-rows-[auto_minmax(0,1fr)_auto]'>
        {bar ? <SiteHeader /> : <span aria-hidden='true' />}
        <main id='main-content' tabIndex={-1} className={`${LAYOUTS[layout]} ${layout === 'column' ? width : ''}`} {...mainProps}>
          {backdrop}
          {children}
        </main>
        {footer ? <FooterComponent /> : null}
      </div>
    </SiteLookContext.Provider>
  );
}
