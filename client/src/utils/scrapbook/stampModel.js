// What a place's postage stamp prints (25 Dec 2026, the user: "replace all the stamps with posters
// like that": the travel posters went, each place's stamp is its most famous model on a deep
// shade): its model's picture with no shadow, on a shade picked for the place.
import { famousModel } from '@/utils/map/famousModel';
import { modelPictures } from './modelPictures';
import { stampHash } from './stampHash';

/**
 * The stamps' fields: the four books' deep shades (styles/scrapbook.css), then the site's olive
 * bronze and copper (the user: "use the colours from the row above them and add a couple more
 * like that"). Their variables' names, without the leading --.
 */
export const STAMP_TINTS = ['rose-deep', 'leaf-deep', 'atlas-night', 'atlas-red-top', 'poster-gold-dark', 'atlas-ring'];

/** The place's model to print, `{ url, name }` (its 320 px picture), or null for none. */
export function stampModelFor(code) {
  const model = code ? famousModel(code) : null;
  return model ? { url: modelPictures(model)[320], name: model.name } : null;
}

/**
 * The textures a stamp's field and picture are printed with (styles/scrapbook.css
 * .scrap-postage[data-texture]; 25 Dec 2026, the user: "need more background options for
 * variety. cant just have these horizontal lines on everything").
 */
export const STAMP_TEXTURES = [
  'lines',
  'pinstripe',
  'diagonal',
  'crosshatch',
  'grid',
  'dots',
  'ripples',
  'rays',
  'waves',
  'scales',
  'guilloche',
  'zigzag',
  'plain',
];

/** The place's shade, the same on every page: picked from its code, so neighbours vary. */
export const stampTintFor = (code) => STAMP_TINTS[stampHash(code) % STAMP_TINTS.length];

/** A stamp's texture, by its place's code or its scene's name: picked apart from its shade. */
export const stampTextureFor = (key) => STAMP_TEXTURES[stampHash(`texture:${key}`) % STAMP_TEXTURES.length];

/** The values a place's own stamp is printed with (25 Dec 2026, the user: "do all of them", of "other values than 25"). */
export const STAMP_VALUES = ['5', '10', '15', '25', '50', '1½'];

/** A place's stamp's value, the same on every page: picked from its code, apart from its shade and texture. */
export const stampValueFor = (code) => STAMP_VALUES[stampHash(`value:${code}`) % STAMP_VALUES.length];
