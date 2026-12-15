import { useEffect, useState } from 'react';
// Api
import { getTripSeen } from '@/api/travelApi';

/**
 * The landmarks and One Shots seen on a trip (docs/API.md "Seen on a trip"): `{ seen, loading,
 * error }`, `seen` `{ landmarks, oneShots }` once it's here. Through a trip's link with `shareCode`.
 */
export default function useTripSeen({ tripId, shareCode = null }) {
  const [state, setState] = useState({ key: null, seen: null, error: null });
  const key = shareCode ? `share:${shareCode}` : tripId ? `trip:${tripId}` : null;

  useEffect(() => {
    if (!key) return undefined;
    let current = true;
    getTripSeen({ tripId, shareCode }).then(
      (seen) => current && setState({ key, seen, error: null }),
      (err) => current && setState({ key, seen: null, error: err.friendlyMessage || 'What you saw could not be loaded.' }),
    );
    return () => {
      current = false;
    };
  }, [key, tripId, shareCode]);

  const mine = state.key === key ? state : { seen: null, error: null };
  return { seen: mine.seen, error: mine.error, loading: Boolean(key) && !mine.seen && !mine.error };
}
