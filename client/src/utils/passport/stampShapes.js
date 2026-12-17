// The passport's landmark stamps (components/passport/LandmarkStamp.jsx): the seven shapes'
// drawing, in their own viewBox units. Each has an outer and an inner border, the photo's
// frame, the curve the landmark's name is set on (`name`, with its length and the largest
// type that fits) and the one for the date, and where the UNESCO mark goes.
import { OWN_NAME_DOT, ownNameWidth, scriptScale, stampTextWidth } from './stampScripts';

export const STAMP_GEOMETRY = {
  circle: {
    width: 200,
    height: 200,
    outer: { tag: 'circle', cx: 100, cy: 100, r: 95 },
    inner: { tag: 'circle', cx: 100, cy: 100, r: 85 },
    photo: { tag: 'circle', cx: 100, cy: 100, r: 44 },
    // Over the top from 170° to 10°, letters outwards; under the bottom from 140° to 40°
    name: { d: 'M35 111.5 A66 66 0 1 1 165 111.5', length: 230, max: 14 },
    date: { d: 'M41.8 148.9 A76 76 0 0 0 158.2 148.9', length: 133 },
    marks: [[100, 152]],
  },
  oval: {
    width: 240,
    height: 170,
    outer: { tag: 'ellipse', cx: 120, cy: 85, rx: 115, ry: 80 },
    inner: { tag: 'ellipse', cx: 120, cy: 85, rx: 105, ry: 70 },
    photo: { tag: 'ellipse', cx: 120, cy: 82, rx: 42, ry: 30 },
    name: { d: 'M33.3 94.4 A88 54 0 1 1 206.7 94.4', length: 255, max: 14 },
    date: { d: 'M39.7 120.6 A98 62 0 0 0 200.3 120.6', length: 157 },
    marks: [[120, 121]],
  },
  rectangle: {
    width: 220,
    height: 160,
    outer: { tag: 'rect', x: 3, y: 3, width: 214, height: 154, rx: 12 },
    inner: { tag: 'rect', x: 12, y: 12, width: 196, height: 136, rx: 6 },
    photo: { tag: 'rect', x: 70, y: 50, width: 80, height: 62, rx: 4 },
    name: { d: 'M26 44 Q110 22 194 44', length: 172, max: 15 },
    date: { d: 'M40 134 Q110 146 180 134', length: 143 },
    marks: [
      [44, 81],
      [176, 81],
    ],
  },
  // Pointing down, like a pennant: the name and date across its wide top
  triangle: {
    width: 220,
    height: 196,
    outer: { tag: 'polygon', points: '6,8 214,8 110,190' },
    inner: { tag: 'polygon', points: '18.5,15.3 201.5,15.3 110,175.4' },
    photo: { tag: 'circle', cx: 110, cy: 98, r: 30 },
    name: { d: 'M36 42 Q110 28 184 42', length: 150, max: 12 },
    date: { d: 'M50 60 L170 60', length: 120 },
    marks: [[110, 146]],
  },
  // Wider than tall, the photo a small diamond at the top, the name across its widest part
  // (17 Dec 2026, the user's wish, with the hexagon and octagon)
  // 240 wide, as the oval: every stamp is drawn the same width in the passport, so a wider
  // drawing comes out smaller
  diamond: {
    width: 240,
    height: 200,
    outer: { tag: 'polygon', points: '120,4 236,100 120,196 4,100' },
    inner: { tag: 'polygon', points: '120,17 220.3,100 120,183 19.7,100' },
    photo: { tag: 'polygon', points: '120,29 156,58 120,87 84,58' },
    name: { d: 'M40 110 Q120 102 200 110', length: 160, max: 14 },
    date: { d: 'M66 129 Q120 136 174 129', length: 108 },
    marks: [[120, 154]],
  },
  // Long, pointed at either end, a hexagon of a photo in the middle
  hexagon: {
    width: 240,
    height: 160,
    outer: { tag: 'polygon', points: '5,80 47,5 193,5 235,80 193,155 47,155' },
    inner: { tag: 'polygon', points: '16.5,80 52.9,15 187.1,15 223.5,80 187.1,145 52.9,145' },
    photo: { tag: 'polygon', points: '76,80 92,53 148,53 164,80 148,107 92,107' },
    name: { d: 'M50 44 Q120 28 190 44', length: 143, max: 15 },
    date: { d: 'M52 122 Q120 134 188 122', length: 137 },
    marks: [
      [46, 80],
      [194, 80],
    ],
  },
  // A regular octagon: the circle's curves, with an octagon of a photo
  octagon: {
    width: 200,
    height: 200,
    outer: { tag: 'polygon', points: '59.8,3 140.2,3 197,59.8 197,140.2 140.2,197 59.8,197 3,140.2 3,59.8' },
    inner: { tag: 'polygon', points: '63.9,13 136.1,13 187,63.9 187,136.1 136.1,187 63.9,187 13,136.1 13,63.9' },
    photo: { tag: 'polygon', points: '81.8,56 118.2,56 144,81.8 144,118.2 118.2,144 81.8,144 56,118.2 56,81.8' },
    name: { d: 'M35 111.5 A66 66 0 1 1 165 111.5', length: 230, max: 14 },
    date: { d: 'M41.8 148.9 A76 76 0 0 0 158.2 148.9', length: 133 },
    marks: [[100, 152]],
  },
};

// Gelasio semibold capitals, with the stamps' letter spacing, per em, with a little to spare
// (measured 0.78 over every place's name in Chromium, 4 Dec 2026; 0.74 in Poppins before)
const AVERAGE_CAP_WIDTH = 0.82;
const SMALLEST = 7.5;

/**
 * The name as it fits its curve: the type size, and the text (cut with an ellipsis when
 * even the smallest size can't hold it all).
 */
export function fitName(name, { length, max }) {
  const text = String(name).toUpperCase();
  const size = Math.min(max, length / (text.length * AVERAGE_CAP_WIDTH));
  if (size >= SMALLEST) return { text, size };
  const room = Math.floor(length / (SMALLEST * AVERAGE_CAP_WIDTH));
  return { text: `${text.slice(0, room - 1).trimEnd()}…`, size: SMALLEST };
}

// The date's line: its usual size, the smallest it may shrink to beside the country's own
// name, and Gelasio semibold's figures and capitals, per em, before the stamps' spacing
const DATE_SIZE = 11;
const DATE_SMALLEST = 7.5;
const DATE_SPACING = 0.06;
const DATE_LETTER = 0.76;

/**
 * The date's line along its curve (`length` long): the date, then the country's own name
 * (`own`, stampOwnName.js: "12 APR 2019 • 日本") at its script's scale (`ownScale`, ems of the
 * line's size), set smaller to fit, but never under DATE_SMALLEST: a name that long is left
 * off, so the date keeps its size. `{ size, own, ownScale }`, or null with neither.
 */
export function fitDateLine(date, own, length) {
  if (!own) return date ? { size: DATE_SIZE, own: null } : null;
  const options = { size: 1, spacing: DATE_SPACING, latin: () => DATE_LETTER };
  const width = (date ? stampTextWidth(`${date}${OWN_NAME_DOT}`, options) + DATE_SPACING : 0) + ownNameWidth(own.name, options);
  const size = Math.min(DATE_SIZE, length / width);
  if (size >= DATE_SMALLEST) return { size: +size.toFixed(2), own, ownScale: scriptScale(own.name) };
  return date ? { size: DATE_SIZE, own: null } : null;
}
