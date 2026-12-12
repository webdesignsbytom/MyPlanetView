import React, { useContext } from 'react';
// Auth
import { AuthContext } from '@/auth/AuthContext';
// Hooks
import useUpgradeDialog from '@/hooks/useUpgradeDialog';

/**
 * "No ads with Business", under a travel ad (9 Dec 2026, the user's yes; the upgrade dialog's
 * last row, docs/API.md "Map limits"): opens the upgrade dialog for the account's own plan
 * (`ads`, utils/plans/upgradeReasons.js), as a viewer who pays sees no ads on any map
 * (server/src/utils/offers.js adEveryFor). Only for someone signed in, where the dialog's host
 * is on the page; anyone else sees nothing. `beforeOpen`: what to do first (the slideshow
 * closes itself, as the dialog can't show over it in full screen).
 */
function NoAdsLink({ beforeOpen = null, className = '' }) {
  const user = useContext(AuthContext)?.user;
  const upgrade = useUpgradeDialog();
  if (!user || !upgrade.available) return null;

  const open = () => {
    beforeOpen?.();
    upgrade.open('ads', { account: true });
  };

  return (
    <button type='button' data-no-ads='' onClick={open} className={`text-xs leading-tight underline underline-offset-2 ${className}`}>
      No ads with Business
    </button>
  );
}

export default NoAdsLink;
