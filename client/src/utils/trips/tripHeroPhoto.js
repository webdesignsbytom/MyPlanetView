// The trip page's top's photo (components/trips/TripHeader.jsx; 21 Dec 2026, the user's wish:
// "this page should have a image on the right in the hero taken from the trips photo list, a
// random one each time"). Pure.

/** The trip's photos that can stand at its top: pictures with a copy to show, never a video or a hidden one. */
export const heroPhotoChoices = (photos = []) => photos.filter((photo) => photo && photo.kind !== 'VIDEO' && !photo.hidden && (photo.displayUrl || photo.thumbUrl));

/** One of them by `seed` (0 to 1, the visit's Math.random()), or null with none. */
export function pickHeroPhoto(choices, seed) {
  if (!choices.length) return null;
  const at = Math.min(choices.length - 1, Math.max(0, Math.floor(seed * choices.length)));
  return choices[at];
}
