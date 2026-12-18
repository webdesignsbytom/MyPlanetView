// The credits page's data, fetched as it opens: the generated photo credits (each its own chunk,
// shared with the map and the guides, which load the same ones) and the landmarks' names from the
// API. Names that can't be fetched don't stop the page: those photos are named from their slugs.
// Hooks
import { preloadLandmarkPhotos } from '@/hooks/useLandmarkPhotos';
import { preloadOneShotPhotos } from '@/hooks/useOneShotPhotos';
import { loadLandmarks } from '@/hooks/useLandmarks';
// Utils
import { creditSections } from './creditSections';

/** Every section of the credits page (creditSections), once its data is here; rejects when a credit list can't be fetched. */
export function loadCredits() {
  return Promise.all([
    preloadLandmarkPhotos(),
    preloadOneShotPhotos(),
    import('@/utils/postcards/postcardPhotos'),
    import('virtual:country-festival-photos'),
    loadLandmarks().then(
      ({ all }) => all,
      () => null,
    ),
  ]).then(([landmarkPhotos, oneShotPhotos, postcards, festivals, landmarks]) =>
    creditSections({ landmarkPhotos, oneShotPhotos, postcards: postcards.POSTCARD_PHOTOS, festivals: festivals.default, landmarks }),
  );
}
