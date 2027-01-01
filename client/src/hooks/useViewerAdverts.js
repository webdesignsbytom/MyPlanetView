import { useState } from 'react';
// Utils
import { photosAround } from '@/utils/photos/photosAround';

/**
 * Our advert between the photos of a viewer stepping through a gallery's list (PhotoViewer and
 * full screen's PhotoAlbumViewer; docs/adverts/PLACEMENTS.md, the user's plan, 29 Dec 2026: "at
 * the same spots as its gallery: flicking past the 12th photo, the 24th…"). `adverts` is the
 * gallery's useGalleryOffers (`{ every, cardAt }`; null for someone paying, and none then). Next
 * from the 12th photo shows the advert in the photo's place, Next again the 13th; Previous from the
 * 13th shows it too, and Previous again the 12th. Only our own: a slot a travel offer fills is
 * passed by. `photos` the list, `index` the photo on show, `onIndex(i)` moves to another. Gives
 * `{ advert, step(by) }`: the card on show (null for a photo) and the step for Previous and Next.
 */
export default function useViewerAdverts({ adverts, photos, index, onIndex }) {
  // The photo the advert on show comes after
  const [after, setAfter] = useState(null);
  // Moved to another photo some other way (full screen, the gallery): the advert goes
  if (after !== null && after !== index) setAfter(null);
  const every = adverts?.every ?? null;
  const cardAfter = (at) => {
    if (!every || at < 0 || (at + 1) % every !== 0 || !photos[at + 1]) return null;
    const card = adverts.cardAt((at + 1) / every - 1, photosAround(photos, at, every));
    return card?.house ? card : null;
  };
  const advert = after !== null && after === index ? cardAfter(index) : null;
  const step = (by) => {
    if (advert) {
      setAfter(null);
      if (by > 0) onIndex(index + 1);
      return;
    }
    if (by > 0 && cardAfter(index)) {
      setAfter(index);
      return;
    }
    if (by < 0 && cardAfter(index - 1)) {
      onIndex(index - 1);
      setAfter(index - 1);
      return;
    }
    onIndex(index + by);
  };
  return { advert, step };
}
