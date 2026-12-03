import React from 'react';
import SiteHeader from './SiteHeader';
import GlobeBackdrop from './GlobeBackdrop';

/**
 * A page in the atlas look (3 Dec 2026, the user's wish: the home page's style for the site's
 * pages; the login page first): the site's top bar (the home page's), then the page's one
 * <main> on the night green, its content centred over a faint globe (`backdrop`, null for
 * none). `mainProps` carries the page's own aria-labelledby / aria-describedby.
 */
export default function SitePage({ children, mainProps = {}, backdrop = <GlobeBackdrop /> }) {
  return (
    <div data-site-page='' className='atlas-page grid min-h-svh grid-rows-[auto_minmax(0,1fr)]'>
      <SiteHeader />
      <main
        id='main-content'
        tabIndex={-1}
        // Phones: the card under the bar, the page's edges as its margin; from lg, in the
        // middle of the room below the bar
        className='relative isolate grid min-w-0 items-start justify-items-center px-4 py-8 sm:px-8 lg:items-center lg:py-12'
        {...mainProps}
      >
        {backdrop}
        {children}
      </main>
    </div>
  );
}
