// A map panel's button look (a compact btn-poster), the same in every map style: `quiet` for
// secondary actions (parchment), `danger` for removing things (btn-danger). MapActionButton
// uses it, and so does a link that should look like one (Settings' "Bring trips from
// Polarsteps"), so it's the same size as the buttons beside it. A label on two lines sits close
// (15 Dec 2026, the user's report: "Print or download" and its row had too much leading): 1.25rem
// lines with 0.375rem above and below, so a one-line button is as tall as before (2rem inside).
// `iconStart`: the icon fixed at the button's left, the words centred in the room beside it. The
// button's first child is the icon, its second the words.
// On a phone the lettering is a size smaller (19 Dec 2026, the user's wishes: first the statistics
// panel's grid of buttons, then every one, "drop any 17 to 15 and any 15 to 13.5"): the size 17px
// becomes 15px, and every kind's lettering is drawn at 0.9 of it, 13.5px (15.3px on a wider screen;
// 21 Dec 2026, the user's wish: buttons in a row uniform, so the burgundy's too).
// `small`: 13px lettering on every screen, and `bigIcon` an icon at the start 1.5rem across,
// bigger than the words (the Strings panel's, 19 Dec 2026, the user's design and report: "icons
// too small, text too big").
export function mapActionClass({ quiet = false, danger = false, iconStart = false, small = false, bigIcon = false } = {}) {
  const layout = iconStart
    ? bigIcon
      ? 'grid-cols-[1.5rem_minmax(0,1fr)] gap-2 [&>svg]:size-6'
      : 'grid-cols-[1.25rem_minmax(0,1fr)] gap-1.5'
    : 'grid-flow-col justify-center gap-2 [grid-auto-columns:minmax(0,max-content)]';
  const size = small ? '[--btn-size:0.8125rem]' : '[--btn-size:1.0625rem] phone:[--btn-size:0.9375rem]';
  return `${layout} text-center [--btn-leading:1.25rem] [--btn-pad-x:1rem] [--btn-pad-y:0.375rem] ${size} ${danger ? 'btn-danger' : quiet ? 'btn-paper' : 'btn-poster'}`;
}
