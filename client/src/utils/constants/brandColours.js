// The palette as literals, for the few places that render without CSS: the
// theme-color meta tag and the web manifest (built in vite.config.js). Keep these in
// step with the light-mode tokens in src/styles/index.css. This is the only file
// allowed hex values (scripts/check-house-rules.mjs).

// colour6, light mode: the poster red
export const BRAND_RED = '#b91c1c';
// colour1, light mode: the page ground
export const BRAND_GROUND = '#ffffff';
// colour1, dark mode: the page ground (dark browser bar)
export const BRAND_GROUND_DARK = '#101215';

// The share card (utils/shareCard/drawShareCard.js) is drawn on a canvas, which can't read
// CSS: the poster's and the World map's colours, as the light-mode tokens in index.css
// (--poster-red-deep, --paper-cream, --poster-paper, --poster-brown, --poster-ink,
// --map-sea, --map-land, --map-land-edge, --map-ice, --map-ice-edge, --map-visit-1…7).
// Fixed here so a card always has the poster look, whatever map style the person uses.
export const SHARE_CARD_COLOURS = Object.freeze({
  frame: '#991b1b',
  paper: '#fdf8ee',
  strip: '#dcbc90',
  brown: '#97572b',
  ink: '#000000',
  title: '#991b1b',
  sea: '#1d9dda',
  land: '#f4f1e8',
  landEdge: '#0b2240',
  ice: '#f4f9ff',
  iceEdge: '#8fb3d1',
  visits: Object.freeze(['#f5d90a', '#12a594', '#e07b39', '#f2545b', '#5fae4e', '#9d8ac7', '#e26fae']),
  // A badge's luggage sticker (25 Nov 2026; BadgeSticker's look): the double ring in poster
  // red on parchment, the icon and number in the deep red, the tick's disc and its mark
  sticker: Object.freeze({ ring: '#ef4444', face: '#dcbc90', ink: '#991b1b', tick: '#ef4444', tickInk: '#ffffff' }),
  // A photo's print where the map goes (a bucket list item ticked off, 10 Dec 2026): its white
  // border and the shadow under it (drawn at PRINT_SHADOW_ALPHA)
  // (22 Dec 2026: the same creamy white as every photo border, --photo-white: 82% white, 18% the atlas cream)
  print: '#fefcf8',
  printShadow: '#000000',
});

// The share card's own look since 19 Dec 2026 (the user's redesign: "we dont need this burgandy
// border", "have a blue water colour background", the site's name not in "a colour we dont
// use"): the site's atlas colours on its cream paper (index.css's --atlas-paper, --atlas-raised
// as the navy lettering, --atlas-gold and a darker gold for words on the cream), a watercolour
// sea of washes from `water`. The year's stories and the travel videos keep SHARE_CARD_COLOURS'
// poster look.
export const SHARE_CARD_ATLAS = Object.freeze({
  paper: '#fbf3e3',
  paperShade: '#f1e1c3',
  navy: '#0a2c50',
  muted: '#4b5b6c',
  gold: '#c9a35c',
  goldInk: '#8a6a2c',
  land: '#fdf9f1',
  landEdge: '#6f8399',
  ice: '#f4f9ff',
  iceEdge: '#8fb3d1',
  // The watercolour sea: its first wash, the washes over it (each a soft blot, some darker
  // where the paint pooled), and the darker line it dries to at its edge
  water: Object.freeze({
    base: '#bcdcea',
    washes: Object.freeze(['#8ec3dc', '#6aa9cf', '#a7d2e4', '#4f8fbd', '#93c7d6']),
    edge: '#3f7fae',
    grain: '#ffffff',
  }),
});

// The medals (19 Dec 2026, the user's report: "these medals are terrible"): one drawing of a
// real medal, utils/achievements/medalArt.js, an SVG the site shows as a picture and the share
// card draws on its canvas, so its colours are fixed here. Each metal from its brightest glint
// to its deepest shadow; the ribbon in the site's navy, gold and burgundy, and the black its
// shading is made with.
export const MEDAL_ART = Object.freeze({
  gold: Object.freeze({ shine: '#fff7d6', light: '#f6d77a', mid: '#dcaa36', dark: '#a87812', deep: '#6b4a07' }),
  silver: Object.freeze({ shine: '#ffffff', light: '#eef1f5', mid: '#bcc3cc', dark: '#858d98', deep: '#4f5660' }),
  bronze: Object.freeze({ shine: '#ffe3c8', light: '#e9a674', mid: '#c27a45', dark: '#8a4c20', deep: '#5a2e12' }),
  ribbon: Object.freeze({ edge: '#0a2c50', stripe: '#c9a35c', middle: '#742015', shade: '#000000' }),
});

// The map poster's looks (utils/poster/drawMapPoster.js), fixed for print as the share card's
// are: one per map style (27 Nov 2026, the user's wish: "all the map types as the look
// options"), keyed by its id, each the style's own map colours (index.css's [data-map-style]
// blocks and Black and white's grey tokens) on its own paperwork (the style's paper, frame and
// lettering), and "Old paper" (22 Nov 2026: an atlas in sepia, a parchment sea, pale land,
// brown edges). The pictured seas (Old map, Starry night, Engraved ocean) are the style's own
// picture over `sea`. Visited places wear `visits` (the pastels; Black and white's greys; on
// the starry night, where the site shows visits by their badges alone, its "visited" purple),
// or the map design's colours.
const POSTER_PASTELS = SHARE_CARD_COLOURS.visits;
export const POSTER_COLOURS = Object.freeze({
  animated: Object.freeze({
    paper: '#fdf8ee',
    frame: '#991b1b',
    title: '#991b1b',
    ink: '#3b2a1a',
    brown: '#97572b',
    sea: '#1d9dda',
    land: '#f4f1e8',
    landEdge: '#b91c1c',
    ice: '#f4f9ff',
    iceEdge: '#8fb3d1',
    visits: POSTER_PASTELS,
  }),
  mono: Object.freeze({
    paper: '#ffffff',
    frame: '#000000',
    title: '#000000',
    ink: '#000000',
    brown: '#404040',
    sea: '#262626',
    land: '#f7f7f7',
    landEdge: '#000000',
    ice: '#ffffff',
    iceEdge: '#000000',
    visits: Object.freeze(['#dcdcdc', '#cdcdcd', '#bebebe', '#afafaf', '#a0a0a0', '#919191', '#c6c6c6']),
  }),
  'old-map': Object.freeze({
    paper: '#f4e8cc',
    frame: '#6b4423',
    title: '#6e2318',
    ink: '#2a1a0c',
    brown: '#6b4423',
    sea: '#c9a86a',
    land: '#ecd9b4',
    landEdge: '#7c2d12',
    ice: '#eef1ea',
    iceEdge: '#8c9a96',
    visits: POSTER_PASTELS,
  }),
  starry: Object.freeze({
    paper: '#0c1c40',
    frame: '#6fa8d8',
    title: '#9fd0f2',
    ink: '#e3f0fb',
    brown: '#9fbad6',
    sea: '#06102b',
    land: '#8ec3e6',
    landEdge: '#34689e',
    ice: '#8ec3e6',
    iceEdge: '#34689e',
    visits: Object.freeze(Array(7).fill('#c084fc')),
  }),
  engraved: Object.freeze({
    paper: '#fdf8ee',
    frame: '#991b1b',
    title: '#991b1b',
    ink: '#3b2a1a',
    brown: '#97572b',
    sea: '#164a6b',
    land: '#f4f1e8',
    landEdge: '#b91c1c',
    ice: '#f4f9ff',
    iceEdge: '#8fb3d1',
    visits: POSTER_PASTELS,
  }),
  paper: Object.freeze({
    paper: '#f6ecd6',
    frame: '#7a4a24',
    title: '#7a2e1a',
    ink: '#3b2a1a',
    brown: '#7a4a24',
    sea: '#e9d9b8',
    land: '#fbf4e4',
    landEdge: '#8a5a33',
    ice: '#fdf9f0',
    iceEdge: '#b89a74',
    visits: POSTER_PASTELS,
  }),
});

// A postcard's four styles (utils/postcards/drawPostcard.js; 26 Nov 2026), drawn on a canvas so
// fixed here, as the share card's are: the card's paper and edge, the message's ink, the
// lettering, the rules and address lines, the stamp's paper, the postmark's ink, the sky behind
// a little 3D model, and the front's ribbon and big letters. Airmail's edge is red and blue
// stripes; vintage's paper a faint linen weave and its photo a brown wash, night's a navy one.
export const POSTCARD_COLOURS = Object.freeze({
  classic: Object.freeze({
    paper: '#fdf8ee',
    edge: '#ffffff',
    ink: '#2b2118',
    lettering: '#991b1b',
    shadow: '#3b2a1a',
    rule: '#97572b',
    stamp: '#ffffff',
    postmark: '#33416b',
    sky: '#dcecf7',
    // The front's lettering (27 Nov 2026): the "Greetings from" ribbon and its words, the big
    // letters' outline and their 3D side
    ribbon: '#1f1a17',
    ribbonInk: '#f6c445',
    outline: '#fdf8ee',
    extrude: '#991b1b',
  }),
  vintage: Object.freeze({
    paper: '#efe0bf',
    edge: '#e2cc9f',
    ink: '#4a3320',
    lettering: '#7a2e1a',
    shadow: '#3b2a1a',
    rule: '#8a5a33',
    weave: '#d9c193',
    stamp: '#f8efd9',
    postmark: '#5a3a22',
    sky: '#e9dcc0',
    ribbon: '#5a3a22',
    ribbonInk: '#f8efd9',
    outline: '#f8efd9',
    extrude: '#7a2e1a',
    // The photo washed with old brown
    tint: '#8a6236',
  }),
  airmail: Object.freeze({
    paper: '#ffffff',
    edge: '#ffffff',
    ink: '#1d2a4d',
    lettering: '#c8102e',
    shadow: '#1d2a4d',
    rule: '#1d3f8f',
    stripes: Object.freeze(['#c8102e', '#1d3f8f']),
    stamp: '#ffffff',
    postmark: '#1d2a4d',
    sky: '#dcecf7',
    ribbon: '#1d3f8f',
    ribbonInk: '#ffffff',
    outline: '#ffffff',
    extrude: '#c8102e',
  }),
  night: Object.freeze({
    paper: '#14213d',
    edge: '#0b1630',
    ink: '#f3ead2',
    lettering: '#e3b53d',
    shadow: '#05091a',
    rule: '#8fb3d1',
    stamp: '#f3ead2',
    postmark: '#e3b53d',
    sky: '#22345c',
    ribbon: '#0b1630',
    ribbonInk: '#e3b53d',
    outline: '#e3b53d',
    extrude: '#0b1630',
    // The photo washed with the night's navy
    tint: '#14213d',
  }),
});

// The style picker's swatches for the postcards' ticket styles (24 Dec 2026; drawn in the share
// cards' ticket colours, ticketCards.js TICKET_LOOKS): the ticket's face, what's round it (gold
// round the burgundy one: never a red edge) and its lettering
export const POSTCARD_TICKET_SWATCHES = Object.freeze({
  'ticket-navy': Object.freeze({ paper: '#17436f', edge: '#f1e1c3', lettering: '#e6c36f' }),
  'ticket-cream': Object.freeze({ paper: '#fffaf0', edge: '#16406e', lettering: '#0a2c50' }),
  'ticket-admit': Object.freeze({ paper: '#7d1f17', edge: '#c9a35c', lettering: '#e6c36f' }),
});

// Comparing two maps (utils/compare/drawCompareMap.js; 22 Nov 2026): the countries on both,
// only on the first, only on the second, on the share card's sea and land. Three hues told
// apart without colour vision too (purple, amber, teal), and the page lists each group in words.
export const COMPARE_COLOURS = Object.freeze({
  both: '#7b2d8b',
  onlyA: '#f0a830',
  onlyB: '#2a9d8f',
});

// The travel videos (utils/travelVideos/; 10 Dec 2026, job 8), fixed as the share card's are:
// the red thread between places (the World map's --map-string) and the gold star pressed on
// each place (the medal's gold); a photo's dark wash under its words and the corner mark's
// shadow; the passport's desk (the site's navy, --atlas-night), its pages, their ink and print,
// each cover's leather (the --cover-* tokens) and foil (--foil-gold, --foil-silver, --foil-bronze), and the
// stamps' inks (the passport's: --colour6, --colour7, --colour9, --status-good, light).
export const TRAVEL_VIDEO_COLOURS = Object.freeze({
  string: '#c8102e',
  star: '#e3b53d',
  starEdge: '#8a6a12',
  starShine: '#fff0c2',
  photoBlack: '#000000',
  wash: 'rgba(0, 0, 0, 0.6)',
  clear: 'rgba(0, 0, 0, 0)',
  light: '#ffffff',
  shadow: 'rgba(0, 0, 0, 0.7)',
  desk: '#04295b',
  deskInk: '#fdf8ee',
  page: '#fbf5e6',
  pageEdge: '#d9c9a6',
  pageRule: '#e8dcc0',
  pageInk: '#5b3a1e',
  spine: 'rgba(60, 35, 10, 0.28)',
  turnShade: 'rgba(30, 15, 5, 0.35)',
  covers: Object.freeze({
    BURGUNDY: '#5a1621',
    NAVY: '#14294b',
    BLACK: '#171513',
    GREEN: '#1e3b2a',
    BLUE: '#1b3f86',
    TAN: '#6a4528',
    PINK: '#b3456f',
    PURPLE: '#522a72',
  }),
  foils: Object.freeze({ GOLD: '#d6aa4c', SILVER: '#c2c8d2', BRONZE: '#c8874f' }),
  inks: Object.freeze({
    'text-colour6': '#b91c1c',
    'text-colour7': '#0056b3',
    'text-stamp-purple': '#6b2fa0',
    'text-status-good': '#1f6f4d',
  }),
});

// The print shop (utils/shop/): the white a print file starts on (round a mug's two pictures,
// and behind a picture with see-through parts), and the previews' ground, the white of
// Printful's product photos
export const SHOP_COLOURS = Object.freeze({
  paper: '#ffffff',
});
