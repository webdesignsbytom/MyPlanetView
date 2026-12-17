// What's fetched in the background once someone is signed in (hooks/useSignedInPreloads.js,
// which loads this when the browser is idle, keeping the API code off every page's first
// download): the challenges they're in, and their own map's bucket list, each kept for the
// visit in the panel cache, so the challenges and bucket list pages open with them (14 Dec
// 2026, the user's wish: no loading spinner every time they open). Your map is picked from the
// map list as /bucket-list picks it (the map last open, else your main map), and your main map
// noted for that page.
import { preloadMyChallenges } from '@/hooks/useMyChallenges';
import { preloadBucketList } from '@/hooks/useBucketList';
import { pickDefaultMap, pickYourMap, rememberDefaultMap } from '@/hooks/useDefaultMap';
import { myMaps } from '@/utils/map/mapListCache';

/**
 * Fetch and keep them for `userId`, unless `stillWanted()` turns false meanwhile (signed out,
 * or another account). Settles, never rejects: a failure is for the page to say.
 */
export async function preloadSignedIn(userId, stillWanted = () => true) {
  if (!userId || !stillWanted()) return;
  const challenges = preloadMyChallenges();
  try {
    const list = myMaps.peek(userId) || (await myMaps.load(userId));
    const pick = stillWanted() ? pickYourMap(list, userId) : null;
    if (pick) {
      rememberDefaultMap(userId, pickDefaultMap(list).id);
      await preloadBucketList(pick.id);
    }
  } catch {
    // The map list couldn't be read: /bucket-list asks again, and says so
  }
  await challenges;
}
