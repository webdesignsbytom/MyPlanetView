// The site bar's name, a few ways to compare in the design lab (21 Dec 2026, the user's wish, once
// the bar was drawn as a ticket: "need to do something about the logo it doesnt fit. and it doesnt
// look great"); drawn by components/designLab/BarNameSample.jsx, styles/barNameLab.css. Each fits
// between the ticket's dashed lines (45px of room in the 60px bar) but the first, today's
export const BAR_NAME_LOOKS = Object.freeze([
  {
    id: 'now',
    name: 'The rubber stamp (now)',
    about: 'Today’s stamp: two frames, a star at either end and the name cut out of a gold band, tilted. It runs over the bar’s dashed lines.',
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
    name: 'Round seal and the name',
    about: 'A small round gold seal with a compass star, like the site’s round stamps, beside the name in gold capitals over “Travel map” in small ones.',
  },
  {
    id: 'caps',
    name: 'The name in capitals',
    about: 'Just the name in spaced gold capitals with a compass star before it, as the pages’ headings above their titles.',
  },
]);

/**
 * A compass star's path: four long points and four short ones between them, centred on (x, y),
 * the long ones `r` from the middle.
 */
export function compassStar(x, y, r) {
  const points = Array.from({ length: 16 }, (_, i) => {
    const reach = i % 4 === 0 ? r : i % 2 === 0 ? r * 0.5 : r * 0.16;
    const angle = ((-90 + i * 22.5) * Math.PI) / 180;
    return `${Math.round((x + reach * Math.cos(angle)) * 100) / 100} ${Math.round((y + reach * Math.sin(angle)) * 100) / 100}`;
  });
  return `M${points.join('L')}Z`;
}
