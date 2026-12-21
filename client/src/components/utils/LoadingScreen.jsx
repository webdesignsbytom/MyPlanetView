import React from 'react';
// Components
import SiteHeader from '../site/SiteHeader';

/**
 * What shows in a page's place while it can't be drawn yet: its code still downloading (App's
 * Suspense) or the sign-in check still running (the guards, utils/user/AuthenticateUser.jsx).
 * Since 21 Dec 2026 (the user's wish: "all pages should just load and then have empty panels while
 * we wait for content") only the page's frame: the site's bar over the page's empty ground, in
 * the atlas look, light or dark, so the page then fills in under the same bar. No words or spinner
 * on screen ("The content is loading, please wait..." went); screen readers hear that it's
 * loading. No <main>, which the page brings. Rarely seen: the first render waits for a page's code
 * (main.jsx), and moving between pages keeps the last one up until the next is ready (the router's
 * transitions).
 */
function LoadingScreen() {
  return (
    <div className='atlas-page atlas-paperwork grid min-h-svh grid-rows-[auto_minmax(0,1fr)]' data-page-frame=''>
      <SiteHeader />
      <div id='loading-screen' aria-busy='true'>
        <p role='status' className='sr-only'>
          Loading the page…
        </p>
      </div>
    </div>
  );
}

export default LoadingScreen;
