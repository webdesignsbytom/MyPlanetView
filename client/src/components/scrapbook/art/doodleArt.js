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

// A flower's petals standing off a middle `from` across (a daisy's, round its middle ring)
function ringPetals(cx, cy, count, from, len, width, turn = 0) {
  return Array.from({ length: count }, (_, i) => {
    const a = ((turn + (360 / count) * i) * Math.PI) / 180;
    return leaf(cx + Math.cos(a) * from, cy + Math.sin(a) * from, turn + (360 / count) * i, len, width);
  });
}

// One band of a rainbow round (cx, cy), from `outer` to `inner`
const arcBand = (cx, cy, outer, inner) => `M${cx - outer} ${cy} A${outer} ${outer} 0 0 1 ${cx + outer} ${cy} L${cx + inner} ${cy} A${inner} ${inner} 0 0 0 ${cx - inner} ${cy} Z`;

// A small puff of cloud at (cx, cy), `s` times its size
function puff(cx, cy, s) {
  const r = (n) => Math.round(n * 10) / 10;
  return `M${r(cx - 14 * s)} ${r(cy + 6 * s)} C${r(cx - 21 * s)} ${r(cy + 6 * s)} ${r(cx - 20 * s)} ${r(cy - 4 * s)} ${r(cx - 12 * s)} ${r(cy - 3 * s)} C${r(cx - 10 * s)} ${r(cy - 12 * s)} ${r(cx + 4 * s)} ${r(cy - 13 * s)} ${r(cx + 6 * s)} ${r(cy - 4 * s)} C${r(cx + 14 * s)} ${r(cy - 7 * s)} ${r(cx + 21 * s)} ${r(cy + 2 * s)} ${r(cx + 14 * s)} ${r(cy + 6 * s)} Z`;
}

// A sun's burst of `count` points round (cx, cy)
function burst(cx, cy, outer, inner, count) {
  const points = [];
  for (let i = 0; i < count * 2; i += 1) {
    const r = i % 2 ? inner : outer;
    const a = (Math.PI / count) * i - Math.PI / 2;
    points.push(`${Math.round((cx + Math.cos(a) * r) * 10) / 10} ${Math.round((cy + Math.sin(a) * r) * 10) / 10}`);
  }
  return `M${points.join(' L')} Z`;
}

// A round at (cx, cy)
const round = (cx, cy, r) => `M${cx - r} ${cy} a${r} ${r} 0 1 0 ${r * 2} 0 a${r} ${r} 0 1 0 ${-r * 2} 0 Z`;

const HEART = 'M50 84 C24 64 8 48 10 30 C12 14 30 8 42 18 C46 22 48 26 50 30 C52 26 54 22 58 18 C70 8 88 14 90 30 C92 48 76 64 50 84 Z';
const CRESCENT = 'M60 12 C36 14 20 36 24 60 C28 82 50 94 72 88 C56 84 44 70 42 54 C40 36 48 20 60 12 Z';
const CLOUD = 'M26 60 C12 60 8 46 18 40 C14 26 32 18 42 26 C48 10 74 8 82 24 C94 18 110 28 104 42 C116 46 114 60 100 60 Z';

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

  // The little things round a page's edges (25 Dec 2026, the user's wish: "all the pages need more
  // of this fluff ... you can make new things"; PageFluff.jsx). Pen doodles first.
  moon: {
    box: '0 0 100 100',
    lines: [CRESCENT, sparkle(78, 30, 9)],
    dots: [
      [86, 58, 2.2],
      [66, 74, 1.6],
    ],
  },
  cloud: {
    box: '0 0 120 76',
    lines: [CLOUD, 'M30 70 H58', 'M66 70 H80'],
  },
  birds: {
    box: '0 0 120 64',
    lines: ['M6 34 Q16 22 26 33 Q36 22 46 34', 'M56 16 Q63 7 70 15 Q77 7 84 16', 'M80 46 Q86 39 92 45 Q98 39 104 46'],
  },
  waves: {
    box: '0 0 130 54',
    lines: ['M4 14 Q16 4 28 14 T52 14 T76 14 T100 14 T124 14', 'M14 30 Q26 20 38 30 T62 30 T86 30 T110 30', 'M28 46 Q40 36 52 46 T76 46 T100 46'],
  },
  swirl: {
    box: '0 0 130 60',
    lines: ['M6 46 C24 48 32 16 52 16 C68 16 68 40 54 40 C42 40 44 20 62 18 C84 16 92 46 124 30'],
    dots: [
      [16, 30, 1.8],
      [110, 14, 2],
    ],
  },
  globe: {
    box: '0 0 100 100',
    rings: [[50, 46, 34]],
    lines: ['M50 12 C32 24 32 68 50 80', 'M50 12 C68 24 68 68 50 80', 'M16 46 H84', 'M22 28 Q50 36 78 28', 'M22 64 Q50 56 78 64', 'M50 80 V90', 'M34 94 H66'],
  },
  daisy: {
    box: '0 0 100 100',
    lines: [...ringPetals(50, 44, 8, 9, 26, 8, 22.5), 'M50 53 C51 68 49 84 46 98', leaf(48, 84, -140, 15, 5)],
    rings: [[50, 44, 8]],
  },
  route: {
    box: '0 0 150 64',
    dashed: ['M6 54 C28 22 56 60 84 34 C98 22 110 24 122 30'],
    lines: ['M124 16 L138 30 M138 16 L124 30'],
    dots: [[6, 54, 2.6]],
  },
  ticket: {
    box: '0 0 124 64',
    lines: ['M8 8 H116 V24 A8 8 0 0 0 116 40 V56 H8 V40 A8 8 0 0 0 8 24 Z', 'M22 24 H66', 'M22 34 H58', 'M22 44 H46'],
    dashed: ['M88 12 V52'],
  },
  stars: {
    box: '0 0 100 100',
    lines: [star(32, 32, 20, 8.5), star(72, 58, 13, 5.5), star(36, 78, 8, 3.4)],
    dots: [
      [80, 22, 2],
      [60, 88, 1.6],
      [12, 60, 1.8],
    ],
  },
  sailboat: {
    box: '0 0 100 92',
    lines: ['M14 64 H86 L74 80 H26 Z', 'M50 64 V10', 'M50 12 L82 56 H50', 'M48 20 L24 56 H48', 'M50 10 L60 14 L50 18', 'M8 88 Q20 82 32 88 T56 88 T80 88 T104 88'],
  },
  pin: {
    box: '0 0 70 100',
    lines: ['M35 94 C20 70 8 56 8 38 C8 20 20 8 35 8 C50 8 62 20 62 38 C62 56 50 70 35 94 Z'],
    rings: [[35, 37, 11]],
  },
  envelope: {
    box: '0 0 110 76',
    lines: ['M8 10 H102 V68 H8 Z', 'M8 10 L55 44 L102 10', 'M8 68 L42 36', 'M102 68 L68 36'],
  },
  umbrella: {
    box: '0 0 100 100',
    lines: [
      'M8 46 C14 20 36 8 54 8 C72 8 90 20 96 46 Q85 38 74 46 Q63 38 52 46 Q41 38 30 46 Q19 38 8 46 Z',
      'M54 8 C46 20 42 32 41 42',
      'M54 8 C62 20 66 32 63 42',
      'M52 46 L46 94',
      'M18 94 Q48 86 84 94',
    ],
  },
  shell: {
    box: '0 0 100 92',
    lines: [
      'M50 82 L22 70 C8 56 6 34 20 20 C34 6 66 6 80 20 C94 34 92 56 78 70 Z',
      'M50 80 L24 26',
      'M50 80 L38 14',
      'M50 80 L50 10',
      'M50 80 L62 14',
      'M50 80 L76 26',
      'M40 82 H60 L56 90 H44 Z',
    ],
  },
  key: {
    box: '0 0 120 50',
    rings: [
      [20, 25, 13],
      [20, 25, 5],
    ],
    lines: ['M33 25 H108', 'M92 25 V38 H100 V25', 'M80 25 V34 H86 V25'],
  },
  // And stickers, cut out with a white edge
  sunny: {
    box: '0 0 100 100',
    shapes: [
      { d: burst(50, 50, 46, 33, 12), tone: 'gold' },
      { d: round(50, 50, 24), tone: 'sun-middle' },
    ],
    accents: [
      { d: 'M40 54 Q50 62 60 54', tone: 'sun-face' },
      { d: 'M41 44 L41 45 M59 44 L59 45', tone: 'sun-face' },
    ],
  },
  lemon: {
    box: '0 0 100 80',
    shapes: [
      { d: 'M14 44 C10 40 12 36 16 34 C22 20 38 12 54 12 C70 12 82 20 86 32 C92 34 94 40 90 44 C88 58 74 70 54 70 C36 70 20 62 16 52 C12 50 12 46 14 44 Z', tone: 'lemon' },
      { d: leaf(70, 14, -35, 24, 8), tone: 'leaf-cut' },
    ],
    accents: [{ d: 'M30 32 C34 26 40 22 46 21', tone: 'shine' }],
  },
  cherries: {
    box: '0 0 100 100',
    shapes: [
      { d: 'M32 60 C36 40 50 24 64 14', tone: 'stem' },
      { d: 'M68 64 C66 44 64 28 64 14', tone: 'stem' },
      { d: round(32, 74, 16), tone: 'heart' },
      { d: round(68, 78, 16), tone: 'heart' },
      { d: leaf(64, 14, 10, 28, 9), tone: 'leaf-cut' },
    ],
    accents: [
      { d: 'M24 68 L27 64', tone: 'shine' },
      { d: 'M60 72 L63 68', tone: 'shine' },
    ],
  },
  crescent: {
    box: '0 0 100 100',
    shapes: [{ d: CRESCENT, tone: 'gold' }],
    accents: [{ d: 'M42 24 C35 32 32 42 33 52', tone: 'shine' }],
  },
  puff: {
    box: '0 0 120 76',
    shapes: [{ d: CLOUD, tone: 'cloud' }],
    accents: [{ d: 'M24 52 C18 50 18 42 24 40', tone: 'cloud-line' }],
  },
  bow: {
    box: '0 0 120 84',
    shapes: [
      { d: 'M56 44 L40 78 L50 74 L56 80 L61 46 Z', tone: 'bow' },
      { d: 'M64 44 L80 78 L70 74 L64 80 L59 46 Z', tone: 'bow' },
      { d: 'M58 40 C44 22 18 12 12 26 C6 40 22 56 58 44 Z', tone: 'bow' },
      { d: 'M62 40 C76 22 102 12 108 26 C114 40 98 56 62 44 Z', tone: 'bow' },
      { d: 'M52 36 C52 32 68 32 68 36 V48 C68 52 52 52 52 48 Z', tone: 'bow-knot' },
    ],
    accents: [
      { d: 'M20 30 C30 30 44 36 52 40', tone: 'bow-fold' },
      { d: 'M100 30 C90 30 76 36 68 40', tone: 'bow-fold' },
    ],
  },
  rainbow: {
    box: '0 0 120 72',
    shapes: [
      { d: arcBand(60, 60, 52, 12), tone: 'rainbow-base' },
      { d: arcBand(60, 60, 52, 42), tone: 'rainbow-blush' },
      { d: arcBand(60, 60, 42, 32), tone: 'rainbow-mustard' },
      { d: arcBand(60, 60, 32, 22), tone: 'rainbow-mint' },
      { d: arcBand(60, 60, 22, 12), tone: 'rainbow-sky' },
      { d: puff(14, 60, 0.75), tone: 'cloud' },
      { d: puff(106, 60, 0.75), tone: 'cloud' },
    ],
  },
  leafy: {
    box: '0 0 100 90',
    shapes: [
      { d: leaf(48, 84, -150, 50, 16), tone: 'leaf-cut' },
      { d: leaf(52, 84, -40, 46, 15), tone: 'leaf-cut-light' },
      { d: leaf(50, 84, -110, 70, 22), tone: 'leaf-cut' },
    ],
    accents: [
      { d: 'M48 84 L14 64', tone: 'leaf-deep' },
      { d: 'M52 84 L80 61', tone: 'leaf-deep' },
      { d: 'M50 84 L30 28', tone: 'leaf-deep' },
    ],
  },
});

/** Every drawing's name. */
export const DOODLE_NAMES = Object.freeze(Object.keys(DOODLES));
