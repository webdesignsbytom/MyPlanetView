import { stampHash } from './stampHash';

// The words along the foot of a book's postage stamp (art/StampScene.jsx; 25 Dec 2026, the user:
// "these are not supposed to be country stamps they are just supposed to be cool looking stamps"):
// a real stamp's words, never the country's name. The mountains' for any other scene.
// Every scene (art/StampScene.jsx), by its name: the four books' drawings, then the 30 more (the
// user: "do all 30"), by land and air, by sea, nature, the seasons and classic stamp pictures,
// then 30 more again, by land, sea and air, animals, places and classic things.
export const SCENE_CAPTIONS = {
  mountains: 'Postage',
  balloon: 'Air mail',
  star: 'Par avion',
  camera: 'Postage',
  train: 'Rail post',
  plane: 'Air mail',
  airship: 'Par avion',
  seaplane: 'Air mail',
  car: 'Road trip',
  bicycle: 'By bike',
  'cable-car': 'Alpine post',
  lighthouse: 'Coast post',
  'tall-ship': 'Sea mail',
  liner: 'Bon voyage',
  whale: 'Ocean post',
  turtle: 'Reef post',
  'rowing-boat': 'Postage',
  'palm-island': 'Island post',
  desert: 'Desert mail',
  waterfall: 'Postage',
  volcano: 'Postage',
  aurora: 'Night post',
  campfire: 'Camp post',
  rainbow: 'Postage',
  winter: 'Winter post',
  spring: 'Spring post',
  summer: 'Summer post',
  autumn: 'Autumn post',
  compass: 'Postage',
  globe: 'World post',
  suitcase: 'Bon voyage',
  passport: 'Postage',
  'post-horn': 'Poste',
  'treasure-map': 'Explorer',
  // 30 more again (25 Dec 2026, the user: "do all of them")
  'paddle-steamer': 'River post',
  tram: 'City post',
  'camper-van': 'Open road',
  gondola: 'Canal post',
  'dog-sled': 'Sled post',
  rocket: 'Space post',
  regatta: 'Regatta',
  pigeon: 'Pigeon post',
  penguins: 'Ice post',
  flamingos: 'Lagoon post',
  hummingbird: 'Garden post',
  owl: 'Night owl',
  giraffe: 'Safari post',
  'deep-sea': 'Deep sea',
  stork: 'Special delivery',
  windmill: 'Country post',
  terraces: 'Harvest',
  lanterns: 'Festival',
  fireworks: 'Celebration',
  castle: 'Castle post',
  bridge: 'Crossing',
  harbour: 'Harbour post',
  vineyard: 'Vintage',
  iceberg: 'Glacier post',
  observatory: 'Star gazer',
  'letter-box': 'Letter post',
  sealed: 'Sealed',
  quill: 'Letters',
  telescope: 'Navigator',
  'ship-in-bottle': 'Keepsake',
};

/**
 * The stamp itself, for the scenes that aren't the usual upright 25 (25 Dec 2026, the user: "do
 * all of them", of the ideas for the stamps' own changes, then "do more of the different shape
 * ones"): `shape` a triangle (point up or down), a diamond, round, an oval, a hexagon, an octagon,
 * tall, wide (the panoramas), square or a block of four with one picture across it; `value` other than 25; `overprint` a
 * printed bar's words across the picture; `cancelled` wavy lines and a ring postmark over it;
 * `gold` printed in gold. Hand-picked, so each suits its picture.
 */
export const SCENE_LOOKS = {
  // Triangles, point up: sails, a rocket, a volcano, a tent, a lighthouse's beam
  regatta: { shape: 'triangle' },
  rocket: { shape: 'triangle', value: '50' },
  volcano: { shape: 'triangle' },
  campfire: { shape: 'triangle', value: '10' },
  'tall-ship': { shape: 'triangle', value: '15' },
  lighthouse: { shape: 'triangle' },
  // Point down: the wide sky at the top
  aurora: { shape: 'triangle-down' },
  airship: { shape: 'triangle-down', value: '10' },
  rainbow: { shape: 'triangle-down', value: '5' },
  // Diamonds
  hummingbird: { shape: 'diamond', value: '10' },
  stork: { shape: 'diamond', value: '1½' },
  lanterns: { shape: 'diamond' },
  compass: { shape: 'diamond', value: '5' },
  plane: { shape: 'diamond', value: '50' },
  spring: { shape: 'diamond' },
  // Round: a globe, a moon, a seal, the sun
  globe: { shape: 'round' },
  observatory: { shape: 'round', value: '50' },
  owl: { shape: 'round' },
  sealed: { shape: 'round', value: '1½', gold: true },
  whale: { shape: 'round' },
  summer: { shape: 'round', value: '15' },
  turtle: { shape: 'round', value: '10' },
  // A porthole on the deep
  'deep-sea': { shape: 'round', value: '50' },
  // Ovals, like a cameo
  giraffe: { shape: 'oval' },
  quill: { shape: 'oval', value: '5' },
  windmill: { shape: 'oval', value: '10' },
  autumn: { shape: 'oval' },
  balloon: { shape: 'oval', value: '15' },
  // Hexagons, like a snowflake
  winter: { shape: 'hexagon', value: '10' },
  iceberg: { shape: 'hexagon', value: '50' },
  penguins: { shape: 'hexagon', value: '15' },
  desert: { shape: 'hexagon' },
  star: { shape: 'hexagon', value: '5' },
  // Octagons
  passport: { shape: 'octagon' },
  'post-horn': { shape: 'octagon', overprint: 'Express', value: '1½' },
  gondola: { shape: 'octagon', value: '15' },
  vineyard: { shape: 'octagon' },
  // Tall ones, for something tall
  waterfall: { shape: 'tall' },
  'cable-car': { shape: 'tall', value: '10' },
  flamingos: { shape: 'tall' },
  // Wide ones, for the panoramas
  bridge: { shape: 'wide' },
  fireworks: { shape: 'wide', gold: true },
  terraces: { shape: 'wide', value: '15' },
  train: { shape: 'wide', cancelled: true },
  liner: { shape: 'wide', value: '50' },
  'camper-van': { shape: 'wide' },
  'rowing-boat': { shape: 'wide' },
  'paddle-steamer': { shape: 'wide', cancelled: true },
  bicycle: { shape: 'wide', value: '5' },
  // Square
  car: { shape: 'square', cancelled: true, value: '5' },
  seaplane: { shape: 'square', overprint: '1931' },
  telescope: { shape: 'square' },
  camera: { shape: 'square', value: '15' },
  suitcase: { shape: 'square', cancelled: true, value: '15' },
  // Blocks of four, one picture across them
  castle: { shape: 'block', value: '50' },
  harbour: { shape: 'block', value: '10' },
  'palm-island': { shape: 'block', value: '25' },
  // The upright ones with something of their own
  pigeon: { overprint: 'Air mail', value: '10' },
  tram: { overprint: '1925', value: '10' },
  'letter-box': { cancelled: true, value: '1½' },
  'ship-in-bottle': { gold: true, value: '50' },
  'treasure-map': { gold: true },
  'dog-sled': { value: '10' },
};

/** Every shape a stamp comes in: the usual upright one first. */
export const STAMP_SHAPES = ['upright', 'wide', 'tall', 'square', 'triangle', 'triangle-down', 'diamond', 'round', 'oval', 'hexagon', 'octagon', 'block'];

/** A scene's stamp: its shape, value, overprint, cancelling and gold (the usual for the rest). */
export const sceneLook = (name) => ({ shape: 'upright', value: '25', overprint: null, cancelled: false, gold: false, ...SCENE_LOOKS[name] });

/** Every scene's name, the four books' first. */
export const SCENE_NAMES = Object.keys(SCENE_CAPTIONS);

/** The words for a scene's stamp. */
export const sceneCaption = (name) => SCENE_CAPTIONS[name] || SCENE_CAPTIONS.mountains;

/**
 * A country page's scene: one of every scene, picked for the country, the same on every visit
 * and in every book (25 Dec 2026, the user: "yes pick a random one per country"). The book's own
 * (`fallback`, utils/scrapbook/scrapbookDesigns.js `postage`) for a page with no country.
 */
export const sceneForPlace = (code, fallback = 'mountains') => (code ? SCENE_NAMES[stampHash(`scene:${code}`) % SCENE_NAMES.length] : fallback);
