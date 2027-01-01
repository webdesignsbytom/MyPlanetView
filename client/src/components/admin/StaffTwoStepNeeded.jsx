import React, { useState } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Constants
import { ACCOUNT_PAGE_URL, ADMIN_PAGE_URL, HOME_PAGE_URL } from '@/utils/constants/routes';
import { CompanyName } from '@/utils/constants/constants';
import { sectionId } from '@/utils/account/accountSections';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import AppLink from '@/components/common/AppLink';
import GoldSwash from '@/components/common/GoldSwash';

// What each gate says (utils/account/twoStep.js twoStepGate; the server's words, responses.js
// staffTwoStepNeeded and staffTwoStepThisSignIn)
const GATES = {
  setup: {
    heading: 'Two-step sign-in needed',
    text: 'The admin pages need two-step sign-in. Set it up on your account page, under Two-step sign-in, then come back.',
  },
  signInAgain: {
    heading: 'Sign in again with your code',
    text: 'This sign-in didn’t use your two-step code. Sign out, then sign in again with your code to open the admin pages.',
  },
};

/**
 * In place of an admin page for staff without two-step sign-in in this session (31 Dec 2026, the
 * audit's SEC-3; the server refuses their admin calls the same way, middleware/auth.js): one card
 * in the 404 page's look saying why, with the way on, to the account page's two-step section to
 * set it up, or signing out to sign in again with a code.
 */
function StaffTwoStepNeeded({ gate }) {
  const { logout } = useAuth();
  const [leaving, setLeaving] = useState(false);
  const words = GATES[gate] ?? GATES.setup;

  const signOut = async () => {
    if (leaving) return;
    setLeaving(true);
    const result = await logout();
    if (!result?.ok) setLeaving(false);
  };

  return (
    <>
      {/* A tab title of its own, as every page has: its heading, with the admin pages' noindex
          head (2 Jan 2027, the browser test run's finding 46: the tab showed only the address,
          as the admin page it stands in for, which sets its own, never renders) */}
      <AppPageHead route={ADMIN_PAGE_URL} title={words.heading} />
      <PublicPageLayout layout='middle' mainProps={{ 'aria-labelledby': 'staff-two-step-heading' }}>
        <article
          data-staff-two-step={gate}
          className='atlas-card grid w-full max-w-2xl justify-items-center gap-5 justify-self-center px-5 py-8 text-center sm:px-10'
        >
          <p className='text-2xs uppercase tracking-wider text-atlas-gold sm:tracking-xl'>{CompanyName} · Admin pages</p>
          <h1 id='staff-two-step-heading' className='text-3xl font-bold leading-tight text-atlas-title sm:text-4xl'>
            {words.heading}
          </h1>
          <GoldSwash className='h-4 w-48 text-atlas-gold sm:w-56' />
          <p className='max-w-md text-balance'>{words.text}</p>
          <nav aria-label='Ways on' className='grid w-full max-w-md gap-3 sm:grid-cols-2'>
            {gate === 'signInAgain' ? (
              <button type='button' className='btn-atlas' onClick={signOut} aria-busy={leaving}>
                {leaving ? 'Signing out…' : 'Sign out'}
              </button>
            ) : (
              <AppLink to={`${ACCOUNT_PAGE_URL}#${sectionId('two-step')}-heading`} label='Set up two-step sign-in' className='btn-atlas' />
            )}
            <AppLink to={HOME_PAGE_URL} label='Back to the home page' className='btn-paper' />
          </nav>
        </article>
      </PublicPageLayout>
    </>
  );
}

export default StaffTwoStepNeeded;
