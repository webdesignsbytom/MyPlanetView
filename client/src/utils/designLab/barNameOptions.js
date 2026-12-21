// The site bar's name, a few ways to compare in the design lab (21 Dec 2026, the user's wish, once
// the bar was drawn as a ticket: "need to do something about the logo it doesnt fit. and it doesnt
// look great"); drawn by components/designLab/BarNameSample.jsx, styles/barNameLab.css. Each fits
// between the ticket's dashed lines (45px of room in the 60px bar) but the first, the stamp the bar
// had. The user picked the fourth the same day: the bar's own now (components/site/SiteName.jsx)
export const BAR_NAME_LOOKS = Object.freeze([
  {
    id: 'stamp',
    name: 'The rubber stamp (before)',
    about: 'The stamp the bar had: two frames, a star at either end and the name cut out of a gold band, tilted. It runs over the bar’s dashed lines.',
  },
  {
    id: 'fitted',
    name: 'The stamp, fitted',
    about: 'The same stamp with one frame instead of two, level and smaller, so it sits inside the dashed lines; the name a little bigger in its band.',
  },
  {
    id: 'label',
    name: 'Gold label',
    about: 'The stamp’s middle alone: the name in navy capitals on a gold label, a gold star either side. No frame, as the ticket’s lines frame it.',
  },
  {
    id: 'seal',
    name: 'Round seal and the name (now)',
    about: 'A small round gold seal with a compass star, like the site’s round stamps, beside the name in gold capitals over “Travel map” in small ones.',
  },
  {
    id: 'caps',
    name: 'The name in capitals',
    about: 'Just the name in spaced gold capitals with a compass star before it, as the pages’ headings above their titles.',
  },
]);
