import { useEffect, useState } from 'react';
// Hooks
import { loadLandmarks } from '@/hooks/useLandmarks';
import { preloadLandmarkPhotos } from '@/hooks/useLandmarkPhotos';
// Utils
import { countryOf } from '@/utils/map/ukNations';
import { PLAN_TRIP_WORLD, planTripPicture } from '@/utils/trips/planTripPicture';

// The lists the trip planner's picture is chosen from (utils/trips/planTripPicture.js): the
// countries' guides' landmarks and the postcard photos, each its own chunk, fetched the first time
// the planner has a place and kept for the visit (the map never needs them otherwise), and the
// landmark photos' credits, which a country's ticket has usually fetched already. A failed fetch
// is forgotten, so the next try fetches again.
let pending = null;

function loadPictureLists() {
  pending ||= Promise.all([import('@/content/countries/landmarks.generated'), import('@/utils/postcards/postcardPhotos'), preloadLandmarkPhotos()])
    .then(([guides, postcards, photos]) => ({ guides: guides.COUNTRY_LANDMARKS, postcardPhotos: postcards.POSTCARD_PHOTOS, photos }))
    .catch((err) => {
      pending = null;
      throw err;
    });
  return pending;
}

/**
 * The trip planner's picture for a place (`code`: its first stop's), or for none: the world map
 * (PLAN_TRIP_WORLD) with none, or when the place has no photo or the lists can't be fetched; else
 * `{ key, src, webp, avif, alt, credit }`; null while a place's is being chosen. A new place is
 * chosen afresh (the first stop changed).
 */
export default function usePlanTripPicture(code) {
  // The picture chosen, with the place it was chosen for
  const [chosen, setChosen] = useState({ code: null, picture: null });
  useEffect(() => {
    if (!code) return undefined;
    let live = true;
    // A promise from the start, so a list that throws as it's asked for still falls back
    Promise.resolve()
      .then(() => Promise.all([loadPictureLists(), loadLandmarks()]))
      .then(([lists, { inPlace }]) =>
        planTripPicture(inPlace(code), { famous: lists.guides[countryOf(code)] || [], postcardPhotos: lists.postcardPhotos, photos: lists.photos }),
      )
      .catch(() => PLAN_TRIP_WORLD)
      .then((picture) => {
        if (live) setChosen({ code, picture });
      });
    return () => {
      live = false;
    };
  }, [code]);
  if (!code) return PLAN_TRIP_WORLD;
  return chosen.code === code ? chosen.picture : null;
}
