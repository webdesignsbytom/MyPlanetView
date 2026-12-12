// The daily landmark's models: utils/map/landmarkModels.js (every model, about 1,800 picture
// modules on the dev server) loaded when the game first needs it, never with the page's own
// code, which the build pre-renders. Asked once a visit; a failed load is asked again next time.
let loading = null;

/** Every landmark model (`LANDMARK_MODELS`), loaded once. */
export function loadDailyModels() {
  if (!loading) {
    loading = import('@/utils/map/landmarkModels')
      .then((module) => module.LANDMARK_MODELS)
      .catch((err) => {
        loading = null;
        throw err;
      });
  }
  return loading;
}

/** The model with that id, or null. */
export const modelById = (models, id) => (models || []).find((model) => model.id === id) || null;
