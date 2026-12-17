// The detailed outlines (18 Nov 2026, the user's wish: islands such as the Falklands looked
// jagged zoomed in): utils/map/detailShapes/ has each place to 0.05 map units, where the whole
// map's outlines (countryShapes.js) are simplified to 0.35, made by
// images/src/tools/country-outlines.mjs with the rest. One module per place (about 3.2 MB in
// all, Canada's the biggest at 374 KB), each fetched only when wanted: by the world map for the
// places in view once zoomed in (hooks/useDetailedShapes.js), and for a small place's outline
// on its own (17 Dec 2026, the user's report: Bali in the celebration was a jagged polygon of 9
// points; countryOutline.js). Kept for the visit, shared by both, so a place met on the map is
// never fetched again. The build names their chunks `outline-*` so the installed app doesn't
// fetch them all ahead (vite.config.js).
const LOADERS = Object.fromEntries(
  Object.entries(import.meta.glob('./detailShapes/*.js', { import: 'default' })).map(([file, load]) => [file.match(/([A-Z]{2})\.js$/)[1], load]),
);

// code -> paths, for the visit; code -> the fetch on its way
const kept = {};
const fetching = {};

/** Whether `code` has a detailed outline to fetch. */
export const hasDetailedOutline = (code) => Boolean(LOADERS[code]);

/** `code`'s detailed outline (its paths) when it's been fetched this visit, else null. */
export const keptDetailedOutline = (code) => kept[code] ?? null;

/**
 * Fetches `code`'s detailed outline, once (a second ask shares the fetch on its way): its paths,
 * or null for a place with none. Never fails: offline, or a chunk from an older deploy, it's
 * null, and the next ask tries again.
 */
export function loadDetailedOutline(code) {
  if (kept[code]) return Promise.resolve(kept[code]);
  if (!LOADERS[code]) return Promise.resolve(null);
  fetching[code] ??= LOADERS[code]()
    .then((paths) => {
      kept[code] = paths;
      return paths;
    })
    .catch(() => null)
    .finally(() => {
      delete fetching[code];
    });
  return fetching[code];
}
