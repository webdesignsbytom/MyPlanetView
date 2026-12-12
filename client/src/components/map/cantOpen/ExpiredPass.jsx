import React, { useEffect, useRef, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Constants
import { LOGIN_PAGE_URL } from '@/utils/constants/routes';
// Components
import BoardingPass from '@/components/auth/BoardingPass';

/**
 * The map can't be opened because the session ended while the tab stayed open (the reason
 * 'session', utils/map/mapErrorReason.js; 9 Dec 2026, the user's wish: a look for each reason):
 * the login page's boarding pass with a red "Expired" stamp slammed across it, and "Sign in
 * again", which comes back to this map afterwards (the login form's `state.from`).
 *
 * The page still thinks you're signed in (only the server knows the session ended), and the
 * sign-in page sends a signed-in visitor straight back: so "Sign in again" asks the server
 * first, whose 401 signs this page out (AuthProvider `refresh`), then opens the sign-in page.
 * The map page's own guard may get there first (AuthenticateUser), with the same `from`. Signed
 * in again meanwhile (in another tab), it opens the map again instead.
 */
export default function ExpiredPass() {
  const location = useLocation();
  const navigate = useNavigate();
  const { refresh } = useAuth();
  const here = `${location.pathname}${location.search}${location.hash}`;
  const [asking, setAsking] = useState(false);
  // Gone once the sign-in guard has moved the page on
  const shown = useRef(true);
  useEffect(() => {
    shown.current = true;
    return () => {
      shown.current = false;
    };
  }, []);

  async function signInAgain() {
    setAsking(true);
    const session = await refresh({ silent: true });
    if (!shown.current) return;
    if (session.ok) {
      window.location.reload();
      return;
    }
    navigate(LOGIN_PAGE_URL, { state: { from: here } });
  }

  return (
    <div data-cant-open='session' className='relative grid w-full max-w-2xl py-8'>
      <BoardingPass
        kicker='Boarding pass'
        title='Pass expired'
        subtitle='You were signed out while this page was open.'
        route={{ from: 'This map', to: 'Sign-in desk' }}
        stub={['Flight MPV 401', 'Gate closed', 'Seat —']}
        stamp={['Gate', 'closed']}
        widthClassName=''
      >
        <div className='grid justify-items-center gap-4 text-center'>
          <p>Sign in again and we’ll bring you straight back to this map.</p>
          <button type='button' className='btn-atlas' disabled={asking} onClick={signInAgain}>
            Sign in again
          </button>
        </div>
      </BoardingPass>
      {/* The stamp, across the tear-off stub and its perforation, never over the words (which
          say it too): the stub's middle, a strip along the foot on phones, a column on the
          right (9.5rem, so its middle is 4.75rem in) from sm */}
      <span
        aria-hidden='true'
        data-expired-stamp=''
        className='pointer-events-none absolute bottom-[5.75rem] left-1/2 -translate-x-1/2 translate-y-1/2 -rotate-12 sm:bottom-auto sm:left-auto sm:right-[4.75rem] sm:top-[62%] sm:translate-x-1/2 sm:-translate-y-1/2'
      >
        <span className='block rounded-lg border-[5px] border-double border-atlas-alert px-3 py-0.5 text-2xl font-bold uppercase tracking-widest text-atlas-alert opacity-90 motion-safe:animate-stamp-slam'>
          Expired
        </span>
      </span>
    </div>
  );
}
