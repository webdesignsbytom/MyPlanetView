// The animated sea stands still while one of the menu bar's menus is open (13 Dec 2026, the
// user's wish, after the map panels' scroll freeze: "only do it if any of the menus are open
// that come from the menu bar. not little things like popups or badge achieved modals or
// progress menus that are open in the top left"; docs/launch/_SiteChecks/
// Scroll-freeze-on-map-panels.md). The sea redrawn behind a panel cost the graphics chip as
// much as the panel's own scrolling, which stalled it.
//
// The menus are the toolbar's tools (the phone's Menu opens the same ones), the share dialog,
// and the panels opened from inside them: the unplaced photos, the capitals, the strings, the
// trips, planning a trip (from the trips or a ticket) and the upload panel (the toolbar marks
// it as the photo album). They count however
// they were opened: the badges panel from the goal tag too. Not a country's ticket or a pin,
// nor the photo viewer, a slideshow, the tips, the celebration, the award pop-up or the notes
// in the top left.
export const MENU_BAR_PANELS = new Set([
  'switcher',
  'stats',
  'countries',
  'next',
  'timeline',
  'badges',
  'oneShots',
  'bucket',
  'photos',
  'feedback',
  'settings',
  'unplaced',
  'capitals',
  'strings',
  'trips',
  'planTrip',
  'upload',
]);

// Whether the sea stands still for the map page's open panel (`panel`) and share dialog (`sharing`)
export function seaPausedFor({ panel = null, sharing = false } = {}) {
  return Boolean(sharing) || MENU_BAR_PANELS.has(panel);
}
