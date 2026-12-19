// The medals (19 Dec 2026, the user's report: "these medals are terrible lets get rid of them or
// improve them"): one drawing of a real medal, used wherever the site shows one. A country
// collection's medals in the badges and goals panel, a medal's own card, a place completed in the
// celebration, Vs mode's medals, and the medal's share card all show this SVG: the site as a
// picture (components/common/Medal.jsx), the share card drawn on its canvas from the same picture
// (loadMedalPicture). Its colours are brandColours.js' MEDAL_ART, fixed as the canvas needs.
//
// The medal: a disc of polished metal with a raised rim, a ring of beads, a laurel wreath and a
// compass star struck in relief, lit from the top left; with `ribbon`, hung from a ring on a
// striped ribbon in the site's navy, gold and burgundy, its two straps making a V.
import { MEDAL_ART } from '@/utils/constants/brandColours';

export const MEDAL_TIERS = Object.freeze(['bronze', 'silver', 'gold']);

// The drawing's room in its own units: the medal on its ribbon, or the disc alone
const WIDE = 240;
const TALL = 334;
const RIBBON_BOX = [0, 0, WIDE, TALL];
const DISC_BOX = [12, 107, 228, 228];
// The disc: its middle and radius
const CX = 120;
const CY = 215;
const R = 100;

/** The drawing's shape, width over height (the ribbon's or the disc's). */
export function medalAspect({ ribbon = true } = {}) {
  const box = ribbon ? RIBBON_BOX : DISC_BOX;
  return box[2] / box[3];
}

const round = (n) => Math.round(n * 100) / 100;

function at(radius, degrees, cx = CX, cy = CY) {
  const a = (degrees * Math.PI) / 180;
  return [round(cx + radius * Math.cos(a)), round(cy + radius * Math.sin(a))];
}

// One branch of the laurel wreath, along an arc of `radius` from `from` to `to` degrees (0 is
// to the right, 90 straight down): its stem and its leaves in pairs, one each side, pointing the
// way it grows and smaller towards its tip, which ends in a leaf of its own.
// A laurel leaf from its stalk at (x, y), `length` long, pointing `angle` degrees: almond shaped,
// pointed at both ends
function leaf(x, y, length, angle) {
  const half = round(length / 2);
  const width = round(length * 0.27);
  return `<path d='M0 0Q${half} ${-width} ${round(length)} 0Q${half} ${width} 0 0Z' transform='translate(${round(x)} ${round(y)}) rotate(${angle})'/>`;
}

function branch(from, to, radius) {
  const growing = to > from ? 1 : -1;
  const pairs = 7;
  const shapes = [];
  const [sx, sy] = at(radius, from);
  const [ex, ey] = at(radius, to);
  shapes.push(`<path fill='none' stroke-width='2.4' stroke-linecap='round' d='M${sx} ${sy}A${radius} ${radius} 0 0 ${growing > 0 ? 1 : 0} ${ex} ${ey}'/>`);
  for (let i = 0; i < pairs; i++) {
    const degrees = from + ((to - from) * (i + 0.4)) / pairs;
    const a = (degrees * Math.PI) / 180;
    // The way the stem grows here, and outward from the disc's middle
    const along = [-Math.sin(a) * growing, Math.cos(a) * growing];
    const out = [Math.cos(a), Math.sin(a)];
    const [px, py] = at(radius, degrees);
    const length = 8.4 * (1 - i * 0.045);
    for (const side of [1, -1]) {
      // Each leaf tilted 32° off the stem, outward or inward
      const tilt = 0.62 * side;
      const dx = along[0] + out[0] * tilt;
      const dy = along[1] + out[1] * tilt;
      const norm = Math.hypot(dx, dy);
      const ux = dx / norm;
      const uy = dy / norm;
      const angle = round((Math.atan2(uy, ux) * 180) / Math.PI);
      shapes.push(leaf(px, py, length * 2, angle));
    }
  }
  const tipA = (to * Math.PI) / 180;
  const tip = [-Math.sin(tipA) * growing, Math.cos(tipA) * growing];
  const tipAngle = round((Math.atan2(tip[1], tip[0]) * 180) / Math.PI);
  shapes.push(leaf(ex, ey, 13, tipAngle));
  return shapes.join('');
}

// The compass star in the middle: four long points and four short ones between them, each cut
// in two facets, the one towards the light bright and the other dark, as a struck star is.
function compassStar(metal) {
  const inner = 7.5;
  const facets = [];
  for (const [length, offset] of [
    [21, 45],
    [37, 0],
  ]) {
    for (let k = 0; k < 4; k++) {
      const degrees = offset + k * 90 - 90;
      const [tx, ty] = at(length, degrees);
      const [lx, ly] = at(inner, degrees - 45);
      const [rx, ry] = at(inner, degrees + 45);
      // The facet facing the light (from the top left, 225°) is the bright one: the left facet
      // faces 90° anticlockwise of its point
      const leftLit = Math.cos(((degrees - 90 - 225) * Math.PI) / 180) > 0;
      facets.push(`<path fill='${leftLit ? metal.light : metal.dark}' d='M${CX} ${CY}L${tx} ${ty}L${lx} ${ly}Z'/>`);
      facets.push(`<path fill='${leftLit ? metal.dark : metal.light}' d='M${CX} ${CY}L${tx} ${ty}L${rx} ${ry}Z'/>`);
      facets.push(`<path fill='none' stroke='${metal.deep}' stroke-opacity='.55' stroke-width='.7' stroke-linejoin='round' d='M${lx} ${ly}L${tx} ${ty}L${rx} ${ry}'/>`);
    }
  }
  facets.push(`<circle cx='${CX}' cy='${CY}' r='3.4' fill='${metal.shine}' stroke='${metal.deep}' stroke-opacity='.5' stroke-width='.7'/>`);
  return facets.join('');
}

// The ribbon: two straps from the top, crossing behind the ring, each striped navy, gold,
// burgundy, gold and navy, darker towards the disc; the back one in the shadow of the front one.
function ribbonArt() {
  const { edge, stripe, middle, shade } = MEDAL_ART.ribbon;
  const stops = [
    [0, edge],
    [0.17, edge],
    [0.17, stripe],
    [0.24, stripe],
    [0.24, middle],
    [0.76, middle],
    [0.76, stripe],
    [0.83, stripe],
    [0.83, edge],
    [1, edge],
  ]
    .map(([offset, colour]) => `<stop offset='${offset}' stop-color='${colour}'/>`)
    .join('');
  // Each strap's stripes run along it: the gradient goes straight across it, edge to edge
  const left = 'M26 0H88L152 132H90Z';
  const right = 'M214 0H152L88 132H150Z';
  return (
    `<linearGradient id='sl' gradientUnits='userSpaceOnUse' x1='26' y1='0' x2='76.2' y2='-24.34'>${stops}</linearGradient>` +
    `<linearGradient id='sr' gradientUnits='userSpaceOnUse' x1='214' y1='0' x2='163.8' y2='-24.34'>${stops}</linearGradient>` +
    `<linearGradient id='sd' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='${shade}' stop-opacity='0'/><stop offset='1' stop-color='${shade}' stop-opacity='.42'/></linearGradient>` +
    `<path d='${right}' fill='url(#sr)'/><path d='${right}' fill='url(#sd)'/><path d='${right}' fill='${shade}' fill-opacity='.14'/>` +
    `<path d='${left}' transform='translate(3 1)' fill='${shade}' fill-opacity='.25' filter='url(#soft)'/>` +
    `<path d='${left}' fill='url(#sl)'/><path d='${left}' fill='url(#sd)'/>`
  );
}

/**
 * The medal in `tier`'s metal (bronze, silver or gold; gold for anything else) as SVG markup,
 * with its ribbon (`ribbon`, the default) or the disc alone. Fixed colours, no text, nothing
 * fetched: it draws the same as a picture on any page and on a canvas.
 */
export function medalSvg(tier, { ribbon = true } = {}) {
  const metal = MEDAL_ART[tier] || MEDAL_ART.gold;
  const box = ribbon ? RIBBON_BOX : DISC_BOX;
  const [bx, by] = at(96, 198);
  const [ex, ey] = at(96, 252);
  const [gx, gy] = at(96, 22);
  const [hx, hy] = at(96, 58);
  const wreath = branch(99, 232, 57) + branch(81, -52, 57);
  const beads = (2 * Math.PI * 76.5) / 64;
  return (
    `<svg xmlns='http://www.w3.org/2000/svg' viewBox='${box.join(' ')}' width='${box[2] * 3}' height='${box[3] * 3}'>` +
    `<defs>` +
    `<filter id='soft' x='-20%' y='-20%' width='140%' height='140%'><feGaussianBlur stdDeviation='3.5'/></filter>` +
    `<linearGradient id='rim' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='${metal.light}'/><stop offset='.45' stop-color='${metal.mid}'/><stop offset='.8' stop-color='${metal.dark}'/><stop offset='1' stop-color='${metal.deep}'/></linearGradient>` +
    `<linearGradient id='bevel' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='${metal.deep}'/><stop offset='.5' stop-color='${metal.dark}'/><stop offset='1' stop-color='${metal.light}'/></linearGradient>` +
    `<radialGradient id='field' cx='.38' cy='.32' r='.8'><stop offset='0' stop-color='${metal.light}'/><stop offset='.55' stop-color='${metal.mid}'/><stop offset='1' stop-color='${metal.dark}'/></radialGradient>` +
    `<radialGradient id='glow' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='${metal.shine}' stop-opacity='.55'/><stop offset='1' stop-color='${metal.shine}' stop-opacity='0'/></radialGradient>` +
    `<clipPath id='disc'><circle cx='${CX}' cy='${CY}' r='${R}'/></clipPath>` +
    `<g id='wreath'>${wreath}</g>` +
    `</defs>` +
    (ribbon
      ? ribbonArt() +
        // The ring the disc hangs from, its lower half behind the disc
        `<ellipse cx='${CX}' cy='108' rx='9.5' ry='11' fill='none' stroke='${metal.deep}' stroke-width='6.5'/>` +
        `<ellipse cx='${CX}' cy='108' rx='9.5' ry='11' fill='none' stroke='url(#rim)' stroke-width='4'/>`
      : '') +
    // The disc's shadow, then its rim, the rim's inner slope and the field inside it
    `<circle cx='${CX + 3}' cy='${CY + 5}' r='${R}' fill='${MEDAL_ART.ribbon.shade}' fill-opacity='.3' filter='url(#soft)'/>` +
    `<circle cx='${CX}' cy='${CY}' r='${R}' fill='url(#rim)'/>` +
    `<circle cx='${CX}' cy='${CY}' r='${R - 0.8}' fill='none' stroke='${metal.deep}' stroke-width='1.6'/>` +
    `<circle cx='${CX}' cy='${CY}' r='88' fill='url(#bevel)'/>` +
    `<circle cx='${CX}' cy='${CY}' r='83' fill='url(#field)'/>` +
    // The ring of beads, raised: each with its shadow below right and its glint above left
    `<circle cx='${CX + 0.7}' cy='${CY + 0.7}' r='76.5' fill='none' stroke='${metal.deep}' stroke-opacity='.6' stroke-width='3.4' stroke-linecap='round' stroke-dasharray='0 ${round(beads)}'/>` +
    `<circle cx='${CX}' cy='${CY}' r='76.5' fill='none' stroke='${metal.light}' stroke-width='3' stroke-linecap='round' stroke-dasharray='0 ${round(beads)}'/>` +
    // The wreath struck in relief: its shadow, its lit edge, then the wreath itself
    `<use href='#wreath' transform='translate(1 1.1)' fill='${metal.deep}' stroke='${metal.deep}' fill-opacity='.55' stroke-opacity='.55'/>` +
    `<use href='#wreath' transform='translate(-.8 -.9)' fill='${metal.shine}' stroke='${metal.shine}' fill-opacity='.8' stroke-opacity='.8'/>` +
    `<use href='#wreath' fill='${metal.mid}' stroke='${metal.mid}'/>` +
    compassStar(metal) +
    // The shine: a soft glow on the top left, a bright glint along the rim and a fainter one
    // where the light comes back round at the bottom right
    `<g clip-path='url(#disc)'><ellipse cx='88' cy='170' rx='74' ry='58' transform='rotate(-30 88 170)' fill='url(#glow)'/></g>` +
    `<path d='M${bx} ${by}A96 96 0 0 1 ${ex} ${ey}' fill='none' stroke='${metal.shine}' stroke-opacity='.85' stroke-width='3.2' stroke-linecap='round'/>` +
    `<path d='M${gx} ${gy}A96 96 0 0 1 ${hx} ${hy}' fill='none' stroke='${metal.shine}' stroke-opacity='.3' stroke-width='2.4' stroke-linecap='round'/>` +
    `</svg>`
  );
}

const urls = new Map();

/** The medal as a picture's address (a data URL), each kind made once. */
export function medalUrl(tier, { ribbon = true } = {}) {
  const key = `${tier}:${ribbon}`;
  if (!urls.has(key)) urls.set(key, `data:image/svg+xml;charset=utf-8,${encodeURIComponent(medalSvg(tier, { ribbon }))}`);
  return urls.get(key);
}

/**
 * The medal on its ribbon, decoded, for a canvas to draw (the share card) -> the picture, or
 * null where it can't be made (no Image, or it wouldn't decode).
 */
export async function loadMedalPicture(tier) {
  if (typeof Image !== 'function') return null;
  const picture = new Image();
  picture.src = medalUrl(tier);
  if (typeof picture.decode !== 'function') return null;
  try {
    await picture.decode();
    return picture;
  } catch {
    return null;
  }
}
