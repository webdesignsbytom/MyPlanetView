import React, { useEffect, useRef } from 'react';
// Constants
import { HOME_PAGE_URL } from '@/utils/constants/routes';
import { CompanyName } from '@/utils/constants/constants';
// Components
import SitePage from '@/components/site/SitePage';
import CabinSign from '@/components/utils/CabinSign';
import GoldSwash from '@/components/common/GoldSwash';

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
 * screens (components/map/cantOpen/; 15 Dec 2026, the user's wish: it was a plain card): the
 * heading "Turbulence" and the words, a lit "Fasten seat belt" sign over a bumpy flight path
 * (CabinSign), then a way to try again and the home page. It sits outside the router and the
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
      <article data-app-error={kind} className='atlas-card grid w-full max-w-2xl justify-items-center gap-5 px-5 py-8 text-center sm:px-10'>
        <p className='grid items-center gap-3 text-2xs uppercase tracking-wider text-atlas-gold sm:grid-cols-[1.5rem_auto_1.5rem] sm:tracking-xl'>
          <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
          <span>
            {CompanyName} · {words.kicker}
          </span>
          <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
        </p>
        <h1
          id='app-error-heading'
          ref={headingRef}
          tabIndex={-1}
          className='text-4xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:var(--set-title-shadow)] focus:outline-none sm:text-5xl'
        >
          {words.title}
        </h1>
        <GoldSwash className='h-4 w-48 text-atlas-gold sm:w-56' />
        <div className='grid max-w-md gap-2'>
          <p id='app-error-message' className='text-balance'>
            {words.message}
          </p>
          <p className='text-balance text-atlas-muted'>{words.more}</p>
        </div>
        <CabinSign kind={kind} />
        <div className='grid gap-3 sm:grid-flow-col'>
          <button type='button' className='btn-atlas' onClick={() => window.location.reload()}>
            Reload the page
          </button>
          <a href={HOME_PAGE_URL} className='btn-paper'>
            Back to the home page
          </a>
        </div>
      </article>
    </SitePage>
  );
}

export default AppErrorScreen;
