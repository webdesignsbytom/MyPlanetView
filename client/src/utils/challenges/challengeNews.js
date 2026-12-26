// Whether any friends challenge you're in has news since you last looked (docs/history/HISTORY.md job 23):
// a tiny store the challenges list sets as it arrives (hooks/useMyChallenges.js, the signed-in
// preloads too), read by the site bar's "Challenges" dot (components/site/SiteHeader.jsx). No
// imports of its own, as the bar is on every page's first download. Never true in the first
// render (the server's snapshot), so hydration matches.

let hasNews = false;
const listeners = new Set();

/** A list's news: a challenge with something new, or a finished one whose result you haven't seen. */
export const listHasNews = (challenges) => Array.isArray(challenges) && challenges.some((c) => Boolean(c.news) || (Boolean(c.medal) && !c.resultSeen));

export function setChallengeNews(value) {
  const next = Boolean(value);
  if (next === hasNews) return;
  hasNews = next;
  for (const listener of listeners) listener();
}

export function subscribeChallengeNews(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export const challengeNewsNow = () => hasNews;
export const challengeNewsAtBuild = () => false;
