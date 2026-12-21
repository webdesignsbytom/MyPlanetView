// The round rubber stamps' drawing (components/common/RoundStamp.jsx: the passport office's and
// Vs mode's). Pure.

// Drawn on a 240 × 240 grid round its centre
export const STAMP_CENTRE = 120;

const rad = (deg) => (deg * Math.PI) / 180;
const round = (n) => Math.round(n * 10) / 10;

/** A five-pointed star's path, `r` its points' reach, round (x, y). */
export const star = (x, y, r) =>
  `M${Array.from({ length: 10 }, (_, i) => {
    const reach = i % 2 ? r * 0.42 : r;
    const deg = -90 + i * 36;
    return `${round(x + reach * Math.cos(rad(deg)))} ${round(y + reach * Math.sin(rad(deg)))}`;
  }).join('L')}Z`;

/**
 * A compass star's path: four long points and four short ones between them, centred on (x, y), the
 * long ones `r` from the middle (the site bar's seal, components/site/SiteName.jsx; the design
 * lab's bar names).
 */
export function compassStar(x, y, r) {
  const points = Array.from({ length: 16 }, (_, i) => {
    const reach = i % 4 === 0 ? r : i % 2 === 0 ? r * 0.5 : r * 0.16;
    const angle = ((-90 + i * 22.5) * Math.PI) / 180;
    return `${Math.round((x + reach * Math.cos(angle)) * 100) / 100} ${Math.round((y + reach * Math.sin(angle)) * 100) / 100}`;
  });
  return `M${points.join('L')}Z`;
}
