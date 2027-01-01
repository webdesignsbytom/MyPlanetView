import React, { useEffect, useRef } from 'react';
// Constants
import { HOME_PAGE_URL } from '@/utils/constants/routes';
// Components
import SitePage from '@/components/site/SitePage';
import CabinNotice from '@/components/utils/CabinNotice';

// The screen's words, for something gone wrong and for offline
const WORDS = {
  turbulence: {
    kicker: 'Cabin announcement',
    title: 'Turbulence',
    message: 'Something went wrong, and this page couldn’t be drawn.',
    more: 'It may be a hiccup in the connection or a fault on our side. Reloading usually sorts it out; your map and photos are safe.',
  },
  offline: {
    kicker: 'No connection',
    title: 'Airplane mode',
    message: 'You’re offline, and this page needs a connection.',
    more: 'It will open by itself as soon as you’re back online; your map and photos are safe.',
  },
};

/**
 * What the app's error boundary shows when a page fails to draw (a bug, or a page's code that
 * didn't download): an atlas page with one card in the look of the map's "can't be opened"
 * screens (components/map/cantOpen/; 15 Dec 2026, the user's wish: it was a plain card; the card
 * is CabinNotice, shared with the maintenance page): the heading "Turbulence" and the words, a lit
 * "Fasten seat belt" sign over a bumpy flight path (CabinSign), then a way to try again and the
 * home page. It sits outside the router and the
 * auth context, so it has no bar and uses plain links and nothing that needs them. Focus moves
 * to its heading.
 *
 * Offline (the installed app opened with no connection, and the page's code was never
 * downloaded): "Airplane mode", a lit "No signal" sign over a calm path, and it reloads by
 * itself once the connection is back. It's only ever drawn in the browser, after an error, so
 * it can read navigator.onLine.
 */
function AppErrorScreen() {
  const headingRef = useRef(null);
  const offline = typeof navigator !== 'undefined' && navigator.onLine === false;
  const kind = offline ? 'offline' : 'turbulence';
  const words = WORDS[kind];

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
    <SitePage bar={false} layout='middle' mainProps={{ 'aria-labelledby': 'app-error-heading', 'aria-describedby': 'app-error-message' }}>
      <CabinNotice
        sign={kind}
        kicker={words.kicker}
        title={words.title}
        headingId='app-error-heading'
        headingRef={headingRef}
        message={words.message}
        messageId='app-error-message'
        more={words.more}
        cardProps={{ 'data-app-error': kind }}
        actions={
          <>
            <button type='button' className='btn-atlas' onClick={() => window.location.reload()}>
              Reload the page
            </button>
            <a href={HOME_PAGE_URL} className='btn-paper'>
              Back to the home page
            </a>
          </>
        }
      />
    </SitePage>
  );
}

export default AppErrorScreen;
