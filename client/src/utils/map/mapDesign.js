// A map's own design (docs/API.md "Map designs"; 21 Nov 2026, the user's wish): the colour
// rules (a copy of the server's utils/mapDesigns.js) and how the map wears a design. A map
// has one design per map style (22 Nov 2026, the user's wish: colours chosen on Black and
// white showed on the World map), shown to everyone who opens the map while it's in that
// style (mapStyles.js shownStyle): its own picture for the sea, its colours for countries,
// the names, the grid and the country under the pointer.
import { REGION_PARENT } from './regionPlaces';
import { REGION_PLACES, SPECIAL_PLACES, countriesOnMap } from './countries';
import { POLE_CODES, isPole } from './specialPlaces';
import { pastelNumberFor } from './visitStatus';
import foilBronze from '@/assets/map/foil-bronze.webp';
import foilGold from '@/assets/map/foil-gold.webp';
import foilSilver from '@/assets/map/foil-silver.webp';
import { clamp } from '@/utils/functions/numbers';
import { MB } from '@/utils/functions/sizes';

/** A colour as the server keeps it: "#rrggbb", lower case. */
export const DESIGN_COLOUR = /^#[0-9a-f]{6}$/;
/** The strings' colour may be see-through (25 Nov 2026, the user's wish): "#rrggbbaa" too. */
export const DESIGN_COLOUR_ALPHA = /^#[0-9a-f]{6}([0-9a-f]{2})?$/;
const PLACE_CODE = /^[A-Z]{2}$/;

/** "#rrggbb" from three channel values (0 to 255). */
const toHex = (channels) => `#${channels.map((n) => Math.round(clamp(n, 0, 255)).toString(16).padStart(2, '0')).join('')}`;

/**
 * A colour as a picker shows it: `{ hex: "#rrggbb", opacity }`, the opacity a whole percent
 * (100 when the colour has none). A browser's colour picker takes no opacity, so a slider
 * beside it sets that (DesignColourField).
 */
export function splitOpacity(colour) {
  // Never met (the usual colour is read from the tokens), but a picker needs a colour
  if (typeof colour !== 'string' || !DESIGN_COLOUR_ALPHA.test(colour)) return { hex: toHex([0, 0, 0]), opacity: 100 };
  const hex = colour.slice(0, 7);
  return { hex, opacity: colour.length === 9 ? Math.round((parseInt(colour.slice(7), 16) * 100) / 255) : 100 };
}

/** "#rrggbb" with an opacity (a percent): "#rrggbbaa", or "#rrggbb" when it's fully opaque. */
export function withOpacity(hex, opacity) {
  const percent = clamp(Math.round(opacity), 0, 100);
  if (percent === 100) return hex;
  return `${hex}${Math.round((percent * 255) / 100).toString(16).padStart(2, '0')}`;
}

// The sea's picture: made in the browser from the chosen file, at most this wide or tall
// (the map fills the screen), as WebP (JPEG where the browser can't write WebP)
export const DESIGN_PICTURE_EDGE = 2560;
export const DESIGN_PICTURE_QUALITY = 0.85;
export const DESIGN_PICTURE_MAX_BYTES = 8 * MB;
// Any picture the browser can read: it's drawn again as WebP or JPEG before it's sent
export const DESIGN_PICTURE_ACCEPT = 'image/*';

// A colour is saved this long after the last change (a colour picker sends one per move)
export const DESIGN_SAVE_DELAY_MS = 500;

/** A map's design for a map style (the reply's `designs`, style -> design), or null. */
export const designFor = (map, styleId) => map?.designs?.[styleId] ?? null;

/** The design the map shows: its own when switched on, else null (the plain style). */
export const shownDesign = (design) => (design?.shown ? design : null);

/** A design with nothing in it yet, as the editor starts one. */
export const EMPTY_DESIGN = Object.freeze({
  shown: true,
  countries: {},
  names: null,
  grid: null,
  hover: null,
  string: null,
  stringTwist: null,
  plannedString: null,
  plannedStringTwist: null,
  picture: null,
});

/**
 * How the places visited or lived in show (25 Nov 2026, the user's wish), as the server's
 * VISITED_LOOKS: their badge (as always), the map's visited colour, or both. The map's own, in
 * every map style (the same day, the user: it showed only in the style whose design set it):
 * the map reply's visitedLook, visitedColour and visitedFinish (docs/API.md "The visited look").
 */
export const VISITED_LOOKS = Object.freeze([
  { id: 'BADGE', label: 'A badge' },
  { id: 'COLOUR', label: 'A colour' },
  { id: 'BOTH', label: 'A colour and a badge' },
]);
export const VISITED_LOOK_IDS = VISITED_LOOKS.map((look) => look.id);

/** A map's (or Settings' change's) visited look: BADGE for none, or anything unknown. */
export const visitedLookOf = (visited) => (VISITED_LOOK_IDS.includes(visited?.visitedLook) ? visited.visitedLook : 'BADGE');

/**
 * The metallic finishes the places been to can take in place of a colour (25 Nov 2026, the user's
 * wish: "shiny colours like gold and silver"), as the server's VISITED_FINISHES. Real metal, not a
 * gradient (the same day, the user: "you just used a diagonal gradient"): each is a picture of
 * polished metal the size of the map, flowing bands of light and dark through the metal's ramp
 * (`texture`, made by images/src/tools/foil-textures.mjs), under the countries and cut to the
 * places been to (VisitedFoil), its medal token (`colour`) there until the picture loads; their
 * edges lit as raised metal once the map is still (FoilEdgeFilter, FOIL_EDGE_ID). The buttons and
 * the map key show the same picture.
 */
export const VISITED_FINISHES = Object.freeze([
  { id: 'GOLD', label: 'Gold', texture: foilGold, colour: '--medal-gold' },
  { id: 'SILVER', label: 'Silver', texture: foilSilver, colour: '--medal-silver' },
  { id: 'BRONZE', label: 'Bronze', texture: foilBronze, colour: '--medal-bronze' },
]);

/** The lit edge's filter, in the world map (components/map/FoilEdgeFilter.jsx). */
export const FOIL_EDGE_ID = 'mpv-foil-edge';

/** A map's metallic finish (one of VISITED_FINISHES), or null for its plain colour. */
export const visitedFinishOf = (visited) => VISITED_FINISHES.find((finish) => finish.id === visited?.visitedFinish) ?? null;

/** A map's visited look, only what's well formed: `{ visitedLook, visitedColour, visitedFinish }`. */
export const visitedLookFrom = (map) => ({
  visitedLook: visitedLookOf(map),
  visitedColour: typeof map?.visitedColour === 'string' && DESIGN_COLOUR.test(map.visitedColour) ? map.visitedColour : null,
  visitedFinish: visitedFinishOf(map)?.id ?? null,
});

// The places the visited colour fills: every place been to (CountryShape and MicroStateDot carry
// data-been) but the poles, whose compass roses are never filled. More particular than a place's
// own colour's rule, so it wins over it, and never on the place under the pointer (its hover
// colour stays), nor on the borders: a fill alone. Under [data-map-page], the map page's own
// wrapper (MapExperience, the embed page), whatever its style, never Settings' pictures of the
// styles, which carry data-map-style too.
const beenTo = (svg) => `[data-map-page] ${svg} [data-been="true"]${POLE_CODES.map((code) => `:not([data-code="${code}"])`).join('')}:not(:hover)`;
const VISITED_FILL = beenTo('svg');
// The same on a map with a metallic finish's sheet of metal under its places (VisitedFoil): more
// particular, so they're see-through there and the metal shows
const VISITED_OVER_FOIL = beenTo('svg:has([data-visited-foil])');
// ...and while that map moves: more particular again, so they wear the metal's flat colour
const VISITED_OVER_MOVING_FOIL = beenTo('svg[data-moving]:has([data-visited-foil])');

/**
 * The map's visited look as a style sheet (25 Nov 2026, the user's wish: "all the countries I have
 * visited or lived in turn the colour I selected", over a colour of their own, in every map style):
 * with a colour, every place been to filled with `--map-visited` (the map's `visitedColour`, else
 * the map style's own); with the colour alone, their badges hidden, the poles' stamps kept
 * (VisitBadges marks which). A metallic finish shows its sheet of metal through them instead
 * (VisitedFoil; on a map without one, the metal's flat colour), lights its edges while the map is
 * still (a lit edge on every frame of a pan doubled its cost: useMapViewport's data-moving), and
 * puts the same metal on the map key's swatch. While the map moves, the places wear the metal's
 * flat colour and the sheet waits, hidden, for it to be still (27 Nov 2026, the user's report: on
 * a phone the foil vanished while the map was dragged and came back once it stopped; a place's
 * own fill always draws, and the pictures are one even shade of their medal colour). Nothing
 * while they show as badges.
 */
export function visitedCss(visited) {
  const look = visitedLookOf(visited);
  if (look === 'BADGE') return '';
  const { visitedColour } = visitedLookFrom(visited);
  const finish = visitedFinishOf(visited);
  return [
    visitedColour ? `[data-map-page]{--map-visited:${visitedColour}}` : '',
    `${VISITED_FILL}{fill:${finish ? `var(${finish.colour})` : 'var(--map-visited)'}}`,
    ...(look === 'COLOUR' ? ['[data-map-page] svg [data-visit-badge="fill"]{display:none}'] : []),
    ...(finish
      ? [
          `${VISITED_OVER_FOIL}{fill:transparent}`,
          `${VISITED_OVER_MOVING_FOIL}{fill:var(${finish.colour})}`,
          '[data-map-page] svg[data-moving] [data-visited-foil]{visibility:hidden}',
          `[data-map-page] svg:not([data-moving]) [data-visited-foil]{filter:url(#${FOIL_EDGE_ID})}`,
          `[data-map-page] [data-key-visited-colour] [aria-hidden]{background:url("${finish.texture}") center/cover}`,
        ]
      : []),
  ]
    .filter(Boolean)
    .join(' ');
}

// A twined string's width on screen (MapStrings): wide enough for the twist to show; a
// string of one colour is 1.8px (4 and 2 until 25 Nov 2026, the user's wish: 10% thinner; the
// twine 3.6 until 19 Dec 2026, the user's wish: "two tone strings need to be a little thinner")
export const TWINED_STRING_PX = 3.2;

/**
 * Each kind of string's design fields and tokens (25 Nov 2026, the user's wish: the planned
 * strings in their own colours): the colour, the second colour twisted in, and the tokens'
 * prefix (MapStrings reads `<prefix>`, `-2`, `-width`, `-alpha` and `-twist`).
 */
export const STRING_DESIGNS = Object.freeze({
  VISITED: { colour: 'string', twist: 'stringTwist', tokens: '--map-string' },
  PLANNED: { colour: 'plannedString', twist: 'plannedStringTwist', tokens: '--map-plan-string' },
});

/**
 * A kind of string's tokens for a design: `--map-string` (one colour, see-through or not); with
 * a second colour twisted in (`stringTwist`, 25 Nov 2026, the user's wish), the twine's: its
 * first colour opaque, its opacity apart (`--map-string-alpha`, on each string as a whole, so
 * the two colours never show through each other), the second colour, its width, and the
 * twist's strands shown (`--map-string-twist`; MapStrings draws them always, hidden unless
 * this says so, so ticking the box shows the twine at once). The planned strings' are the same
 * under `--map-plan-string`.
 */
function stringVars(design, { colour, twist: twistField, tokens }) {
  const string = typeof design[colour] === 'string' && DESIGN_COLOUR_ALPHA.test(design[colour]) ? design[colour] : null;
  const twist = typeof design[twistField] === 'string' && DESIGN_COLOUR.test(design[twistField]) ? design[twistField] : null;
  if (!twist) return string ? [`${tokens}:${string}`] : [];
  const vars = [];
  if (string) {
    vars.push(`${tokens}:${string.slice(0, 7)}`);
    if (string.length === 9) vars.push(`${tokens}-alpha:${Math.round((parseInt(string.slice(7), 16) / 255) * 1000) / 1000}`);
  }
  vars.push(`${tokens}-2:${twist}`, `${tokens}-width:${TWINED_STRING_PX}px`, `${tokens}-twist:inline`);
  return vars;
}

/** Only well-formed colours: they go into a style sheet, so nothing else is let through. */
export function cleanCountryColours(countries) {
  const colours = {};
  if (!countries || typeof countries !== 'object') return colours;
  for (const [code, colour] of Object.entries(countries)) {
    if (PLACE_CODE.test(code) && typeof colour === 'string' && DESIGN_COLOUR.test(colour)) colours[code] = colour;
  }
  return colours;
}

/**
 * A design's style sheet, for the map inside [data-map-design]: the names', the grid's and
 * the hovered country's colours as the tokens they read (--map-names, --map-grid,
 * --map-hover: the hover colour shows on countries, dots, states and poles alike), and one rule per coloured
 * place on the map's own shapes (CountryShape and MicroStateDot carry data-code). A region
 * (Bali, Tasmania) wears its country's colour unless it has its own, as it wears its
 * country's pastel. The country under the pointer still shows the hover colour.
 * A style sheet, not React props, so a colour picker's every move restyles the map without
 * re-rendering it (MapDesignStyle).
 */
export function designCss(design) {
  if (!design) return '';
  const vars = [];
  if (typeof design.names === 'string' && DESIGN_COLOUR.test(design.names)) vars.push(`--map-names:${design.names}`);
  if (typeof design.grid === 'string' && DESIGN_COLOUR.test(design.grid)) vars.push(`--map-grid:${design.grid}`);
  if (typeof design.hover === 'string' && DESIGN_COLOUR.test(design.hover)) vars.push(`--map-hover:${design.hover}`);
  vars.push(...stringVars(design, STRING_DESIGNS.VISITED), ...stringVars(design, STRING_DESIGNS.PLANNED));
  const colours = cleanCountryColours(design.countries);
  for (const [region, parent] of Object.entries(REGION_PARENT)) {
    if (!colours[region] && colours[parent]) colours[region] = colours[parent];
  }
  return [
    vars.length ? `[data-map-design]{${vars.join(';')}}` : '',
    ...Object.entries(colours).map(([code, colour]) => `[data-map-design] svg g[data-code="${code}"]:not(:hover){fill:${colour}}`),
  ]
    .filter(Boolean)
    .join(' ');
}

/**
 * The places a colour can go on, as the map draws them: the countries (the UK's nations
 * on a map that splits it), Antarctica, then the regions. Never a pole: they're compass roses.
 */
export const colourablePlaces = (splitUk) => [
  ...countriesOnMap(splitUk),
  ...SPECIAL_PLACES.filter((place) => !isPole(place.code)),
  ...REGION_PLACES,
];

/** The CSS token of the colour a place wears on the map (Antarctica is ice). */
export const usualColourToken = (code) => (code === 'AQ' ? '--map-ice' : `--map-visit-${pastelNumberFor(code)}`);

const VISIT_TOKENS = Object.freeze([1, 2, 3, 4, 5, 6, 7].map((n) => `--map-visit-${n}`));
const SHUFFLE_TRIES = 60;
// Below this a colour is a grey, which has no hue to compare
const GREY_SATURATION = 0.2;
const YELLOW_HUES = [40, 70];
// "The same colour family" (red and pink, orange and amber…): hues about 30 degrees apart or less
const FAMILY_DEGREES = 35;

/** A "#rrggbb" colour's hue (0 to 360) and saturation (0 to 1). */
function hueOf(hex) {
  const [r, g, b] = [1, 3, 5].map((at) => parseInt(String(hex).slice(at, at + 2), 16) / 255 || 0);
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const spread = max - min;
  if (!spread) return { hue: 0, saturation: 0 };
  const saturation = spread / (1 - Math.abs(max + min - 1));
  const sixth = max === r ? ((g - b) / spread + 6) % 6 : max === g ? (b - r) / spread + 2 : (r - g) / spread + 4;
  return { hue: sixth * 60, saturation };
}

function sameFamily(one, two) {
  if (one === two) return true;
  const a = hueOf(one);
  const b = hueOf(two);
  if (a.saturation < GREY_SATURATION || b.saturation < GREY_SATURATION) return false;
  const apart = Math.abs(a.hue - b.hue);
  return Math.min(apart, 360 - apart) <= FAMILY_DEGREES;
}

// The map's colour rules (23 Dec 2026, the user's): Russia is never yellow (too big to be);
// Mexico is never Canada's colour; Greenland is never in Canada's, the US's or Mexico's family
function breaksColourRules(colours) {
  const russia = hueOf(colours.RU);
  if (russia.saturation >= GREY_SATURATION && russia.hue >= YELLOW_HUES[0] && russia.hue <= YELLOW_HUES[1]) return true;
  if (colours.MX === colours.CA) return true;
  return ['CA', 'US', 'MX'].some((code) => sameFamily(colours.GL, colours[code]));
}

const shuffled = (list, random) => {
  const out = [...list];
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
};

/**
 * Settings' "Randomise colours" (28 Dec 2026, the user's wish): the map style's seven country
 * colours (`usual`, by token) handed round again, a colour for every country and UK nation
 * (both ways, so splitting the UK later still fits). It's the seven colours that are shuffled,
 * not the countries, so countries that touch still never share one. Antarctica's and the
 * regions' own colours (in `current`, the design's) stay; a region with none wears its
 * country's. Tried again until the map looks different and keeps the colour rules above.
 */
export function shuffledCountryColours(usual, current, random = Math.random) {
  const own = cleanCountryColours(current);
  const codes = [...new Set([...countriesOnMap(false), ...countriesOnMap(true)].map((place) => place.code))].filter(
    (code) => code !== 'AQ' && !REGION_PARENT[code],
  );
  const kept = Object.fromEntries(Object.entries(own).filter(([code]) => code === 'AQ' || REGION_PARENT[code]));
  let colours = {};
  for (let tries = 0; tries < SHUFFLE_TRIES; tries += 1) {
    const order = shuffled(VISIT_TOKENS, random);
    colours = Object.fromEntries(codes.map((code) => [code, usual[order[pastelNumberFor(code) - 1]]]));
    const changed = codes.some((code) => colours[code] !== (own[code] ?? usual[usualColourToken(code)]));
    if (changed && !breaksColourRules(colours)) break;
  }
  return cleanCountryColours({ ...kept, ...colours });
}

/**
 * A colour token's value as "#rrggbb" (a colour picker takes nothing else), read where
 * `element` sits: the token as written when it's already that, else as the browser resolves it.
 */
export function readColourToken(name, element = document.documentElement) {
  const written = getComputedStyle(element).getPropertyValue(name).trim().toLowerCase();
  if (DESIGN_COLOUR.test(written)) return written;
  const probe = document.createElement('span');
  probe.style.color = `var(${name})`;
  element.appendChild(probe);
  const resolved = getComputedStyle(probe).color;
  probe.remove();
  const [r = 0, g = 0, b = 0] = (resolved.match(/[\d.]+/g) || []).map(Number);
  return toHex([r, g, b]);
}

/**
 * Colour tokens as a map style draws them (`{ token: "#rrggbb" }`): read inside a hidden
 * element carrying that style's data-map-style, so it's the style's own colours, never a
 * design's (which sit on [data-map-design]). Black and white's greys are on <html> while
 * it's the map's style (useMapTheme), so they come through too.
 */
export function readStyleColours(styleId, tokens) {
  const probe = document.createElement('div');
  probe.hidden = true;
  probe.dataset.mapStyle = styleId;
  document.body.appendChild(probe);
  try {
    return Object.fromEntries(tokens.map((token) => [token, readColourToken(token, probe)]));
  } finally {
    probe.remove();
  }
}
