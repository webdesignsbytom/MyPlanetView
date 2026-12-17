/**
 * The rows of buttons that work like tabs on the site (one chosen at a time, each showing a
 * different part), as class names: the components use them, and so does the design lab's "Tabs"
 * section (17 Dec 2026, the user's wish: "we will be working on the selector tabs"), so the lab
 * always draws them as the site does. The real rows of tabs (Settings', the Strings panel's, Life's
 * One Shots') are components/common/PanelTabs.jsx. The lab's list of where each is used is
 * utils/designLab/tabOptions.js: keep it in step when a row of tabs is added or moved.
 */

// The postcard maker's "The photo on the front": City, Wilderness, Landmarks, Your photo
// (PostcardPictureFields). Dashed boxes, the chosen one aged paper with a red edge
export const PHOTO_TABS = 'grid grid-cols-2 gap-2';
export const PHOTO_TAB = 'grid grid-flow-col items-center justify-center gap-1.5 border-2 px-2 py-1.5 text-sm font-semibold';
export const PHOTO_TAB_ON = 'paper-aged border-poster-red text-poster-ink';
export const PHOTO_TAB_OFF = 'border-dashed border-poster-brown/60';

// Dashed choices, the chosen one on paper with a red edge: "Whose badges" (BadgeOwnerSwitch) and
// the award's "Which one to share" (AwardShareDialog)
export const DASHED_CHOICE = 'truncate border-2 px-2 py-1 text-sm font-semibold';
export const DASHED_CHOICE_ON = 'border-poster-red bg-poster-paper text-poster-red-deep';
export const DASHED_CHOICE_OFF = 'border-dashed border-poster-brown/60 hover:bg-paper-cream';

// The bucket list page's "All", "To do" and "Completed" (BucketListSection): the site's raised
// quiet button on light mode's cream, cream pills on dark mode's navy (bucket-filter-off,
// styles/bucketList.css: its navy copy's, 16 Dec 2026), the one chosen gold as the numbers card's
// "Add an experience" in both (the raw --atlas-* gold, which dark mode's cream set leaves alone)
const BUCKET_FILTER_SIZE = '[--btn-leading:1.25rem] [--btn-pad-x:0.95rem] [--btn-pad-y:0.3rem] [--btn-size:1rem]';
const BUCKET_PILL =
  'grid place-items-center rounded-full border px-[0.95rem] py-[0.3rem] text-[0.9rem] font-bold leading-5 tracking-[0.01em] shadow-[0_2px_5px_var(--atlas-shadow)]';
export const BUCKET_FILTER_ON = `${BUCKET_PILL} border-(--atlas-gold) bg-linear-to-b from-(--atlas-gold-bright) to-(--atlas-gold) text-(--atlas-deep)`;
export const BUCKET_FILTER_OFF = `btn-paper bucket-filter-off ${BUCKET_FILTER_SIZE}`;

// The admin pages' "Show" filters, each with its count: feedback reports and the print shop's
// orders (AdminStatusFilter, for AdminFeedbackMainContainer and AdminShopPage). The site's
// small buttons, blue with the chosen one burgundy, as many to a row as fit (17 Dec 2026, the
// user's report: squeezed into one row on a phone, they were circles with their words spilling
// out; a phone has the site's dropdown instead)
const ADMIN_FILTER_SIZE = '[--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.25rem] [--btn-size:1rem]';
export const ADMIN_FILTERS = 'grid grid-cols-[repeat(auto-fill,minmax(10.5rem,1fr))] gap-2';
export const ADMIN_FILTER = `btn-paper ${ADMIN_FILTER_SIZE}`;
export const ADMIN_FILTER_ON = `btn-poster ${ADMIN_FILTER_SIZE}`;

// The admin overview's "Which sign-ups" (AdminSignupSourcesSection): the site's two buttons, the
// chosen one the burgundy call to action
export const PERIOD_ON = 'btn-poster';
export const PERIOD_OFF = 'btn-paper';
