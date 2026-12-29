/**
 * The photos around the advert slot after photos[index], nearest first: the one before it, the one
 * after, then outwards, up to `reach` each way (useGalleryOffers' `cardAt` picks a travel offer for
 * the places they were taken).
 */
export function photosAround(photos, index, reach) {
  const around = [];
  for (let step = 0; step < reach; step++) {
    if (photos[index - step]) around.push(photos[index - step]);
    if (photos[index + 1 + step]) around.push(photos[index + 1 + step]);
  }
  return around;
}
