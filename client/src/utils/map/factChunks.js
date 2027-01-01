// The landmarks' and the landmark models' facts, one chunk per country (2 Jan 2027, the user's
// wish after the build's size check: the first card to open fetched every landmark's words, about
// 200 KB gzip, and every model's, about 140 KB; now only its country's, a few KB). Written by
// images/src/tools/landmark-facts.mjs and model-facts.mjs into utils/map/landmarkFacts/ and
// landmarkModelFacts/, a file per country as utils/map/factsByCountry.js says; each fetched the
// first time a card of that country opens (hooks/useLandmarkFacts.js, useModelFacts.js) and kept
// for the visit, as the detailed outlines are (detailedOutlines.js). The build names their chunks
// `countrymap-*`, so the installed app doesn't fetch them all ahead (vite.config.js).

/** A set of per-country files: `globbed` is import.meta.glob's `./<folder>/*.js`. */
function countryChunks(globbed) {
  const loaders = Object.fromEntries(Object.entries(globbed).map(([file, load]) => [file.match(/([A-Z]{2})\.js$/)[1], load]));
  const kept = {};
  const fetching = {};
  return {
    /** Whether `code` has a file of facts. */
    has: (code) => Boolean(loaders[code]),
    /** `code`'s file (its module) when it's been fetched this visit, else null. */
    kept: (code) => kept[code] ?? null,
    /**
     * Fetches `code`'s file, once (a second ask shares the fetch on its way): its module, or null
     * for a country with none. A failed fetch (offline, a chunk from an older deploy) rejects, and
     * the next ask tries again.
     */
    load(code) {
      if (kept[code]) return Promise.resolve(kept[code]);
      if (!loaders[code]) return Promise.resolve(null);
      fetching[code] ||= loaders[code]().then(
        (module) => {
          kept[code] = module;
          delete fetching[code];
          return module;
        },
        (err) => {
          delete fetching[code];
          throw err;
        },
      );
      return fetching[code];
    },
  };
}

/** Each landmark's own card's words, by country: `LANDMARK_FACTS` by Wikidata item, `TEXT_LICENCE`. */
export const landmarkFactChunks = countryChunks(import.meta.glob('./landmarkFacts/*.js'));

/** Each landmark model's card's words, by country: `MODEL_FACTS` by model id, `TEXT_LICENCE`. */
export const modelFactChunks = countryChunks(import.meta.glob('./landmarkModelFacts/*.js'));
