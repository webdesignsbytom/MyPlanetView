import React, { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { FaCheckCircle } from 'react-icons/fa';
import PageNote from '@/components/common/PageNote';

/**
 * The home page's note after an account is deleted (1 Jan 2027, the browser test run's
 * finding 55: the site went home, signed out, with nothing to say it was done). The account
 * page's delete moves home with `{ accountDeleted: true }` in the address's state
 * (AuthProvider deleteAccount). Read in an effect, as the home page is pre-rendered and its
 * first render must match the build's; then the state is taken off the address, so a reload
 * or a later visit shows no note.
 */
function AccountDeletedNote() {
  const location = useLocation();
  const navigate = useNavigate();
  const [shown, setShown] = useState(false);

  useEffect(() => {
    if (!location.state?.accountDeleted) return;
    setShown(true);
    navigate(`${location.pathname}${location.search}${location.hash}`, { replace: true, state: null });
  }, [location, navigate]);

  if (!shown) return null;
  return (
    <div className='atlas-band grid justify-items-center px-4 pt-6' data-account-deleted-note=''>
      <PageNote role='status' className='max-w-xl font-medium' icon={<FaCheckCircle />}>
        Your account has been deleted and you’re signed out. Thank you for travelling with us.
      </PageNote>
    </div>
  );
}

export default AccountDeletedNote;
