// A map panel's button look (a compact btn-poster), the same in every map style: `quiet` for
// secondary actions (parchment), `danger` for removing things (btn-danger). MapActionButton
// uses it, and so does a link that should look like one (Settings' "Bring trips from
// Polarsteps"), so it's the same size as the buttons beside it. A label on two lines sits close
// (15 Dec 2026, the user's report: "Print or download" and its row had too much leading): 1.25rem
// lines with 0.375rem above and below, so a one-line button is as tall as before (2rem inside).
export function mapActionClass({ quiet = false, danger = false } = {}) {
  return `grid-flow-col justify-center gap-2 text-center [grid-auto-columns:minmax(0,max-content)] [--btn-leading:1.25rem] [--btn-pad-x:1rem] [--btn-pad-y:0.375rem] [--btn-size:1.0625rem] ${
    danger ? 'btn-danger' : quiet ? 'btn-paper' : 'btn-poster'
  }`;
}
