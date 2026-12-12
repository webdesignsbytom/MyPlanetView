import { useEffect, useState } from 'react';
// Api
import { getCommunityCounts } from '@/api/communityApi';
// Utils
import { shownCounts } from '@/utils/members/shownMemberWords';

/**
 * The community counts (docs/API.md, "Community counts"), asked once a visit and shared by the
 * home and Pricing pages. Both are pre-rendered, and their first render must match the build's,
 * so the counts always arrive in an effect: null until then, and if the request fails. In
 * development, a count the server keeps back is the test site's sample (shownMemberWords.js).
 * -> `{ countriesColouredIn: number | null } | null`
 */
export default function useCommunityCounts() {
  const [counts, setCounts] = useState(null);

  useEffect(() => {
    let alive = true;
    getCommunityCounts()
      .then((answer) => alive && setCounts(shownCounts(answer)))
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, []);

  return counts;
}
