// Which country's file holds a landmark's or a landmark model's facts (2 Jan 2027, the user's wish
// after the build's size check: a card fetches only its own country's words, a few KB, not every
// landmark's, about 200 KB gzip each set). The tools that write them (images/src/tools/
// landmark-facts.mjs, model-facts.mjs) and the cards that read them (hooks/useLandmarkFacts.js,
// useModelFacts.js) both go by these, so they always agree. Free of the @ alias: the tools import it.

/** The file of what has no country: a model on no country's map (the magnetic poles). */
export const NO_COUNTRY = 'ZZ';

/** A landmark's facts are in its country's file (`countryCode`, as the seed and the API give it). */
export const landmarkFactsCountry = (landmark) => landmark?.countryCode || NO_COUNTRY;

/** A model's facts are in its first map's file (`maps`, utils/map/landmarkModels.js). */
export const modelFactsCountry = (model) => model?.maps?.[0] || NO_COUNTRY;
