import React from 'react';
import SiteHeader from './SiteHeader';
import { SiteLookContext, useAtlasDocument } from './siteLook';
import FooterComponent from '@/components/footer/FooterComponent';
import FooterSlimLine from '@/components/footer/FooterSlimLine';

// The main's three layouts: one card centred in the room below the bar (the sign-in pages; on
// phones under the bar, the page's edges as its margin), one card in the middle of its room at
// every size (the error screens: "Turbulence" and the 404; 20 Dec 2026, the user's report: on a
// phone "Turbulence" sat at the top over an empty half), or a column of cards (the public
// pages: About, FAQ, Pricing, the guides…), long text keeping its own line length inside them
const LAYOUTS = {
  centred: 'relative isolate grid min-w-0 items-start justify-items-center px-4 py-8 sm:px-8 lg:items-center lg:py-12',
  middle: 'relative isolate grid min-w-0 place-items-center px-4 py-8 sm:px-8 lg:py-12',
  column: 'relative isolate mx-auto grid w-full min-w-0 content-start gap-6 px-4 py-8 sm:px-8 lg:py-12',
};

/**
 * A page in the atlas look (3 Dec 2026, the user's wish: the home page's style for the site's
 * pages): the site's top bar (the home page's), then the page's one <main> over its `backdrop`
 * (the login page's torn photo corners; none by default), then the footer when asked for.
 * Everything inside is in the atlas look: SiteLookContext tells the shared components, and
 * `atlas-paperwork` recolours the poster look's paperwork (on <html> too while it's open:
 * useAtlasDocument).
 * Its ground follows the device's light or dark mode (17 Dec 2026, the user's design: the bucket
 * list page for light mode, its navy copy for dark): the cream paper with navy cards, or the
 * navy with cream cards (styles/index.css atlas-page, atlas-tokens-cream). What's drawn
 * straight on the ground reads the ground-* colours.
 * `layout` is 'centred' (one card), 'middle' (one card in the middle of the room on every
 * screen) or 'column' (a column of cards `width` wide at most).
 * `footer` true draws the site's footer, 'slim' its one line (the sign-in pages: FooterSlimLine).
 * `mainProps` carries the page's own aria-labelledby / aria-describedby / aria-busy. `bar`
 * false leaves the bar out (the error screen, drawn outside the router and the sign-in).
 */
export default function SitePage({ children, mainProps = {}, backdrop = null, layout = 'centred', width = 'max-w-6xl', footer = false, bar = true }) {
  useAtlasDocument({ sitePage: true });
  return (
    <SiteLookContext.Provider value='atlas'>
      <div data-site-page='' className='atlas-page atlas-paperwork grid min-h-svh grid-rows-[auto_minmax(0,1fr)_auto]'>
        {bar ? <SiteHeader /> : <span aria-hidden='true' />}
        <main id='main-content' tabIndex={-1} className={`${LAYOUTS[layout]} ${layout === 'column' ? width : ''}`} {...mainProps}>
          {backdrop}
          {children}
        </main>
        {footer === 'slim' ? <FooterSlimLine /> : footer ? <FooterComponent /> : null}
      </div>
    </SiteLookContext.Provider>
  );
}
