// A place's most famous landmark model, for its postcard (utils/postcards/postcardArt.js) and its
// scrapbook postage stamp (utils/scrapbook/stampModel.js).
import { modelsForPlace } from './celebrationModels';
import { countryOf } from './ukNations';
import { COUNTRY_LANDMARKS } from '@/content/countries/landmarks.generated';

/**
 * The place's most famous model (a UK nation's, region's or pole's own, else its country's), or
 * null: its landmark first in the country's well-known landmarks, as its guide lists them (Mount
 * Fuji for Japan, where every model is drawn at the same smallest size), then the tallest, then
 * by name.
 */
export function famousModel(code) {
  for (const place of [code, countryOf(code)]) {
    const models = modelsForPlace(place, Infinity);
    if (!models.length) continue;
    const fame = new Map((COUNTRY_LANDMARKS[countryOf(place)] || []).map((landmark, i) => [landmark.wikidataId, i]));
    const rank = (model) => fame.get(model.landmark) ?? Infinity;
    return [...models].sort((a, b) => rank(a) - rank(b) || b.size - a.size || a.name.localeCompare(b.name))[0];
  }
  return null;
}
