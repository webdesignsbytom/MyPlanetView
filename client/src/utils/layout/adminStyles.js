/**
 * The admin pages' own pieces, plain and compact (17 Dec 2026, the user's report from a phone:
 * "bad design on phones for a number of these containers in the admin pages", "dont need the
 * fancy site close x in the admin pages", the members list "ugly and bad design"). Every admin
 * page is in the atlas look (AppPageShell), so these use its tokens: no dashed paper slips inside
 * the cards, less room inside on a phone, and the site's buttons at their small size.
 */

// One thing in a list (a user, an event, a report, an offer, a code…), or a list's filters: a
// raised navy panel with a thin muted gold edge
export const ADMIN_ROW = 'grid content-start gap-3 rounded-lg border border-atlas-gold-muted/60 bg-atlas-raised p-3 text-atlas-cream sm:p-4';

// A thin line between the parts of a row (its numbers, its details)
export const ADMIN_RULE = 'border-t border-atlas-gold-muted/40 pt-3';

// Small tags that wrap like words: inline blocks on lines tall enough to leave a gap between
// rows (a grid's auto-fit row squeezed them into each other on a phone: "WARNINOPEN")
export const ADMIN_TAGS = 'leading-7 *:me-1.5';
export const ADMIN_TAG = 'inline-block rounded px-2 align-middle text-xs font-semibold leading-6';

// A tag's colours by what it says
export const ADMIN_TAG_TONES = {
  good: 'tone-good',
  warn: 'tone-warn',
  bad: 'tone-danger',
  muted: 'tone-muted',
  info: 'bg-atlas-info/15 text-atlas-info',
};

// The site's buttons at components/common/Button's `small` size, a little taller for a finger
export const ADMIN_SMALL = '[--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.25rem] [--btn-size:1rem] pointer-coarse:[--btn-pad-y:0.5rem]';

// A row's buttons: as many to a row as fit, each at least as wide as "Deactivate"; one alone on
// its row keeps its own width
export const ADMIN_BUTTONS = 'grid grid-cols-[repeat(auto-fill,minmax(7.5rem,1fr))] gap-2';

// A label over a value, on the row's muted gold
export const ADMIN_LABEL = 'text-xs font-semibold uppercase tracking-wide text-atlas-gold-muted';
