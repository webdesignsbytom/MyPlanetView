// The postcard maker's choices (22 Dec 2026, the user's pick of the design lab's "Folding
// tickets": "use version 6 in the site"): the site's choice buttons, the blue secondary one and the
// chosen one burgundy, one size of lettering throughout (components/postcards/: the photo's tabs,
// the styles, the letterings, the front's wordings).

// A choice's shape and lettering, whatever its colour
export const POSTCARD_CHOICE =
  'grid grid-flow-col items-center justify-center gap-1.5 text-center [--btn-leading:1.2rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.375rem] [--btn-size:0.95rem]';

/** A choice button's classes: burgundy when chosen (`on`), else the blue secondary one. */
export const postcardChoice = (on) => `${on ? 'btn-poster' : 'btn-paper'} ${POSTCARD_CHOICE}`;

// A radio card drawn as a choice button (a label round its hidden radio): the pointer, and the
// gold focus ring for the keyboard only
export const CHOICE_LABEL =
  'relative cursor-pointer has-[:focus-visible:not([data-pointer-focus])]:outline-2 has-[:focus-visible:not([data-pointer-focus])]:outline-offset-2 has-[:focus-visible:not([data-pointer-focus])]:outline-atlas-gold';
