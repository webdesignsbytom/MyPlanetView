import { stampHash } from './stampHash';

// The words along the foot of a book's postage stamp (art/StampScene.jsx; 25 Dec 2026, the user:
// "these are not supposed to be country stamps they are just supposed to be cool looking stamps"):
// a real stamp's words, never the country's name. The mountains' for any other scene.
// Every scene (art/StampScene.jsx), by its name: the four books' drawings, then the 30 more (the
// user: "do all 30"), by land and air, by sea, nature, the seasons and classic stamp pictures.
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
};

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
