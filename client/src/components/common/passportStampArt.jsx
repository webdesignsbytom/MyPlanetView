// The passport stamps the empty map panels (PanelEmptyState) and the map's loading screen
// (StampLoading) draw (the account page's backdrop went on 3 Dec 2026, with the atlas look): rubber-stamp outlines
// from passports, every one a country's (19 Nov 2026, the user's wish: no stamp for nowhere).
// Each is a shape (SHAPES) with its words; nine are laid out on one tile for the backdrops,
// and the loading screen presses those and many more, every one a different place.
// Each carries its country's code and, where it isn't the English one, the country's own name
// in its own script (`own`: [language, name], LOCAL_NAMES' first, or its first word where the
// whole is too long for a stamp: the UAE's الإمارات; 16 Dec 2026, the user's wish: "JAPAN • 日本"
// as Japan's real stamps have it). Written here, not read from the own names' list, as the
// loading screen is in the site's first code; a test compares them (stampOwnName.js). Where
// the own name shares the country's line, the country is its short name (KOREA, not REPUBLIC
// OF KOREA), so both stay readable.
import React from 'react';
// Utils
import { OWN_NAME_DOT, notLatin, ownNameWidth, ownSpacing, scriptScale, stampCapitals, stampTextWidth } from '@/utils/passport/stampScripts';
import { PLANE_ICON } from '@/utils/data/svgIcons';
// The worn print
import { WornPart } from '@/components/common/WornInk';
import { wornHash, wornSeed } from '@/utils/passport/wornInk';

// The tile the stamps repeat on (user units = CSS pixels)
export const TILE_W = 880;
export const TILE_H = 600;

// The two inks: cream and deep red on the poster's red, faint, so the page's paperwork reads
// over them (the user's wish, 16 Nov 2026: "a background of outlines of stamps")
export const INK = {
  cream: { line: 'stroke-poster-cream', text: 'fill-poster-cream', fade: 'opacity-30' },
  deep: { line: 'stroke-poster-red-deep', text: 'fill-poster-red-deep', fade: 'opacity-50' },
  // Green and orange, for the map's loading screen (a stamp's `loadingInk`; 18 and 19 Nov
  // 2026, the user's wish)
  green: { line: 'stroke-poster-green', text: 'fill-poster-green', fade: 'opacity-50' },
  orange: { line: 'stroke-poster-orange', text: 'fill-poster-orange', fade: 'opacity-50' },
  // Yellow, which shows on the navy (the home page's top; 24 Dec 2026, the user's wish)
  yellow: { line: 'stroke-poster-gold-bright', text: 'fill-poster-gold-bright', fade: 'opacity-50' },
};

// The little planes on the stamps: the site's plane icon (utils/data/svgIcons.js PLANE_ICON, its
// nose to the right), about 15 units across, centred where it's put (24 Dec 2026, the user's word:
// the hand-drawn one "look like sharks not planes")
const PLANE_SCALE = 0.026;
const plane = (ink, transform) => (
  <g transform={`${transform} scale(${PLANE_SCALE}) translate(-288 -256)`} className={ink.text} data-stamp-plane=''>
    {PLANE_ICON.paths.map((d) => (
      <path key={d} d={d} />
    ))}
  </g>
);
const STAR = '0,-9 2.6,-3 9,-2.8 4,1.6 5.6,8 0,4.4 -5.6,8 -4,1.6 -9,-2.8 -2.6,-3';
const ANCHOR = 'M0-7V7M-6 1C-6 6 6 6 6 1M-3.5-3.5H3.5';

// A rosette's scalloped edge: 24 bumps round a 62-unit circle (the Sydney stamp)
const SCALLOP = (() => {
  const bumps = 24;
  const r = 62;
  const at = (radius, turn) => `${(radius * Math.cos(turn * 2 * Math.PI)).toFixed(1)} ${(radius * Math.sin(turn * 2 * Math.PI)).toFixed(1)}`;
  let d = `M${at(r, 0)}`;
  for (let i = 0; i < bumps; i++) d += `Q${at(r + 14, (i + 0.5) / bumps)} ${at(r, (i + 1) / bumps)}`;
  return `${d}Z`;
})();

// The travel face's advance per character, in ems (measured in Chromium, 19 Nov 2026); other
// capitals are about 0.64 and figures 0.72
const ADVANCE = { ' ': 0.28, '.': 0.36, "'": 0.26, I: 0.47, L: 0.45, S: 0.47, M: 0.83, W: 0.85, 1: 0.59 };

const travelEms = (ch) => ADVANCE[ch] ?? (ch >= '0' && ch <= '9' ? 0.72 : 0.64);
const widthOf = (text, size, spacing) => stampTextWidth(text, { size, spacing, latin: travelEms });

// A word's size and spacing, set smaller when it would run wider than `max` (a long name on a
// stamp made for a short one). With `own`, the country's own name after it, after a dot, at its
// script's scale (`ownSize`, `ownSpacing`): on a line too long, the words give way first, down
// to WORDS_GIVE_WAY of their size, so the own name keeps its size where it can
const WORDS_GIVE_WAY = 0.6;
const round = (value) => +value.toFixed(2);

function fitted(word, size, spacing, max, own = null) {
  const wordWidth = word ? widthOf(word, size, spacing) : 0;
  if (!own) {
    if (!max || wordWidth <= max) return { size, spacing };
    const shrink = max / wordWidth;
    return { size: round(size * shrink), spacing: round(spacing * shrink) };
  }
  const spaced = ownSpacing(own.name, spacing);
  const ownWidth = ownNameWidth(own.name, { size, spacing: spaced, latin: travelEms });
  const rest = word ? wordWidth + widthOf(OWN_NAME_DOT, size, spacing) + 2 * spacing : 0;
  const sized = (words, ownShrink) => ({
    size: round(size * words),
    spacing: round(spacing * words),
    ownSize: round(size * scriptScale(own.name) * ownShrink),
    ownSpacing: round(spaced * ownShrink),
  });
  if (!max || rest + ownWidth <= max) return sized(1, 1);
  const words = rest ? (max - ownWidth) / rest : 0;
  if (rest && words >= WORDS_GIVE_WAY) return sized(words, 1);
  const shrink = max / (rest * WORDS_GIVE_WAY + ownWidth);
  return sized(WORDS_GIVE_WAY * shrink, shrink);
}

// The stamp's own name, `{ lang, name }` in capitals (ΕΛΛΑΔΑ), or null
const ownOf = (s) => (s.own ? { lang: s.own[0], name: stampCapitals(s.own[1], s.own[0]) } : null);

// A word on a stamp, in the travel face, centred on x, never wider than `max`; with `own`, the
// country's own name after it ("JAPAN • 日本"), or alone with no word. The own name is tagged
// with its language, so the device draws it in the right type, in bold where that type draws
// it (the travel face has only Latin), and never letter-spaced where its letters join (Arabic).
// `keep` ('place' or 'date') marks a place's name or a date, data-stamp-keep: a stamp printed
// worn never loses a bit of those (24 Dec 2026, the user's word: "with the damaged/worn effect,
// never effect the name of the places or the dates on the stamps")
const label = (ink, { y, size, spacing = 1, x = 0, max, keep }, word, own = null) => {
  const fit = fitted(word, size, spacing, max, own);
  return (
    <text x={x} y={y} fontSize={fit.size} letterSpacing={fit.spacing} textAnchor='middle' className={`font-travel ${ink.text}`} data-stamp-keep={keep}>
      {word}
      {own ? (
        <>
          {word ? OWN_NAME_DOT : null}
          <tspan
            lang={own.lang}
            fontSize={fit.ownSize}
            letterSpacing={fit.ownSpacing}
            fontWeight={notLatin(own.name) ? 'bold' : undefined}
            data-own-name=''
          >
            {own.name}
          </tspan>
        </>
      ) : null}
    </text>
  );
};

const lines = (ink) => `fill-none ${ink.line}`;

// A stamp's `word` names a place when it's an airport's own name (INCHEON AIRPORT), not the
// plain INTERNATIONAL AIRPORT or a word such as ARRIVAL: then it's kept whole when worn
const placeWord = (word) => (word && / AIRPORT$/.test(word) && word !== 'INTERNATIONAL AIRPORT' ? 'place' : undefined);

// Each shape's two borders, marked data-stamp-border ('outer', 'inner'), are a little thicker than
// they were: the outer 5.5 (4; the rosette's scallops 3.5) and the inner 2.5 (1.5) (24 Dec 2026, the
// user's wish: "the country/city stamps with both borders a little thicker", tried on the stamps
// page, then "i like the thicker borders you can make it the standard").
// The shapes, each drawn round 0,0 from its ink, its words (`s`: country, place, date and
// a word such as ARRIVAL, as the shape uses them), `arc`, the id of the ring path a
// curved word follows, and `own`, the country's own name: after the country where its line
// has room, else on a line of its own
const SHAPES = {
  // A double oval with planes either side (Tokyo)
  oval: (c, s, arc, own) => (
    <>
      <ellipse rx={120} ry={62} strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <ellipse rx={110} ry={53} strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      {label(c, { y: -26, size: 11, spacing: 3, max: own ? 160 : 140, keep: 'place' }, s.country, own)}
      {label(c, { y: 6, size: 34, spacing: 6, max: 150, keep: 'place' }, s.place)}
      <line x1={-70} x2={70} y1={14} y2={14} strokeWidth={1.5} className={lines(c)} />
      {label(c, { y: 28, size: 9, spacing: 2, max: 160, keep: placeWord(s.word) }, s.word ?? 'INTERNATIONAL AIRPORT')}
      {label(c, { y: 46, size: 16, spacing: 3, max: 132, keep: 'date' }, s.date)}
      {plane(c, 'translate(-88 -2) rotate(-20)')}
      {plane(c, 'translate(88 -2) rotate(20)')}
    </>
  ),
  // A double ring, the country curved round its top, and a star (Casablanca), or the
  // country's own name in the star's place
  ring: (c, s, arc, own) => {
    const curved = fitted(s.country, 12, 2, 160);
    return (
      <>
        <circle r={70} strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
        <circle r={61} strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
        <text fontSize={curved.size} letterSpacing={curved.spacing} className={`font-travel ${c.text}`} data-stamp-keep='place'>
          <textPath href={`#${arc}`} startOffset='50%' textAnchor='middle'>
            {s.country}
          </textPath>
        </text>
        {own ? label(c, { y: -11, size: 11, spacing: 1, max: 76, keep: 'place' }, '', own) : <polygon points={STAR} transform='translate(0 -18)' className={c.text} />}
        <line x1={-44} x2={44} y1={-4} y2={-4} strokeWidth={1.5} className={lines(c)} />
        {label(c, { y: 14, size: 18, spacing: 2, max: 96, keep: placeWord(s.word) }, s.word ?? 'ARRIVAL')}
        <line x1={-44} x2={44} y1={22} y2={22} strokeWidth={1.5} className={lines(c)} />
        {label(c, { y: 38, size: 10, spacing: 2, max: 88, keep: 'place' }, s.place)}
      </>
    );
  },
  // An elongated hexagon (Rome)
  hexagon: (c, s, arc, own) => (
    <>
      <polygon points='-120,0 -96,-58 96,-58 120,0 96,58 -96,58' strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <polygon points='-110,0 -90,-49 90,-49 110,0 90,49 -90,49' strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      {label(c, { y: -30, size: 9, spacing: 2, max: own ? 184 : 176, keep: 'place' }, s.country, own)}
      {label(c, { y: -10, size: 14, spacing: 3, max: 176, keep: placeWord(s.word) }, s.word ?? 'ARRIVAL')}
      {label(c, { y: 8, size: 12, spacing: 2, max: 176, keep: 'date' }, s.date)}
      {label(c, { y: 36, size: 28, spacing: 6, max: 130, keep: 'place' }, s.place)}
      {plane(c, 'translate(-78 14) rotate(-30)')}
      {plane(c, 'translate(78 14) rotate(30)')}
    </>
  ),
  // A rounded square with a dashed date box (Singapore); `lines` are the two small lines. The
  // place is the country: its own name goes over it, the place a little smaller and lower
  square: (c, s, arc, own) => (
    <>
      <rect x={-95} y={-85} width={190} height={170} rx={16} strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <rect x={-86} y={-76} width={172} height={152} rx={10} strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      {own ? label(c, { y: -60, size: 10, spacing: 2, max: 150, keep: 'place' }, '', own) : null}
      {label(c, own ? { y: -41, size: 18, spacing: 3, max: 160, keep: 'place' } : { y: -46, size: 20, spacing: 3, max: 160, keep: 'place' }, s.place)}
      <rect x={-62} y={-34} width={124} height={30} strokeWidth={1.5} strokeDasharray='4 3' className={lines(c)} />
      {label(c, { y: -13, size: 16, spacing: 2, max: 120, keep: 'date' }, s.date)}
      {label(c, { y: 18, size: 13, spacing: 4, max: 160, keep: placeWord(s.word) }, s.word ?? 'ARRIVAL')}
      {label(c, { x: -24, y: 42, size: 9, spacing: 1, max: 100, keep: s.lines ? 'place' : undefined }, s.lines?.[0] ?? 'INTERNATIONAL')}
      {label(c, { x: -24, y: 56, size: 9, spacing: 1, max: 100, keep: s.lines ? 'place' : undefined }, s.lines?.[1] ?? 'AIRPORT')}
      <circle cx={50} cy={48} r={14} strokeWidth={1.5} className={lines(c)} />
      {plane(c, 'translate(50 48)')}
    </>
  ),
  // A double rectangle (Ulaanbaatar)
  rectangle: (c, s, arc, own) => (
    <>
      <rect x={-140} y={-70} width={280} height={140} rx={6} strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <rect x={-130} y={-60} width={260} height={120} rx={3} strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      {label(c, { y: -38, size: 10, spacing: 2, max: 240, keep: 'place' }, s.country, own)}
      {label(c, { y: -12, size: 22, spacing: 3, max: 240, keep: 'date' }, s.date)}
      {label(c, { y: 22, size: 32, spacing: 4, max: 240, keep: 'place' }, s.place)}
      {label(c, { y: 44, size: 12, spacing: 6, max: 240, keep: placeWord(s.word) }, s.word ?? 'IMMIGRATION')}
    </>
  ),
  // A double octagon with an anchor, for a port (Kotor)
  octagon: (c, s, arc, own) => (
    <>
      <polygon points='-33,-80 33,-80 80,-33 80,33 33,80 -33,80 -80,33 -80,-33' strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <polygon points='-29,-70 29,-70 70,-29 70,29 29,70 -29,70 -70,29 -70,-29' strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      {label(c, { y: -4, size: 24, spacing: 3, max: 132, keep: 'place' }, s.place)}
      {label(c, { y: 24, size: 20, spacing: 4, max: 120, keep: 'place' }, s.country)}
      {own ? label(c, { y: 50, size: 12, spacing: 2, max: 90, keep: 'place' }, '', own) : null}
      <path d={ANCHOR} transform='translate(0 -42)' strokeWidth={2} className={lines(c)} />
    </>
  ),
  // A wide oval with anchors either side, for a port (San Francisco)
  anchors: (c, s, arc, own) => (
    <>
      <ellipse rx={130} ry={58} strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <ellipse rx={120} ry={49} strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      {label(c, { y: -24, size: 13, spacing: 3, max: 150, keep: placeWord(s.word) }, s.word ?? 'ARRIVAL')}
      {label(c, { y: -4, size: 15, spacing: 2, max: 150, keep: 'date' }, s.date)}
      {label(c, { y: 22, size: 20, spacing: 2, max: 176, keep: 'place' }, s.place)}
      {label(c, { y: 38, size: 8, spacing: 2, max: own ? 150 : 160, keep: 'place' }, s.country, own)}
      <path d={ANCHOR} transform='translate(-92 0)' strokeWidth={2} className={lines(c)} />
      <path d={ANCHOR} transform='translate(92 0)' strokeWidth={2} className={lines(c)} />
    </>
  ),
  // A double triangle with a star at its peak (Cairo; 19 Nov 2026, the user's wish)
  triangle: (c, s, arc, own) => (
    <>
      <polygon points='0,-92 106,76 -106,76' strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <polygon points='0,-75 89.7,67 -89.7,67' strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      <polygon points={STAR} transform='translate(0 -44) scale(0.8)' className={c.text} />
      {label(c, { y: -14, size: 11, spacing: 2, max: 62, keep: placeWord(s.word) }, s.word ?? 'ARRIVAL')}
      {label(c, { y: 20, size: 22, spacing: 2, max: 96, keep: 'place' }, s.place)}
      <line x1={-56} x2={56} y1={28} y2={28} strokeWidth={1.5} className={lines(c)} />
      {label(c, { y: 46, size: 12, spacing: 2, max: own ? 140 : 128, keep: 'place' }, s.country, own)}
      {label(c, { y: 60, size: 10, spacing: 1.5, max: 140, keep: 'date' }, s.date)}
    </>
  ),
  // A scalloped rosette with a star (Sydney), or the country's own name in the star's place
  rosette: (c, s, arc, own) => (
    <>
      <path d={SCALLOP} strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <circle r={56} strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      {own ? label(c, { y: -33, size: 9, spacing: 1, max: 72, keep: 'place' }, '', own) : <polygon points={STAR} transform='translate(0 -40) scale(0.75)' className={c.text} />}
      {label(c, { y: -18, size: 11, spacing: 3, max: 96, keep: 'place' }, s.country)}
      {label(c, { y: 8, size: 22, spacing: 3, max: 92, keep: 'place' }, s.place)}
      <line x1={-40} x2={40} y1={16} y2={16} strokeWidth={1.5} className={lines(c)} />
      {label(c, { y: 32, size: 11, spacing: 1.5, max: 88, keep: 'date' }, s.date)}
    </>
  ),
  // A double diamond with a star at its top
  diamond: (c, s, arc, own) => (
    <>
      <polygon points='0,-92 124,0 0,92 -124,0' strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <polygon points='0,-81 109,0 0,81 -109,0' strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      <polygon points={STAR} transform='translate(0 -50) scale(0.6)' className={c.text} />
      {label(c, { y: -22, size: 11, spacing: 2, max: 116, keep: 'place' }, s.country)}
      {label(c, { y: 10, size: 24, spacing: 3, max: 164, keep: 'place' }, s.place)}
      {label(c, { y: 34, size: 12, spacing: 2, max: 104, keep: 'date' }, s.date)}
      {own ? label(c, { y: 52, size: 10, spacing: 1, max: 58, keep: 'place' }, '', own) : null}
    </>
  ),
  // A double ring with a swallowtail banner across it, the place on the banner
  band: (c, s, arc, own) => (
    <>
      <path d='M-69.7-18A72 72 0 0 1 69.7-18M69.7 18A72 72 0 0 1-69.7 18' strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <path d='M-60.4-18A63 63 0 0 1 60.4-18M60.4 18A63 63 0 0 1-60.4 18' strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      <polygon points='-114,-18 114,-18 102,0 114,18 -114,18 -102,0' strokeWidth={3} className={lines(c)} />
      {label(c, { y: -40, size: 9, spacing: 2, max: 76, keep: placeWord(s.word) }, s.word ?? 'ARRIVAL')}
      {label(c, { y: -26, size: 12, spacing: 1.5, max: 98, keep: 'date' }, s.date)}
      {label(c, { y: 9, size: 22, spacing: 3, max: 184, keep: 'place' }, s.place)}
      {label(c, { y: 40, size: 12, spacing: 2, max: 92, keep: 'place' }, s.country)}
      {own ? label(c, { y: 54, size: 9, spacing: 1, max: 56, keep: 'place' }, '', own) : null}
    </>
  ),
  // A long double pill with a star at each end
  pill: (c, s, arc, own) => (
    <>
      <rect x={-140} y={-46} width={280} height={92} rx={46} strokeWidth={5.5} className={lines(c)} data-stamp-border='outer' />
      <rect x={-131} y={-37} width={262} height={74} rx={37} strokeWidth={2.5} className={lines(c)} data-stamp-border='inner' />
      {label(c, { y: -14, size: 12, spacing: 4, max: own ? 196 : 190, keep: 'place' }, s.country, own)}
      {label(c, { y: 11, size: 22, spacing: 3, max: 186, keep: 'place' }, s.place)}
      {label(c, { x: -44, y: 28, size: 9, spacing: 2, max: 70, keep: placeWord(s.word) }, s.word ?? 'ARRIVAL')}
      {label(c, { x: 44, y: 28, size: 9, spacing: 1.5, max: 76, keep: 'date' }, s.date)}
      <polygon points={STAR} transform='translate(-112 -2) scale(0.7)' className={c.text} />
      <polygon points={STAR} transform='translate(112 -2) scale(0.7)' className={c.text} />
    </>
  ),
};

// The stamps laid out on one 880×600 tile (the backdrops): where each sits, its turn and ink,
// its shape and words. The map's loading screen presses these too.
export const PASSPORT_STAMPS = [
  { x: 150, y: 112, rotate: -8, ink: 'cream', shape: 'oval', country: 'JAPAN', place: 'TOKYO', code: 'JP', own: ['ja', '日本'], date: '29.11.2021' },
  // It was an "IMMIGRATION / ARRIVAL / CUSTOMS" ring, for no country (19 Nov 2026, the user's wish)
  { x: 420, y: 128, rotate: 8, ink: 'deep', shape: 'ring', country: 'KINGDOM OF MOROCCO', place: 'CASABLANCA', code: 'MA', own: ['ar', 'المغرب'] },
  { x: 700, y: 110, rotate: 10, ink: 'cream', shape: 'hexagon', country: 'REPUBBLICA ITALIANA', date: '25.10.2018', place: 'ROME', code: 'IT' },
  { x: 142, y: 334, rotate: 5, ink: 'deep', shape: 'square', place: 'SINGAPORE', code: 'SG', own: ['ms', 'Singapura'], date: '19.07.2021', word: 'DEPARTURE' },
  // New York and Venice until 19 Nov 2026 (the user's wish: one stamp for Italy, one for the USA)
  { x: 452, y: 332, rotate: -4, ink: 'cream', shape: 'rectangle', country: 'MONGOLIA', date: '31 MAY 2019', place: 'ULAANBAATAR', code: 'MN', own: ['mn', 'Монгол Улс'] },
  { x: 752, y: 330, rotate: 8, ink: 'deep', shape: 'octagon', place: 'KOTOR', code: 'ME', own: ['sr-Latn-ME', 'Crna Gora'], country: 'MONTENEGRO' },
  // Green on the map's loading screen
  {
    x: 262,
    y: 512,
    rotate: -12,
    ink: 'cream',
    loadingInk: 'green',
    shape: 'anchors',
    date: '16.12.2016',
    place: 'SAN FRANCISCO',
    code: 'US',
    country: 'UNITED STATES OF AMERICA',
  },
  // It was a little plane stamp, for no country (19 Nov 2026, the user's wish: a triangle)
  { x: 566, y: 508, rotate: -6, ink: 'deep', shape: 'triangle', place: 'CAIRO', code: 'EG', own: ['ar', 'مصر'], country: 'EGYPT', date: '12.03.2019' },
  { x: 770, y: 520, rotate: -10, ink: 'cream', shape: 'rosette', country: 'AUSTRALIA', place: 'SYDNEY', code: 'AU', date: '09.02.2023' },
];

// Every stamp the map's loading screen presses: the tile's nine and these, each a different
// country (19 Nov 2026, the user's wish: no stamp again and again, no country twice)
const STAMP_LIST = [
  ...PASSPORT_STAMPS,
  { shape: 'oval', ink: 'deep', country: 'KOREA', place: 'SEOUL', code: 'KR', own: ['ko', '대한민국'], word: 'INCHEON AIRPORT', date: '14.04.2019' },
  { shape: 'oval', ink: 'cream', country: 'THAILAND', place: 'BANGKOK', code: 'TH', own: ['th', 'ประเทศไทย'], word: 'SUVARNABHUMI AIRPORT', date: '03.01.2020' },
  { shape: 'oval', ink: 'deep', country: 'INDIA', place: 'DELHI', code: 'IN', own: ['hi', 'भारत'], word: 'INDIRA GANDHI AIRPORT', date: '22.02.2018' },
  { shape: 'oval', ink: 'cream', country: 'BRAZIL', place: 'SAO PAULO', code: 'BR', own: ['pt', 'Brasil'], word: 'GUARULHOS AIRPORT', date: '11.06.2014' },
  { shape: 'oval', ink: 'deep', country: 'TURKEY', place: 'ISTANBUL', code: 'TR', own: ['tr', 'Türkiye'], word: 'ISTANBUL AIRPORT', date: '30.08.2022' },
  { shape: 'oval', ink: 'cream', country: 'CHINA', place: 'BEIJING', code: 'CN', own: ['zh-Hans', '中国'], word: 'CAPITAL AIRPORT', date: '05.10.2019' },
  { shape: 'oval', ink: 'deep', country: 'PHILIPPINES', place: 'MANILA', code: 'PH', own: ['fil', 'Pilipinas'], word: 'NINOY AQUINO AIRPORT', date: '17.03.2024' },

  { shape: 'ring', ink: 'cream', country: 'REPUBLIC OF KENYA', place: 'NAIROBI', code: 'KE' },
  { shape: 'ring', ink: 'deep', country: 'KINGDOM OF SWEDEN', place: 'STOCKHOLM', code: 'SE', own: ['sv', 'Sverige'], word: 'ENTRY' },
  { shape: 'ring', ink: 'cream', country: 'REPUBLIC OF CHILE', place: 'SANTIAGO', code: 'CL' },
  { shape: 'ring', ink: 'deep', country: 'JORDAN', place: 'AMMAN', code: 'JO', own: ['ar', 'الأردن'], word: 'VISA' },
  { shape: 'ring', ink: 'cream', country: 'REPUBLIC OF GHANA', place: 'ACCRA', code: 'GH' },
  { shape: 'ring', ink: 'deep', country: 'NEPAL', place: 'KATHMANDU', code: 'NP', own: ['ne', 'नेपाल'], word: 'ENTRY' },
  { shape: 'ring', ink: 'cream', country: 'REPUBLICA DE CUBA', place: 'LA HABANA', code: 'CU', word: 'ENTRADA' },

  { shape: 'hexagon', ink: 'deep', country: 'REPUBLIQUE FRANCAISE', date: '07.07.2017', place: 'PARIS', code: 'FR' },
  { shape: 'hexagon', ink: 'cream', country: 'BUNDESREPUBLIK DEUTSCHLAND', word: 'EINREISE', date: '21.09.2019', place: 'BERLIN', code: 'DE' },
  { shape: 'hexagon', ink: 'deep', country: 'KINGDOM OF SPAIN', date: '02.05.2016', place: 'MADRID', code: 'ES', own: ['es', 'España'] },
  { shape: 'hexagon', ink: 'cream', country: 'HELLENIC REPUBLIC', date: '19.06.2023', place: 'ATHENS', code: 'GR', own: ['el', 'Ελλάδα'] },
  { shape: 'hexagon', ink: 'deep', country: 'NETHERLANDS', word: 'AANKOMST', date: '28.04.2015', place: 'AMSTERDAM', code: 'NL', own: ['nl', 'Nederland'] },
  { shape: 'hexagon', ink: 'cream', country: 'REPUBLICA DEL PERU', word: 'ENTRADA', date: '12.11.2017', place: 'LIMA', code: 'PE' },

  { shape: 'square', ink: 'cream', place: 'MALDIVES', code: 'MV', own: ['dv', 'ދިވެހިރާއްޖެ'], date: '08.12.2022', lines: ['VELANA', 'AIRPORT'] },
  { shape: 'square', ink: 'deep', place: 'ICELAND', code: 'IS', own: ['is', 'Ísland'], date: '26.01.2020', word: 'ENTRY', lines: ['KEFLAVIK', 'AIRPORT'] },
  { shape: 'square', ink: 'cream', place: 'QATAR', code: 'QA', own: ['ar', 'قطر'], date: '14.02.2023', word: 'DEPARTURE', lines: ['HAMAD', 'AIRPORT'] },
  { shape: 'square', ink: 'deep', place: 'FIJI', code: 'FJ', own: ['fj', 'Viti'], date: '04.08.2018', lines: ['NADI', 'AIRPORT'] },
  { shape: 'square', ink: 'cream', place: 'JAMAICA', code: 'JM', date: '23.03.2016', lines: ['MONTEGO BAY', 'AIRPORT'] },
  { shape: 'square', ink: 'deep', place: 'MAURITIUS', code: 'MU', own: ['mfe', 'Moris'], date: '10.10.2021', word: 'DEPARTURE' },

  { shape: 'rectangle', ink: 'deep', country: 'UNITED KINGDOM', date: '12 AUG 2017', place: 'LONDON', code: 'GB', word: 'LEAVE TO ENTER' },
  { shape: 'rectangle', ink: 'cream', country: 'CANADA', date: '04 JUL 2022', place: 'TORONTO', code: 'CA', word: 'ADMITTED' },
  { shape: 'rectangle', ink: 'deep', country: 'REPUBLICA ARGENTINA', date: '18 MAR 2016', place: 'BUENOS AIRES', code: 'AR', word: 'MIGRACIONES' },
  { shape: 'rectangle', ink: 'cream', country: 'SOUTH AFRICA', date: '09 OCT 2018', place: 'CAPE TOWN', code: 'ZA', own: ['af', 'Suid-Afrika'], word: 'ADMITTED' },
  { shape: 'rectangle', ink: 'deep', country: 'REPUBLIC OF INDONESIA', date: '27 JUN 2023', place: 'DENPASAR', code: 'ID' },
  { shape: 'rectangle', ink: 'cream', country: 'NEW ZEALAND', date: '15 JAN 2024', place: 'AUCKLAND', code: 'NZ', own: ['mi', 'Aotearoa'], word: 'ARRIVED' },
  { shape: 'rectangle', ink: 'deep', country: 'IRELAND', date: '01 SEP 2015', place: 'DUBLIN', code: 'IE', own: ['ga', 'Éire'] },

  { shape: 'octagon', ink: 'cream', place: 'LISBON', code: 'PT', country: 'PORTUGAL' },
  { shape: 'octagon', ink: 'deep', place: 'VALLETTA', code: 'MT', country: 'MALTA' },
  { shape: 'octagon', ink: 'cream', place: 'BERGEN', code: 'NO', own: ['nb', 'Norge'], country: 'NORWAY' },
  { shape: 'octagon', ink: 'deep', place: 'COPENHAGEN', code: 'DK', own: ['da', 'Danmark'], country: 'DENMARK' },
  { shape: 'octagon', ink: 'cream', place: 'ZANZIBAR', code: 'TZ', country: 'TANZANIA' },
  { shape: 'octagon', ink: 'deep', place: 'TALLINN', code: 'EE', own: ['et', 'Eesti'], country: 'ESTONIA' },
  { shape: 'octagon', ink: 'cream', place: 'CARTAGENA', code: 'CO', country: 'COLOMBIA' },

  { shape: 'anchors', ink: 'deep', date: '21.04.2019', place: 'HALONG BAY', code: 'VN', own: ['vi', 'Việt Nam'], country: 'VIETNAM' },
  { shape: 'anchors', ink: 'cream', word: 'ENTRADA', date: '06.01.2017', place: 'MONTEVIDEO', code: 'UY', country: 'URUGUAY' },
  { shape: 'anchors', ink: 'deep', date: '13.07.2021', place: 'HELSINKI', code: 'FI', own: ['fi', 'Suomi'], country: 'FINLAND' },
  { shape: 'anchors', ink: 'cream', date: '29.02.2020', place: 'PORT OF SPAIN', code: 'TT', country: 'TRINIDAD AND TOBAGO' },
  { shape: 'anchors', ink: 'deep', word: 'ENTRY', date: '16.08.2018', place: 'DUBROVNIK', code: 'HR', own: ['hr', 'Hrvatska'], country: 'CROATIA' },
  { shape: 'anchors', ink: 'cream', date: '03.11.2022', place: 'VICTORIA', code: 'SC', own: ['crs', 'Sesel'], country: 'SEYCHELLES' },

  { shape: 'triangle', ink: 'cream', word: 'ENTRADA', place: 'CANCUN', code: 'MX', country: 'MEXICO', date: '24.12.2019' },
  { shape: 'triangle', ink: 'deep', word: 'ENTRY', place: 'ZURICH', code: 'CH', own: ['de', 'Schweiz'], country: 'SWITZERLAND', date: '09.01.2018' },
  { shape: 'triangle', ink: 'cream', place: 'LA PAZ', code: 'BO', country: 'BOLIVIA', date: '15.05.2015' },
  { shape: 'triangle', ink: 'deep', word: 'VISA', place: 'PARO', code: 'BT', own: ['dz', 'འབྲུག་ཡུལ་'], country: 'BHUTAN', date: '02.10.2023' },
  { shape: 'triangle', ink: 'cream', place: 'SIEM REAP', code: 'KH', own: ['km', 'កម្ពុជា'], country: 'CAMBODIA', date: '20.11.2016' },

  { shape: 'rosette', ink: 'deep', country: 'AUSTRIA', place: 'VIENNA', code: 'AT', own: ['de', 'Österreich'], date: '31.12.2018' },
  { shape: 'rosette', ink: 'cream', country: 'CZECHIA', place: 'PRAGUE', code: 'CZ', own: ['cs', 'Česko'], date: '14.03.2017' },
  { shape: 'rosette', ink: 'deep', country: 'HUNGARY', place: 'BUDAPEST', code: 'HU', own: ['hu', 'Magyarország'], date: '08.09.2021' },
  { shape: 'rosette', ink: 'cream', country: 'BELGIUM', place: 'BRUSSELS', code: 'BE', own: ['nl', 'België'], date: '25.05.2014' },
  { shape: 'rosette', ink: 'deep', country: 'SRI LANKA', place: 'COLOMBO', code: 'LK', own: ['si', 'ශ්‍රී ලංකාව'], date: '18.01.2024' },
  { shape: 'rosette', ink: 'cream', country: 'ETHIOPIA', place: 'ADDIS ABABA', code: 'ET', own: ['am', 'ኢትዮጵያ'], date: '06.06.2019' },

  { shape: 'diamond', ink: 'cream', country: 'POLAND', place: 'KRAKOW', code: 'PL', own: ['pl', 'Polska'], date: '22.07.2016' },
  { shape: 'diamond', ink: 'deep', country: 'UNITED ARAB EMIRATES', place: 'DUBAI', code: 'AE', own: ['ar', 'الإمارات'], date: '11.11.2021' },
  { shape: 'diamond', ink: 'cream', country: 'OMAN', place: 'MUSCAT', code: 'OM', own: ['ar', 'عُمان'], date: '27.02.2019' },
  { shape: 'diamond', ink: 'deep', country: 'ROMANIA', place: 'BUCHAREST', code: 'RO', date: '13.08.2015' },
  { shape: 'diamond', ink: 'cream', country: 'GEORGIA', place: 'TBILISI', code: 'GE', own: ['ka', 'საქართველო'], date: '04.05.2022' },
  { shape: 'diamond', ink: 'deep', country: 'UZBEKISTAN', place: 'SAMARKAND', code: 'UZ', own: ['uz', 'Oʻzbekiston'], date: '19.09.2023' },

  { shape: 'band', ink: 'deep', date: '16.04.2018', place: 'KUALA LUMPUR', code: 'MY', country: 'MALAYSIA' },
  { shape: 'band', ink: 'cream', word: 'ENTRY', date: '07.12.2019', place: 'VIENTIANE', code: 'LA', own: ['lo', 'ລາວ'], country: 'LAOS' },
  { shape: 'band', ink: 'deep', word: 'ENTRADA', date: '21.08.2016', place: 'QUITO', code: 'EC', country: 'ECUADOR' },
  { shape: 'band', ink: 'cream', date: '30.10.2017', place: 'TUNIS', code: 'TN', own: ['ar', 'تونس'], country: 'TUNISIA' },
  { shape: 'band', ink: 'deep', word: 'ADMITTED', date: '12.04.2023', place: 'NASSAU', code: 'BS', country: 'BAHAMAS' },
  { shape: 'band', ink: 'cream', date: '25.01.2015', place: 'DAKAR', code: 'SN', country: 'SENEGAL' },

  { shape: 'pill', ink: 'cream', country: 'SLOVENIA', place: 'LJUBLJANA', code: 'SI', own: ['sl', 'Slovenija'], date: '03.06.2019' },
  { shape: 'pill', ink: 'deep', country: 'LITHUANIA', place: 'VILNIUS', code: 'LT', own: ['lt', 'Lietuva'], date: '17.10.2022' },
  { shape: 'pill', ink: 'cream', country: 'LATVIA', place: 'RIGA', code: 'LV', own: ['lv', 'Latvija'], date: '09.03.2018' },
  { shape: 'pill', ink: 'deep', country: 'SERBIA', place: 'BELGRADE', code: 'RS', own: ['sr-Cyrl', 'Србија'], word: 'ENTRY', date: '28.07.2016' },
  { shape: 'pill', ink: 'cream', country: 'NAMIBIA', place: 'WINDHOEK', code: 'NA', date: '14.09.2017' },
  { shape: 'pill', ink: 'deep', country: 'COSTA RICA', place: 'SAN JOSE', code: 'CR', word: 'ENTRADA', date: '01.02.2024' },
  { shape: 'pill', ink: 'cream', country: 'BULGARIA', place: 'SOFIA', code: 'BG', own: ['bg', 'България'], date: '22.06.2020' },
];

// On the loading screen they print in four inks in turn, a quarter each, so no one colour
// crowds the screen (19 Nov 2026, the user's wish: too many red and white ones); San
// Francisco keeps its green. Their `ink` stays for the backdrops.
const LOADING_INKS = ['cream', 'deep', 'green', 'orange'];
export const LOADING_STAMPS = STAMP_LIST.map((stamp, i) => ({ ...stamp, loadingInk: stamp.loadingInk ?? LOADING_INKS[i % LOADING_INKS.length] }));

// The ring path a curved country follows, for a <defs>: give it the id passed as `arc`
export const ARC_PATH = 'M-52 6A52 52 0 0 1 52 6';

// The stamps page's pixels to one of a stamp's units (a country stamp there is 144 px tall for its
// 240), for its worn print (WornInk.jsx)
const WORN_SCALE = 0.6;

// One stamp from the lists, placed and inked (`fade` replaces its ink's faintness, `inkKey`
// its ink: deep red for every stamp on cream paper, where the cream ink wouldn't show), printed
// worn (`worn`, components/common/WornInk.jsx), its wear by its place, but its places' names and
// dates (data-stamp-keep) whole, drawn after the worn part. `arc` names its curved words' path; its
// wear's filter is named from it too.
export function drawStamp(stamp, arc, fade, inkKey, worn = true) {
  const ink = INK[inkKey || stamp.ink];
  const parts = React.Children.toArray(SHAPES[stamp.shape](ink, stamp, arc, ownOf(stamp)).props.children);
  const kept = parts.filter((part) => part.props?.['data-stamp-keep']);
  const rest = parts.filter((part) => !part.props?.['data-stamp-keep']);
  return (
    <g transform={`translate(${stamp.x} ${stamp.y}) rotate(${stamp.rotate})`} className={fade ?? ink.fade}>
      <WornPart id={`${arc}-worn-${wornHash(stamp.place)}`} seed={wornSeed(stamp.place)} scale={WORN_SCALE} worn={worn}>
        {rest}
      </WornPart>
      {kept}
    </g>
  );
}
