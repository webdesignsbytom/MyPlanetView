// The travel showdown's advert drawn as the showdown itself, filling any box (components/plans/
// HouseShowdownFill.jsx; 31 Dec 2026, the user's wish: each set of adverts in its own look): its
// example head to head, and the parts it leaves out where they don't fit.
import { medalsFor } from '@/utils/vs/vsRules';

/**
 * The example's categories (`[{ category, values: [yours, theirs] }]`, the card's `scores`) as the
 * showdown compares them: each with its medals (`medals: [yours, theirs]`, the showdown's own rule,
 * utils/vs/vsRules.js) and your share of the two numbers (`share`, 0 to 100, 50 for none), the bar's.
 */
export function showdownRows(scores) {
  return scores.map(({ category, values }) => {
    const [yours, theirs] = values;
    return { category, values, medals: medalsFor(values), share: yours + theirs ? Math.round((yours / (yours + theirs)) * 100) : 50 };
  });
}

// The head to head's categories, by the parts' names: the first, then the second and the third
export const SHOWDOWN_ROW_PARTS = Object.freeze(['first', 'second', 'third']);

/**
 * The parts each layout leaves out, in turn: `words` while the words' side doesn't fit, `board`
 * while the head to head's side doesn't (a row's and a strip's, beside the words). In a column, one
 * list: what it is in boarding-pass fields first, then the third category, the kicker, the second,
 * the line of what it is, the first and last the head to head itself. In a slim one (one list item),
 * the kicker, the score, Vs mode's stamp and the line of what it is. The hook and the button always stay.
 */
export const SHOWDOWN_DROPS = Object.freeze({
  column: Object.freeze({ words: Object.freeze(['fields', 'third', 'kicker', 'second', 'info', 'first', 'board']), board: Object.freeze([]) }),
  row: Object.freeze({ words: Object.freeze(['fields', 'kicker', 'info']), board: Object.freeze(['third', 'second', 'first', 'board']) }),
  strip: Object.freeze({ words: Object.freeze(['kicker', 'info']), board: Object.freeze(['third', 'second', 'first', 'board']) }),
  slim: Object.freeze({ words: Object.freeze(['kicker', 'board', 'stamp', 'info']), board: Object.freeze([]) }),
});

/** Whether `part` shows in `layout` with `words` of its words' parts and `board` of its head to head's left out. */
export function showdownShows(layout, words, board, part) {
  const drops = SHOWDOWN_DROPS[layout] ?? SHOWDOWN_DROPS.column;
  const inWords = drops.words.indexOf(part);
  const inBoard = drops.board.indexOf(part);
  return !((inWords >= 0 && inWords < words) || (inBoard >= 0 && inBoard < board));
}

/** The narrowest a category's bar may be drawn, in CSS pixels, at `scale`: any narrower and the head to head is too cramped to read. */
export const showdownBarMin = (scale) => Math.max(20, Math.round(36 * scale));
