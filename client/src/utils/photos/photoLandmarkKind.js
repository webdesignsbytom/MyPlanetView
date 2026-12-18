import { landmarkIconKind } from '@/utils/map/landmarkIconKinds';

/**
 * The kind of place a photo's first confirmed landmark is (landmarkIconKinds.js, by its name: a
 * photo's landmarks carry no model id), for its icon; null for a photo with none. The slideshow's
 * end card puts it in a postmark (19 Dec 2026).
 */
export function photoLandmarkKind(photo) {
  const landmark = (photo?.landmarks || []).find((l) => l.confirmed);
  return landmark ? landmarkIconKind({ id: '', name: landmark.name }) : null;
}
