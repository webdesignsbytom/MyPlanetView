import React, { Suspense, lazy, useCallback, useState } from 'react';
// Hooks
import { UpgradeDialogContext } from '@/hooks/useUpgradeDialog';
// Components
import { SiteLookContext } from '@/components/site/siteLook';

// The dialog's code loads the first time a limit is hit
const UpgradeDialog = lazy(() => import('./UpgradeDialog'));

// Hosts the upgrade dialog for the whole site (App): anything under it opens it through
// useUpgradeDialog(). It's drawn in a portal on <body>, in the atlas look every page has.
function UpgradeDialogHost({ children }) {
  const [reason, setReason] = useState(null);
  const show = useCallback((next) => setReason({ ...next, key: Date.now() }), []);
  const close = useCallback(() => setReason(null), []);

  return (
    <UpgradeDialogContext.Provider value={show}>
      {children}
      {reason ? (
        <SiteLookContext.Provider value='atlas'>
          <Suspense fallback={null}>
            <UpgradeDialog key={reason.key} reason={reason} onClose={close} />
          </Suspense>
        </SiteLookContext.Provider>
      ) : null}
    </UpgradeDialogContext.Provider>
  );
}

export default UpgradeDialogHost;
