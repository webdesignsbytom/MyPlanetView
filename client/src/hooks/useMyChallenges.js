import { useEffect, useState } from 'react';
// Api
import { getMyChallenges } from '@/api/challengesApi';
// Utils
import { FOR_THE_VISIT, ask, forget, justAnswered, prefetch, recall, refetch, remember } from '@/utils/data/panelCache';
import { listHasNews, setChallengeNews } from '@/utils/challenges/challengeNews';

// The challenges you're in, kept for the visit in the panel cache (cleared when the account
// changes): fetched in the background once you're signed in (useSignedInPreloads), so the
// challenges page shows them at once (14 Dec 2026, the user's wish: no spinner every time
// it opens, but a quiet check for changes)
const CHALLENGES_KEY = 'my-challenges';
// Each list as it arrives tells the site bar whether anything's new (its "Challenges" dot)
const listOf = (reply) => {
  const list = reply?.challenges ?? [];
  setChallengeNews(listHasNews(list));
  return list;
};

// Each challenge opened, kept for the visit too (useChallenge.js, 19 Dec 2026)
export const challengeKey = (challengeId) => `challenge:${challengeId}`;

/** A challenge's line in the kept list (its title, status, measure, dates, target), or null. */
export const keptChallengeSummary = (challengeId) => recall(CHALLENGES_KEY, FOR_THE_VISIT)?.find((challenge) => challenge.id === challengeId) ?? null;

/** Fetched and kept, unless a fresh copy is here or on its way. Settles, never rejects. */
export const preloadMyChallenges = () => prefetch(CHALLENGES_KEY, () => getMyChallenges(), listOf);

/**
 * After a change of our own (one started, joined, changed, left or deleted): the kept list
 * asked for again, so the challenges page shows it as it now is. `goneId`, a challenge left
 * or deleted, comes off the kept copy at once.
 */
export function challengesChanged(goneId = null) {
  const kept = recall(CHALLENGES_KEY, FOR_THE_VISIT);
  if (kept && goneId) remember(CHALLENGES_KEY, kept.filter((challenge) => challenge.id !== goneId));
  if (kept && goneId) setChallengeNews(listHasNews(kept.filter((challenge) => challenge.id !== goneId)));
  // Its own kept copy goes too, so it never opens again as if still yours
  if (goneId) forget(challengeKey(goneId));
  // Settles, never rejects or throws: the change itself has worked
  return refetch(CHALLENGES_KEY, () => getMyChallenges(), listOf);
}

/**
 * The challenges you're in (GET /api/challenges), newest joined first.
 * -> `{ challenges, error }`: `challenges` null until the first answer. A copy from this
 * visit shows at once and is asked for again quietly every time (a friend may have joined,
 * a count moved); a failure then leaves the copy as it was. With no copy, a failure is `error`.
 */
export default function useMyChallenges() {
  const [state, setState] = useState(() => ({ challenges: recall(CHALLENGES_KEY, FOR_THE_VISIT), error: null }));

  useEffect(() => {
    let cancelled = false;
    const kept = recall(CHALLENGES_KEY, FOR_THE_VISIT);
    // An answer from a moment ago (the one fetched once signed in, as the map's challenges tag
    // mounts) is the check: not asked for twice (2 Jan 2027, the browser test run's finding 3)
    if (kept && justAnswered(CHALLENGES_KEY)) return undefined;
    ask(CHALLENGES_KEY, () => getMyChallenges(), listOf).then(
      (challenges) => {
        if (!cancelled) setState({ challenges, error: null });
      },
      (err) => {
        if (!cancelled && !kept) setState({ challenges: [], error: err?.friendlyMessage || 'Your challenges couldn’t be loaded.' });
      },
    );
    return () => {
      cancelled = true;
    };
  }, []);

  return state;
}
