// A link preview's picture (utils/linkPreviews.js; docs/API.md "Link previews"), 1200 × 630, as
// an SVG that services/previews/previewImage.js turns into a PNG with resvg: the share card's
// look, in its fixed colours (the client's brandColours.js SHARE_CARD_COLOURS: a picture can't
// read the site's tokens). A small heading, the title, a line under it, the site's name, and
// the world map (the map's own Robinson projection, src/data/countryShapes.json) with the link's
// places coloured in: a map's places been to, a trip's countries, a postcard's place. Pure and
// tested (tests/previewPicture.test.js).
import COUNTRY_SHAPES from '../data/countryShapes.json' with { type: 'json' };
import UK_NATIONS from '../data/ukNations.json' with { type: 'json' };
import { projectToMap } from './projection.js';
import { PREVIEW_IMAGE, pictureWords } from './linkPreviews.js';
import { BusinessName } from './constants/siteConstants.js';

export const PICTURE_COLOURS = Object.freeze({
  frame: '#991b1b',
  paper: '#fdf8ee',
  brown: '#97572b',
  ink: '#3b2a1a',
  title: '#991b1b',
  sea: '#1d9dda',
  land: '#f4f1e8',
  landEdge: '#b91c1c',
  visits: Object.freeze(['#f0f038', '#0eb4a6', '#d8845a', '#ff6d6a', '#73b76a', '#b1a2ca', '#da92be']),
});

// The font families resvg is given (services/previews/previewImage.js `PREVIEW_FONTS`)
export const PICTURE_FONTS = Object.freeze({ title: 'SF Comic Script', text: 'Poppins' });

// The map's box on the picture, and the part of the world drawn: the North Pole's line to just
// below South America (Antarctica would take a third of the room)
const MAP_BOX = Object.freeze({ x: 40, y: 172, width: 1120, height: 418 });
const WORLD = Object.freeze({ left: 0, top: -16.6, width: 2000, height: 857 + 16.6 });

const escapeXml = (value) =>
  String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

const round = (n) => Math.round(n * 10) / 10;
const ring = (points) => `M${points.map(([x, y]) => `${round(x)} ${round(y)}`).join('L')}Z`;

// Every place's outline as one path, worked out once: the countries in map units (each a list
// of rings, an enclave's hole one of them: filled even-odd), the UK's nations projected from
// their latitudes and longitudes (for a split map's visits)
let outlines = null;
function placeOutlines() {
  if (outlines) return outlines;
  const paths = new Map();
  for (const [code, polygons] of Object.entries(COUNTRY_SHAPES)) {
    paths.set(code, polygons.map(ring).join(''));
  }
  for (const [code, polygons] of Object.entries(UK_NATIONS)) {
    const projected = polygons.map((polygon) =>
      polygon
        .map((points) => points.map(([lng, lat]) => projectToMap(lat, lng)).filter(Boolean).map(({ x, y }) => [x, y]))
        .filter((points) => points.length > 2)
        .map(ring)
        .join(''),
    );
    paths.set(code, projected.join(''));
  }
  outlines = { paths, land: [...paths.entries()].filter(([code]) => COUNTRY_SHAPES[code]).map(([, d]) => d).join('') };
  return outlines;
}

/** A place's pastel, the same for it on every picture (a hash of its code). */
export const pastelFor = (code) => {
  const sum = [...String(code)].reduce((total, letter) => total + letter.charCodeAt(0), 0);
  return PICTURE_COLOURS.visits[sum % PICTURE_COLOURS.visits.length];
};

/** The world map's group: the sea, every country, then the `highlight` places in their pastels. */
export function worldMapSvg(highlight = []) {
  const { paths, land } = placeOutlines();
  const scale = Math.min(MAP_BOX.width / WORLD.width, MAP_BOX.height / WORLD.height);
  const width = WORLD.width * scale;
  const height = WORLD.height * scale;
  const x = MAP_BOX.x + (MAP_BOX.width - width) / 2;
  const y = MAP_BOX.y + (MAP_BOX.height - height) / 2;
  const coloured = [...new Set(highlight)]
    .filter((code) => paths.has(code))
    .map((code) => `<path d="${paths.get(code)}" fill="${pastelFor(code)}" data-code="${escapeXml(code)}"/>`)
    .join('');
  // Strokes are scaled with the map, so 1.6 map units is about a pixel on the picture
  return [
    `<clipPath id="world"><rect x="${round(x)}" y="${round(y)}" width="${round(width)}" height="${round(height)}" rx="6"/></clipPath>`,
    `<g clip-path="url(#world)">`,
    `<rect x="${round(x)}" y="${round(y)}" width="${round(width)}" height="${round(height)}" fill="${PICTURE_COLOURS.sea}"/>`,
    `<g transform="translate(${round(x)} ${round(y)}) scale(${scale.toFixed(5)}) translate(${-WORLD.left} ${-WORLD.top})" stroke="${PICTURE_COLOURS.landEdge}" stroke-width="1.6" stroke-linejoin="round" fill-rule="evenodd">`,
    `<path d="${land}" fill="${PICTURE_COLOURS.land}"/>`,
    coloured,
    '</g></g>',
    `<rect x="${round(x)}" y="${round(y)}" width="${round(width)}" height="${round(height)}" rx="6" fill="none" stroke="${PICTURE_COLOURS.brown}" stroke-width="3"/>`,
  ].join('');
}

/**
 * The whole picture: `words` previewWords' (utils/linkPreviews.js), `highlight` the places to
 * colour in. -> an SVG document, 1200 × 630.
 */
export function previewSvg({ words, highlight = [] }) {
  const { label, title, detail } = pictureWords(words);
  const { width, height } = PREVIEW_IMAGE;
  return [
    `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">`,
    `<rect width="${width}" height="${height}" fill="${PICTURE_COLOURS.frame}"/>`,
    `<rect x="14" y="14" width="${width - 28}" height="${height - 28}" rx="10" fill="${PICTURE_COLOURS.paper}" stroke="${PICTURE_COLOURS.brown}" stroke-width="3"/>`,
    `<text x="40" y="66" font-family="${PICTURE_FONTS.text}" font-weight="600" font-size="22" letter-spacing="3" fill="${PICTURE_COLOURS.brown}">${escapeXml(label)}</text>`,
    `<text x="1160" y="66" text-anchor="end" font-family="${PICTURE_FONTS.text}" font-weight="600" font-size="22" fill="${PICTURE_COLOURS.brown}">${escapeXml(BusinessName)}</text>`,
    `<text x="40" y="120" font-family="${PICTURE_FONTS.title}" font-size="54" fill="${PICTURE_COLOURS.title}">${escapeXml(title)}</text>`,
    `<text x="40" y="156" font-family="${PICTURE_FONTS.text}" font-size="24" fill="${PICTURE_COLOURS.ink}">${escapeXml(detail)}</text>`,
    worldMapSvg(highlight),
    '</svg>',
  ].join('');
}
