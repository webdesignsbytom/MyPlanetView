// The Polarsteps import's advert drawn as the import page itself, filling any box (components/plans/
// HouseImportFill.jsx; 31 Dec 2026, the user's wish: each set of adverts in its own look): the page's
// title on its navy, its three steps as the page's cards, what comes over ticked, and the parts it
// leaves out where they don't fit. The layouts are utils/plans/houseFit.js `fillFrame`'s.

// The parts each layout leaves out, in turn, while the words don't fit: the line under the cards
// (read on your device), the page's name over the hook, the first and last steps (the one with what
// comes over stays, under its own title), the gold swash, that card too, then the line of what it is.
// The hook and the button always stay. A strip and a slim one show only what comes over.
export const IMPORT_DROPS = Object.freeze({
  column: Object.freeze(['note', 'kicker', 'others', 'swash', 'card', 'info']),
  row: Object.freeze(['note', 'kicker', 'others', 'swash', 'card', 'info']),
  strip: Object.freeze(['swash', 'kicker', 'card', 'info']),
  slim: Object.freeze(['kicker', 'card', 'info']),
});

/** Whether `part` shows in `layout` after `level` parts have been left out. */
export function importShows(layout, level, part) {
  const drops = IMPORT_DROPS[layout] ?? [];
  const at = drops.indexOf(part);
  return at < 0 || at >= level;
}

// The hook in the page title's capitals steps down a size at a time while its longest word is wider
// than its room (a box 180 wide: "POLARSTEPS?"), at most this many times
export const IMPORT_HOOK_STEPS = 4;

/** The hook's size at `step` steps down, as a share of its own (1, 0.86, 0.74…). */
export const importHookScale = (step) => Math.round(0.86 ** Math.max(0, step) * 100) / 100;

/**
 * The step cards shown: all three (`{ number, heading, words | ticks }`, numbered from 1, each under
 * its own title), or `alone` only the one with what comes over (its `ticks`), with no number, under
 * its own title for that (`alone`, else its title).
 */
export function importStepsShown(steps = [], { alone = false } = {}) {
  if (!alone) return steps.map((step, at) => ({ ...step, number: at + 1, heading: step.title }));
  const what = steps.find((step) => step.ticks?.length);
  return what ? [{ ...what, number: null, heading: what.alone ?? what.title }] : [];
}
