// Dev only (the celebration lab, pages/dev/CelebrationLabPage.jsx): the celebration that plays
// when a country is marked visited, drawn other ways (24 Dec 2026, the user's wish: "a dev page
// made where we try a few versions of improved celebration animation when you visit a country").
// No tests (the user's rule for the labs).

// The countries to try each one with: big and small, long and short, with models of all heights
export const CELEBRATION_LAB_PLACES = Object.freeze([
  { code: 'FR', label: 'France' },
  { code: 'IT', label: 'Italy' },
  { code: 'JP', label: 'Japan' },
  { code: 'PE', label: 'Peru' },
  { code: 'AU', label: 'Australia' },
  { code: 'IS', label: 'Iceland' },
  { code: 'GL', label: 'Greenland' },
]);

// Today's first, to compare with, then the new ones, numbered to be picked by number
export const CELEBRATION_LAB_DESIGNS = Object.freeze([
  {
    id: 'today',
    name: 'Today’s, to compare',
    about: 'As the map plays it now: the gold rays turning, stars bursting out, the outline and its landmarks popping up, and the entry stamp coming down on the boarding pass.',
  },
  {
    id: 'touchdown',
    name: 'Touchdown',
    about:
      'A plane flies in along a dashed flight path and lands on the country, which waits in the map’s plain land colour. Its own colour spreads out from where it lands, with gold rings, then come the stars, its landmarks one by one, and the entry stamp.',
  },
  {
    id: 'colourIn',
    name: 'Coloured in',
    about:
      'The country’s edge draws itself and a gold pencil scribbles its colour in, as you colour in the map. Then paper confetti falls over the screen and its landmarks pop up.',
  },
  {
    id: 'world',
    name: 'Zoom from the world',
    about:
      'The world map, the country lit up and pulsing in its own place. It zooms in until the country fills the picture and lifts off the map, then the stars and its landmarks come.',
  },
  {
    id: 'board',
    name: 'Arrivals board',
    about: 'An airport’s arrivals board flaps over, letter by letter, to the country’s name and “Landed”, then the country and its landmarks pop up under it.',
  },
  {
    id: 'passport',
    name: 'Stamped in',
    about: 'An open passport: the entry stamp thumps down on its left page, then two of the country’s city stamps on its right, the book jolting at each. Its landmarks stand in front.',
  },
  {
    id: 'fireworks',
    name: 'Fireworks',
    about: 'Gold and coloured fireworks go up all round the screen, again and again while it’s open. The country floats gently and its landmarks pop up.',
  },
]);

// The world map's drawing (the home page's masks, assets/home/world-*.svg): its viewBox
const WORLD = Object.freeze({ x: 0, y: 10, width: 2000, height: 840 });

/**
 * "Zoom from the world": where the country is on the world map, as a share of the map's box
 * (`ox`, `oy`, per cent), and how far the map must grow (`scale`) for the country to fill `fill`
 * of a `width` × `height` box, as its outline drawn in that much of the box does. The map is as
 * wide as the box.
 */
export function worldZoom(viewBox, width, height, fill = 0.8) {
  const [x, y, w, h] = viewBox.split(' ').map(Number);
  const perUnit = width / WORLD.width;
  const target = Math.min((fill * width) / w, (fill * height) / h);
  return {
    ox: Math.round(((x + w / 2 - WORLD.x) / WORLD.width) * 10000) / 100,
    oy: Math.round(((y + h / 2 - WORLD.y) / WORLD.height) * 10000) / 100,
    scale: Math.round((target / perUnit) * 100) / 100,
  };
}

// A little generator from a word (xorshift), so each country's confetti falls its own way
function randomFrom(seed) {
  let state = [...String(seed)].reduce((sum, letter) => (sum * 31 + letter.charCodeAt(0)) | 0, 7) || 1;
  return () => {
    state ^= state << 13;
    state ^= state >>> 17;
    state ^= state << 5;
    return (state >>> 0) / 4294967296;
  };
}

// The confetti's papers: the site's gold and cream, and the map's own colours
const CONFETTI_INKS = ['bg-poster-gold-light', 'bg-atlas-gold', 'bg-poster-cream', 'bg-map-visit-1', 'bg-map-visit-3', 'bg-map-visit-5', 'bg-map-visit-6'];

/** "Coloured in": `count` pieces of paper falling from the top, each its own place, size and spin */
export function confettiPieces(seed, count = 56) {
  const next = randomFrom(seed);
  return Array.from({ length: count }, (_, id) => ({
    id,
    left: Math.round(next() * 1000) / 10,
    delay: Math.round(next() * 1400),
    duration: Math.round(2600 + next() * 1800),
    drift: Math.round((next() * 2 - 1) * 60) / 10,
    spin: Math.round((next() * 2 - 1) * 720),
    flutter: Math.round(380 + next() * 420),
    width: Math.round((0.45 + next() * 0.35) * 100) / 100,
    round: next() < 0.25,
    ink: CONFETTI_INKS[id % CONFETTI_INKS.length],
  }));
}

/** "Fireworks": where each goes off, as a share of the screen, when, and in what colour */
export const FIREWORKS = Object.freeze([
  { id: 1, x: 14, y: 22, delay: 0, ink: 'stroke-poster-gold-light' },
  { id: 2, x: 34, y: 12, delay: 450, ink: 'stroke-map-visit-3' },
  { id: 3, x: 86, y: 16, delay: 800, ink: 'stroke-poster-cream' },
  { id: 4, x: 22, y: 64, delay: 1250, ink: 'stroke-map-visit-6' },
  { id: 5, x: 66, y: 10, delay: 1650, ink: 'stroke-poster-gold-light' },
  { id: 6, x: 90, y: 70, delay: 2050, ink: 'stroke-map-visit-1' },
  { id: 7, x: 46, y: 30, delay: 2500, ink: 'stroke-poster-orange' },
]);

/** "Arrivals board": a name as rows of at most `width` letters, broken between words */
export function boardRows(name, width = 14) {
  const rows = [];
  for (const word of name.toUpperCase().split(/\s+/)) {
    const last = rows[rows.length - 1];
    if (last !== undefined && last.length + 1 + word.length <= width) rows[rows.length - 1] = `${last} ${word}`;
    else rows.push(word.slice(0, width));
  }
  return rows;
}
