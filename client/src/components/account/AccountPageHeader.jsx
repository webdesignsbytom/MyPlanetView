import React from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Components
import GoldSwash from '@/components/common/GoldSwash';
import LinedKicker from '@/components/common/LinedKicker';

/**
 * The account page's top (19 Dec 2026, the user's wish: the site's style, "but we dont want to go
 * over the top cos its more of a data page"): on the page's own paper, no card or pictures, the
 * kicker between gold lines, the page's one h1, the gold swash and who is signed in (the page's
 * <main> is labelled and described by them, in AccountPage). Its words are the ground's: navy on
 * light mode's paper, cream on dark mode's leather.
 */
function AccountPageHeader({ className = '' }) {
  const { user } = useAuth();

  return (
    <header className={`ground-inset grid justify-items-start gap-3 text-ground-ink ${className}`} data-account-header=''>
      <LinedKicker size='small' line='bg-ground-gold'>
        Passport office
      </LinedKicker>
      {/* One size smaller below 350px (24 Dec 2026, the user's wish): at 320 "Account" ran past the screen */}
      <h1 id='account-title' className='text-4xl font-bold uppercase leading-none tracking-wide text-ground-title focus:outline-none min-[350px]:text-5xl sm:text-6xl'>
        Your account
      </h1>
      <GoldSwash className='h-4 w-44 text-ground-gold sm:w-56' />
      <p id='account-subtitle' className='text-lg'>
        Signed in as <span className='font-semibold break-all'>{user?.email}</span>
      </p>
    </header>
  );
}

export default AccountPageHeader;
