import React, { useEffect, useRef } from 'react';
// Constants
import { HOME_PAGE_URL } from '@/utils/constants/routes';
// Components
import SitePage from '@/components/site/SitePage';
import PaperCard from '@/components/common/PaperCard';
import PageTitleCard from '@/components/common/PageTitleCard';

// What the app's error boundary shows when a page fails to draw (a bug, or a page's code
// that didn't download): an atlas page with one card and a way to try again. It sits outside
// the router and the auth context, so it has no bar and uses plain links and nothing that
// needs them. Focus moves to its heading.
//
// Offline (the installed app opened with no connection, and the page's code was never
// downloaded): it says so, and reloads by itself once the connection is back. It's only
// ever drawn in the browser, after an error, so it can read navigator.onLine.
function AppErrorScreen() {
  const headingRef = useRef(null);
  const offline = typeof navigator !== 'undefined' && navigator.onLine === false;

  useEffect(() => {
    headingRef.current?.focus();
  }, []);

  useEffect(() => {
    if (!offline) return undefined;
    const reload = () => window.location.reload();
    window.addEventListener('online', reload, { once: true });
    return () => window.removeEventListener('online', reload);
  }, [offline]);

  return (
    <SitePage bar={false} mainProps={{ 'aria-labelledby': 'app-error-heading' }}>
      <PaperCard
        className='w-full max-w-xl'
        header={
          <PageTitleCard
            embedded
            page='Delayed'
            title={offline ? 'You’re offline' : 'Something went wrong'}
            headingId='app-error-heading'
            headingRef={headingRef}
            headingProps={{ tabIndex: -1 }}
          />
        }
      >
        <p className='max-w-prose leading-relaxed'>
          {offline
            ? 'This page needs a connection. It will open by itself as soon as you’re back online; your map and photos are safe.'
            : 'This page couldn’t be drawn. It may be a hiccup in the connection or a fault on our side. Reloading usually sorts it out; your map and photos are safe.'}
        </p>
        <div className='grid gap-3 sm:grid-cols-[auto_auto] sm:justify-start'>
          <button type='button' className='btn-poster' onClick={() => window.location.reload()}>
            Reload the page
          </button>
          <a href={HOME_PAGE_URL} className='btn-paper'>
            Back to the home page
          </a>
        </div>
      </PaperCard>
    </SitePage>
  );
}

export default AppErrorScreen;
