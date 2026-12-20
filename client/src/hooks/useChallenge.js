import { useCallback, useEffect, useState } from 'react';
// Api
import { getChallenge } from '@/api/challengesApi';
// Hooks
import { challengeKey, keptChallengeSummary } from './useMyChallenges';
// Utils
import { FOR_THE_VISIT, ask, prefetch, recall, remember } from '@/utils/data/panelCache';

const challengeOf = (reply) => reply?.challenge ?? null;

/** Start fetching a challenge and keep it (its row pointed at or focused on the challenges page). Settles, never rejects. */
export const preloadChallenge = (challengeId) => prefetch(challengeKey(challengeId), () => getChallenge(challengeId), challengeOf);

/**
 * One friends challenge (GET /api/challenges/:id), drawn at once (19 Dec 2026, the user's wish:
 * "why does a page need a loading spinner at all. they should just load and then wait for the
 * stuff to populate"). -> `{ challenge, summary, error, replace }`:
 * - `challenge`, the whole challenge (its leaderboard, your map, its link): a copy kept from this
 *   visit at once, else null until it arrives; asked for again quietly every time;
 * - `summary`, what's known from the start for the page's top: the whole challenge, else its
 *   line in your kept challenges list (title, status, what it counts, dates, target), else null;
 * - `error`, when it can't be opened: no copy and a failure, or the server saying it's gone (a
 *   404: left, deleted, or not yours), copy or not;
 * - `replace(updated)`, after a change made here: shown and kept;
 * - `fresh`, once the server's answer has arrived this time (its "since you last looked" is
 *   then today's, so the page may mark it seen).
 */
export default function useChallenge(challengeId) {
  const [state, setState] = useState(() => ({ id: challengeId, challenge: recall(challengeKey(challengeId), FOR_THE_VISIT), error: null, fresh: false }));

  useEffect(() => {
    let cancelled = false;
    const key = challengeKey(challengeId);
    const kept = recall(key, FOR_THE_VISIT);
    setState((was) => (was.id === challengeId ? was : { id: challengeId, challenge: kept, error: null, fresh: false }));
    ask(key, () => getChallenge(challengeId), challengeOf).then(
      (challenge) => {
        if (!cancelled) setState({ id: challengeId, challenge, error: null, fresh: true });
      },
      (err) => {
        if (cancelled || (kept && err?.response?.status !== 404)) return;
        setState({ id: challengeId, challenge: null, error: err?.friendlyMessage || 'This challenge couldn’t be opened.', fresh: false });
      },
    );
    return () => {
      cancelled = true;
    };
  }, [challengeId]);

  const replace = useCallback(
    (updated) => {
      remember(challengeKey(challengeId), updated);
      setState({ id: challengeId, challenge: updated, error: null, fresh: true });
    },
    [challengeId],
  );

  const current = state.id === challengeId ? state : { challenge: null, error: null, fresh: false };
  const summary = current.challenge ?? keptChallengeSummary(challengeId);
  return { challenge: current.challenge, summary, error: current.error, replace, fresh: current.fresh };
}
