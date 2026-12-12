import { createContext, useCallback, useContext, useMemo } from 'react';

// The upgrade dialog (components/plans/UpgradeDialog.jsx; 7 Dec 2026, the user's wish: one
// dialog wherever a plan's limit is hit). App hosts it (UpgradeDialogHost); a page about one
// map (the map page, a trip) says which map through UpgradeMapContext, so the dialog knows its
// plan, whether it's on its owner's plan or one of the free Economy maps, and whether the
// viewer owns it: a map's plan is always its owner's.

/** The host's `show(reason)`, or null outside it. */
export const UpgradeDialogContext = createContext(null);

/** The map a limit is about: `{ mapPlan, tier, isOwner, ownerName }` (upgradeMapOf), or null. */
export const UpgradeMapContext = createContext(null);

/**
 * What the dialog needs of a map: its plan and tier (the map reply's `plan`/`tier`, else its
 * `uploadRules`', which a trip's reply carries), its owner's name, and whether the viewer is
 * the owner.
 */
export function upgradeMapOf(map, { isOwner = false, uploadRules = map?.uploadRules } = {}) {
  return {
    mapPlan: map?.plan?.id ?? uploadRules?.plan ?? null,
    tier: map?.tier ?? uploadRules?.tier ?? null,
    isOwner: Boolean(isOwner),
    ownerName: map?.ownerName ?? null,
  };
}

/**
 * `open(limit, numbers)`: the dialog for `limit` (a key of utils/plans/upgradeReasons.js), with
 * `numbers` `{ used, max, place, message }` and anything that overrides the page's map (`{
 * account: true }` for a limit of the account itself, as a postcard's front). `fromError(err,
 * numbers)` opens it for a refusal that names a limit (the client's `error.planLimit`) and says
 * whether it did. `available`: whether a host is on the page.
 */
export default function useUpgradeDialog() {
  const show = useContext(UpgradeDialogContext);
  const map = useContext(UpgradeMapContext);
  const open = useCallback((limit, numbers = {}) => show?.({ ...(map || {}), ...numbers, limit }), [show, map]);
  const fromError = useCallback(
    (err, numbers = {}) => {
      const planLimit = err?.planLimit;
      if (!show || !planLimit?.limit || planLimit.limit === 'extraMap') return false;
      open(planLimit.limit, { used: planLimit.used, max: planLimit.max, message: err.friendlyMessage || null, ...numbers });
      return true;
    },
    [show, open],
  );
  return useMemo(() => ({ open, fromError, available: Boolean(show) }), [open, fromError, show]);
}
