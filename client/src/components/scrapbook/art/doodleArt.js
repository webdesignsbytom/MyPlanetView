// The scrapbook page's drawings (15 Dec 2026, the user's wish: "some random art work", as in the
// photos of real scrapbooks they sent): pen doodles drawn on the card in its ink (a butterfly, a
// paper plane looping on a dotted trail, a hot air balloon, a compass, sprigs and leaves,
// sparkles) and stuck-on stickers in colour (a rose, a paper flower, a gold star, hearts, a
// paper clip). Each is a viewBox and its parts: `lines` stroked in the ink, `dashed` stroked in
// dots, `dots` small filled circles, `rings` stroked circles, and `shapes` filled and stroked in
// a tone (styles/scrapbook.css .art-<tone>). Drawn by Doodle.jsx; never a colour here.

// A leaf from (x, y), `len` long at `angle` degrees, `width` across at its widest
function leaf(x, y, angle, len, width = len * 0.42) {
  const a = (angle * Math.PI) / 180;
  const tipX = x + Math.cos(a) * len;
  const tipY = y + Math.sin(a) * len;
  const midX = x + Math.cos(a) * len * 0.5;
  const midY = y + Math.sin(a) * len * 0.5;
  const nx = -Math.sin(a) * width;
  const ny = Math.cos(a) * width;
  const r = (n) => Math.round(n * 10) / 10;
  return `M${r(x)} ${r(y)} Q${r(midX + nx)} ${r(midY + ny)} ${r(tipX)} ${r(tipY)} Q${r(midX - nx)} ${r(midY - ny)} ${r(x)} ${r(y)} Z`;
}

// A four-pointed sparkle at (cx, cy), `r` from its middle to a point
const sparkle = (cx, cy, r) => `M${cx} ${cy - r} Q${cx} ${cy} ${cx + r} ${cy} Q${cx} ${cy} ${cx} ${cy + r} Q${cx} ${cy} ${cx - r} ${cy} Q${cx} ${cy} ${cx} ${cy - r} Z`;

// A five-pointed star at (cx, cy)
function star(cx, cy, outer, inner) {
  const points = [];
  for (let i = 0; i < 10; i += 1) {
    const r = i % 2 ? inner : outer;
    const a = (Math.PI / 5) * i - Math.PI / 2;
    points.push(`${Math.round((cx + Math.cos(a) * r) * 10) / 10} ${Math.round((cy + Math.sin(a) * r) * 10) / 10}`);
  }
  return `M${points.join(' L')} Z`;
}

// The sun's rays, long and short in turn
function rays(cx, cy, from, long, short, count) {
  const parts = [];
  for (let i = 0; i < count; i += 1) {
    const a = ((Math.PI * 2) / count) * i;
    const to = i % 2 ? short : long;
    const r = (n) => Math.round(n * 10) / 10;
    parts.push(`M${r(cx + Math.cos(a) * from)} ${r(cy + Math.sin(a) * from)} L${r(cx + Math.cos(a) * to)} ${r(cy + Math.sin(a) * to)}`);
  }
  return parts;
}

// A paper flower's petals round (cx, cy)
function petals(cx, cy, count, len, width, turn = 0) {
  return Array.from({ length: count }, (_, i) => leaf(cx, cy, turn + (360 / count) * i, len, width));
}

const HEART = 'M50 84 C24 64 8 48 10 30 C12 14 30 8 42 18 C46 22 48 26 50 30 C52 26 54 22 58 18 C70 8 88 14 90 30 C92 48 76 64 50 84 Z';

export const DOODLES = Object.freeze({
  butterfly: {
    box: '0 0 120 100',
    lines: [
      'M58 40 C50 22 34 8 18 10 C6 12 4 26 12 36 C20 46 40 50 58 46',
      'M58 49 C44 52 28 62 28 76 C28 88 42 90 50 80 C56 72 58 60 58 52',
      'M62 40 C70 22 86 8 102 10 C114 12 116 26 108 36 C100 46 80 50 62 46',
      'M62 49 C76 52 92 62 92 76 C92 88 78 90 70 80 C64 72 62 60 62 52',
      'M60 34 C57 46 57 62 60 78 C63 62 63 46 60 34 Z',
      'M59 28 C56 18 50 12 43 10',
      'M61 28 C64 18 70 12 77 10',
      'M50 37 C40 31 29 25 20 23',
      'M70 37 C80 31 91 25 100 23',
      'M51 57 C44 63 39 70 37 78',
      'M69 57 C76 63 81 70 83 78',
    ],
    dots: [
      [60, 30, 3.4],
      [43, 10, 1.8],
      [77, 10, 1.8],
      [24, 31, 2.2],
      [96, 31, 2.2],
    ],
  },
  plane: {
    box: '0 0 200 100',
    lines: ['M150 40 L194 16 L174 70 L162 55 Z', 'M162 55 L194 16', 'M162 55 L158 69 L169 62'],
    dashed: ['M6 90 C40 94 70 82 74 63 C78 44 55 38 51 52 C47 67 74 77 104 71 C126 66 140 56 150 48'],
  },
  balloon: {
    box: '0 0 90 122',
    lines: [
      'M45 6 C22 6 8 22 8 42 C8 60 26 70 34 84 L56 84 C64 70 82 60 82 42 C82 22 68 6 45 6 Z',
      'M45 6 C32 20 28 52 36 84',
      'M45 6 C58 20 62 52 54 84',
      'M45 6 L45 84',
      'M11 54 C30 62 60 62 79 54',
      'M36 84 L38 99',
      'M54 84 L52 99',
      'M36 99 L54 99 L52 115 L38 115 Z',
      'M37 107 L53 107',
    ],
  },
  compass: {
    box: '0 0 100 100',
    rings: [
      [50, 50, 30],
      [50, 50, 35],
    ],
    lines: [
      'M50 4 L57 43 L96 50 L57 57 L50 96 L43 57 L4 50 L43 43 Z',
      'M50 4 L50 96',
      'M4 50 L96 50',
      'M50 50 L66 34',
      'M50 50 L66 66',
      'M50 50 L34 66',
      'M50 50 L34 34',
    ],
    dots: [[50, 50, 3]],
  },
  sprig: {
    box: '0 0 64 132',
    lines: [
      'M32 130 C32 102 29 72 32 22',
      leaf(31, 112, 205, 22, 7),
      leaf(31, 98, -25, 22, 7),
      leaf(30, 84, 210, 18, 6),
      leaf(31, 70, -30, 18, 6),
      leaf(32, 20, -90, 12, 4),
      leaf(31, 32, -120, 13, 4),
      leaf(32, 32, -60, 13, 4),
      leaf(31, 45, -125, 13, 4),
      leaf(32, 45, -55, 13, 4),
      leaf(31, 57, -130, 12, 4),
      leaf(32, 57, -50, 12, 4),
    ],
  },
  branch: {
    box: '0 0 160 72',
    lines: [
      'M6 64 C50 52 100 32 154 10',
      leaf(26, 58, -110, 20, 7),
      leaf(30, 56, 40, 20, 7),
      leaf(54, 49, -115, 22, 8),
      leaf(58, 47, 30, 22, 8),
      leaf(84, 39, -120, 22, 8),
      leaf(88, 37, 25, 22, 8),
      leaf(114, 27, -125, 20, 7),
      leaf(118, 25, 15, 20, 7),
      leaf(146, 13, -20, 14, 5),
    ],
  },
  sparkles: {
    box: '0 0 100 100',
    lines: [sparkle(32, 34, 22), sparkle(74, 66, 14), sparkle(76, 24, 8)],
    dots: [
      [18, 76, 2.4],
      [54, 50, 2],
      [88, 44, 1.8],
    ],
  },
  heart: {
    box: '0 0 100 92',
    lines: [HEART, 'M46 80 C22 61 7 46 9 29'],
  },
  sun: {
    box: '0 0 100 100',
    rings: [[50, 50, 16]],
    lines: [...rays(50, 50, 23, 40, 32, 16), 'M43 46 Q45 44 47 46', 'M53 46 Q55 44 57 46', 'M43 56 Q50 61 57 56'],
  },
  camera: {
    box: '0 0 100 80',
    lines: [
      'M14 24 H34 L40 14 H60 L66 24 H86 C90 24 92 26 92 30 V66 C92 70 90 72 86 72 H14 C10 72 8 70 8 66 V30 C8 26 10 24 14 24 Z',
      'M72 32 H82 V38 H72 Z',
      'M16 18 H26',
    ],
    rings: [
      [50, 48, 16],
      [50, 48, 8],
    ],
  },
  mountains: {
    box: '0 0 140 82',
    lines: [
      'M4 78 L46 22 L66 48 L84 30 L136 78',
      'M36 35 L46 22 L56 35 L51 32 L46 37 L41 32 Z',
      'M78 37 L84 30 L91 39 L87 37 L84 40 L81 37',
      'M18 22 Q22 18 26 22 Q30 18 34 22',
      'M30 10 Q33 7 36 10 Q39 7 42 10',
    ],
    rings: [[112, 22, 9]],
  },
  swoosh: {
    box: '0 0 300 30',
    lines: ['M4 20 C70 8 150 6 230 12 C260 14 282 18 296 10', 'M34 26 C110 17 190 17 268 22'],
  },
  arrow: {
    box: '0 0 130 80',
    lines: ['M6 14 C30 6 52 20 46 36 C40 52 18 44 26 32 C36 18 66 30 82 48 C92 60 102 66 118 68', 'M103 58 L119 68 L101 75'],
  },
  // Stickers and things stuck on, in colour
  // A garden rose seen from above: leaves, five outer petals, a cupped middle and its curled bud
  rose: {
    box: '0 0 120 112',
    shapes: [
      { d: leaf(40, 80, 150, 36, 13), tone: 'leaf' },
      { d: leaf(80, 82, 30, 34, 12), tone: 'leaf' },
      ...[-90, -18, 54, 126, 198].map((angle) => {
        const a = (angle * Math.PI) / 180;
        const cx = Math.round((60 + Math.cos(a) * 19) * 10) / 10;
        const cy = Math.round((54 + Math.sin(a) * 19) * 10) / 10;
        return { d: `M${cx - 21} ${cy} a21 21 0 1 0 42 0 a21 21 0 1 0 -42 0 Z`, tone: 'petal' };
      }),
      { d: 'M60 34 C76 34 84 44 82 56 C80 68 70 74 60 74 C48 74 38 68 38 56 C38 44 46 34 60 34 Z', tone: 'petal-mid' },
      { d: 'M40 60 C46 74 74 76 80 60 C72 66 48 66 40 60 Z', tone: 'petal' },
    ],
    accents: [
      { d: 'M28 44 C30 36 36 30 44 28', tone: 'petal-edge' },
      { d: 'M92 64 C90 72 84 78 76 80', tone: 'petal-edge' },
      { d: 'M74 22 C80 24 86 28 88 34', tone: 'petal-edge' },
      { d: 'M60 44 C68 44 72 50 68 55 C64 60 54 58 54 52 C54 48 58 46 61 48', tone: 'petal-deep' },
      { d: 'M40 80 L22 92', tone: 'leaf-deep' },
      { d: 'M80 82 L98 92', tone: 'leaf-deep' },
    ],
  },
  flower: {
    box: '0 0 100 100',
    shapes: [
      ...petals(50, 50, 10, 44, 13, 8).map((d) => ({ d, tone: 'flower-back' })),
      ...petals(50, 50, 8, 34, 11, 0).map((d) => ({ d, tone: 'flower' })),
      { d: 'M38 50 a12 12 0 1 0 24 0 a12 12 0 1 0 -24 0 Z', tone: 'flower-heart' },
    ],
    accents: [
      { d: 'M46 46 L47 47 M53 45 L54 46 M50 53 L51 54 M44 53 L45 54 M56 52 L57 53', tone: 'flower-dots' },
    ],
  },
  star: {
    box: '0 0 100 100',
    shapes: [{ d: star(50, 52, 44, 19), tone: 'gold' }],
    accents: [{ d: 'M36 34 L44 22', tone: 'shine' }],
  },
  hearts: {
    box: '0 0 100 100',
    shapes: [
      { d: 'M30 52 C17 42 9 34 10 24 C11 16 20 12 26 17 C28 19 29 21 30 23 C31 21 32 19 34 17 C40 12 49 16 50 24 C51 34 43 42 30 52 Z', tone: 'heart' },
      { d: 'M70 88 C60 80 54 74 55 67 C56 61 62 58 67 62 C68 63 69 65 70 66 C71 65 72 63 73 62 C78 58 84 61 85 67 C86 74 80 80 70 88 Z', tone: 'heart-light' },
    ],
    accents: [
      { d: 'M17 22 L20 19', tone: 'shine' },
      { d: 'M60 65 L62 63', tone: 'shine' },
    ],
  },
  clip: {
    box: '0 0 36 100',
    accents: [{ d: 'M12 88 V20 C12 8 28 8 28 20 V76 C28 86 18 86 18 76 V28', tone: 'metal' }],
  },
});

/** Every drawing's name. */
export const DOODLE_NAMES = Object.freeze(Object.keys(DOODLES));
