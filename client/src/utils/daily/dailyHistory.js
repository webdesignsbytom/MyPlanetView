// The daily landmark's game history (19 Dec 2026, the user's wish: "we need the game history
// below the game"): the games kept in this browser, from its plays (useDailyPlays). Pure.
import { dailyDay, dailyModelId, playState } from './dailyRules';

/** How many games the history shows before "Show all": a week. */
export const HISTORY_SHOWN = 7;

/**
 * The games kept here up to landmark `today`, newest first: each finished day, and each earlier
 * day left unfinished (it can't be played now); today's only once it's over, as till then it's
 * the game above. Each `{ number, day, modelId, guesses, done, won, playedAt }` (`playedAt` the
 * time of its last guess, null for a game kept before it was noted). None before the date is
 * known (`today` null, the first render).
 */
export function historyEntries(plays, today) {
  if (today === null || today === undefined) return [];
  return Object.entries(plays)
    .map(([key, play]) => [Number(key), play])
    .filter(([number, play]) => number <= today && play.guesses.length > 0 && (play.result || number < today))
    .sort(([a], [b]) => b - a)
    .map(([number, play]) => {
      const { guesses, done, won } = playState(play);
      return { number, day: dailyDay(number), modelId: dailyModelId(number), guesses, done, won, playedAt: play.playedAt ?? null };
    });
}

/**
 * The history's totals (20 Dec 2026, the user's wish: "what my total score is"): the games, won,
 * lost, and left unfinished.
 */
export function historyTotals(entries) {
  const won = entries.filter((entry) => entry.won).length;
  const lost = entries.filter((entry) => entry.done && !entry.won).length;
  return { games: entries.length, won, lost, unfinished: entries.length - won - lost };
}
