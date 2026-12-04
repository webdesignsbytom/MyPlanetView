import React from 'react';
// Components
import LoadingSpinner from './LoadingSpinner';
import SiteHeader from '../site/SiteHeader';

// While a page's code downloads (App's Suspense): the atlas look's page (3 Dec 2026, the user's
// wish), its top bar and a message, with no <main>, which the page brings
function LoadingScreen() {
  return (
    <div className='atlas-page atlas-paperwork grid min-h-svh grid-rows-[auto_minmax(0,1fr)]'>
      <SiteHeader />
      <div
        id='loading-screen'
        className='grid w-full place-items-center px-8 text-center'
        aria-live='polite'
        aria-busy='true'
        role='alert'
        aria-labelledby='loading-description'
      >
        <div className='grid justify-items-center gap-4'>
          <p id='loading-description' className='text-2xl'>
            The content is loading, please wait...
          </p>
          <LoadingSpinner md={true} />
        </div>
      </div>
    </div>
  );
}

export default LoadingScreen;
