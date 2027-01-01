// The daily landmark game's advert drawn as the game itself, filling any box (components/plans/
// HouseGameFill.jsx; 31 Dec 2026, the user's wish: each set of adverts in its own look): the
// landmark it shows, and the parts it leaves out where they don't fit.
import { judgeGuess } from '@/utils/daily/dailyRules';

/**
 * The landmark the advert shows, as the game shows a day's: one the game never asks (utils/daily/
 * dailyOrder.js DAILY_GIVEAWAYS, its name saying its country), so the advert spoils no day's game.
 * Its place and shape as utils/map/landmarkModels.js has them (a test keeps them in step), and two
 * misses at it: further, then nearer.
 */
export const GAME_SAMPLE = Object.freeze({
  model: Object.freeze({ id: 'hungarian-parliament', latitude: 47.48242, longitude: 19.07067, maps: Object.freeze(['HU']), aspect: 1.9269 }),
  misses: Object.freeze(['ES', 'DE']),
});

/** The two misses as the game judges them (`{ code, correct, km, direction }`), for its guesses' rows. */
export const GAME_SAMPLE_GUESSES = Object.freeze(GAME_SAMPLE.misses.map((code) => Object.freeze(judgeGuess(code, GAME_SAMPLE.model))));

/**
 * The parts each layout leaves out, in turn, while the words don't fit or the landmark would be too
 * small: the rules first, then the hint's line, the guesses' rows, the card's title strip, the
 * landmark itself, and last the line of what it is. The hook and the button always stay. In a strip
 * or a slim one (one row), the small title over the hook first.
 */
export const GAME_DROPS = Object.freeze({
  column: Object.freeze(['points', 'caption', 'guesses', 'header', 'picture', 'info']),
  row: Object.freeze(['caption', 'points', 'guesses', 'header', 'picture', 'info']),
  strip: Object.freeze(['kicker', 'picture', 'info']),
  slim: Object.freeze(['kicker', 'picture', 'info']),
});

/** Whether `part` shows in `layout` after `level` parts have been left out. */
export function gameShows(layout, level, part) {
  const at = (GAME_DROPS[layout] ?? []).indexOf(part);
  return at < 0 || at >= level;
}

/** The smallest the landmark may be drawn, its height in CSS pixels, at `scale`: in a slim one, a list photo's. */
export const gamePictureMin = (scale, layout = null) => (layout === 'slim' ? 40 : Math.max(56, Math.round(80 * scale)));
