// The credits pages' data, fetched as the first of them opens: the generated photo credits (each
// its own chunk, shared with the map and the guides, which load the same ones) and the landmarks'
// names from the API. Names that can't be fetched don't stop the page: those photos are named from
// their slugs.
// Hooks
import { preloadLandmarkPhotos } from '@/hooks/useLandmarkPhotos';
import { preloadOneShotPhotos } from '@/hooks/useOneShotPhotos';
import { loadLandmarks } from '@/hooks/useLandmarks';
// Utils
import { creditSections, withCovers } from './creditSections';

// The credits once loaded, kept for the visit (1 Jan 2027, when the credits became a page per
// section and per country): a move between their pages draws at once, and each card's random
// photo stays the same while the visitor goes back and forth
let kept = null;

/** The credits if they've been loaded on this visit, else null. */
export const keptCredits = () => kept;

/** Forgets the kept credits (for tests). */
export const forgetCredits = () => {
  kept = null;
};

/**
 * Every section of the credits pages (creditSections), each with its random cover photos
 * (withCovers), once its data is here; rejects when a credit list can't be fetched. Kept for the
 * visit, but not when the landmarks' names couldn't be fetched, so the next page tries again.
 */
export function loadCredits() {
  if (kept) return Promise.resolve(kept);
  return Promise.all([
    preloadLandmarkPhotos(),
    preloadOneShotPhotos(),
    import('@/utils/postcards/postcardPhotos'),
    import('virtual:country-festival-photos'),
    loadLandmarks().then(
      ({ all }) => all,
      () => null,
    ),
  ]).then(([landmarkPhotos, oneShotPhotos, postcards, festivals, landmarks]) => {
    const sections = withCovers(
      creditSections({ landmarkPhotos, oneShotPhotos, postcards: postcards.POSTCARD_PHOTOS, festivals: festivals.default, landmarks }),
    );
    if (landmarks) kept = sections;
    return sections;
  });
}
