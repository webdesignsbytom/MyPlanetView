import { NO_SHADOW_MODELS } from './noShadowModels';

/**
 * The pictures the scrapbook page draws a landmark model with, by height (160 and 320), from
 * utils/map/landmarkModels.js: its pictures with no shadow under them (24 Dec 2026, the user's
 * wish: "all the landmark models we use in the scrapbook have to come from this folder with no
 * shadow", assets/map/landmarkModelsNoShadow/), else, while those aren't made yet, its usual
 * ones. Null for no model.
 */
export const modelPictures = (model) => (model ? NO_SHADOW_MODELS[model.id] || model.images : null);
