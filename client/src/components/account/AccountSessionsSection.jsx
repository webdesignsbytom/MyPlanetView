import React, { useRef, useState } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Components
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import { AccountAlert, AccountRow, BUTTON_SIZE, PARTS } from './accountParts';

// The account's devices (20 Dec 2026, the account page in the site's style): a row for the other
// devices and one for this one, each its words on the left and its button on the right
function AccountSessionsSection() {
  const { revokeOtherSessions, logout } = useAuth();

  const [busy, setBusy] = useState(false);
  const [loggingOut, setLoggingOut] = useState(false);
  const [alert, setAlert] = useState({ message: '', variant: 'error' });
  const alertRef = useRef(null);

  // Success leaves the page; a failure says they're still logged in
  const onLogout = async () => {
    if (loggingOut) return;
    setLoggingOut(true);
    setAlert({ message: '', variant: 'error' });
    const result = await logout();
    if (result.ok) return;
    setLoggingOut(false);
    setAlert({ message: result.error, variant: 'error' });
    requestAnimationFrame(() => alertRef.current?.focus());
  };

  const onRevoke = async () => {
    setBusy(true);
    const result = await revokeOtherSessions();
    setBusy(false);
    setAlert(
      result.ok
        ? { message: "You've been signed out everywhere else.", variant: 'success' }
        : { message: result.error, variant: 'error' },
    );
    requestAnimationFrame(() => alertRef.current?.focus());
  };

  return (
    <div className='grid gap-4'>
      <div className={PARTS}>
        <AccountRow
          id='others'
          title='Other devices'
          action={
            <button type='button' className={`btn-poster ${BUTTON_SIZE}`} onClick={onRevoke} disabled={busy}>
              {busy ? <LoadingSpinner xs /> : 'Sign out other devices'}
            </button>
          }
        >
          <p>Signed in on a shared or lost device? Sign out of every other browser and device.</p>
        </AccountRow>
        <AccountRow
          id='this'
          title='This device'
          action={
            <button type='button' className={`btn-paper ${BUTTON_SIZE}`} onClick={onLogout} aria-busy={loggingOut}>
              {loggingOut ? 'Logging out…' : 'Log out'}
            </button>
          }
        >
          <p>Sign out of {CompanyName} in this browser.</p>
        </AccountRow>
      </div>
      <AccountAlert innerRef={alertRef} message={alert.message} variant={alert.variant} />
    </div>
  );
}

export default AccountSessionsSection;
