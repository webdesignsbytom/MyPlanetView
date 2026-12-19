// A month's rating as a look (components/countries/MonthStrip.jsx, a guide's key, the guides'
// index's key and the Travel Desk): best the site's burgundy, good a tile in the card's own
// colours, avoid a dashed edge (the utilities month-best, month-good and month-avoid in
// styles/index.css; 19 Dec 2026, the user's wish: no green). Never colour alone: every strip
// also says its ratings in words (a strip's labels, or MonthStripSummary beside a compact one),
// and avoid is crossed out. Pure.
export const MONTH_TONES = Object.freeze({
  best: 'month-best',
  good: 'month-good',
  avoid: 'month-avoid',
});

// The colours a strip drawn straight on a page's ground takes (a guide's regions): those of a
// card in the other colour, so its tiles show on the ground (cream tiles on light mode's cream
// paper, navy ones on dark mode's navy leather)
export const GROUND_MONTH_TONES = 'atlas-tokens-cream dark:atlas-tokens-navy';
