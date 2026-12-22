import { useEffect, useMemo, useState } from 'react';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
// Utils
import { heroPhotoChoices, pickHeroPhoto } from '@/utils/trips/tripHeroPhoto';

/**
 * A photo for the trip page's top (21 Dec 2026, the user's wish: "a image on the right in the hero
 * taken from the trips photo list, a random one each time"): one of the trip's photos, chosen at
 * random each time the page opens, from the very list the Photos card shows (the same filters, so
 * one request serves both: usePhotoPage's cache shares it). Once chosen it stays for the visit,
 * though the card loads more; chosen again only if it goes (deleted, hidden). Null while there's
 * none. `shareCode` for a trip's share link.
 */
export default function useTripHeroPhoto({ tripId, shareCode = null }) {
  const source = useMemo(() => (shareCode ? { shareCode, display: true } : { tripId, display: true }), [shareCode, tripId]);
  const { photos } = usePhotoPage(source);
  // A client-only page: the visit's own random draw
  const [seed] = useState(() => Math.random());
  const [chosenId, setChosenId] = useState(null);
  const choices = heroPhotoChoices(photos);
  const photo = choices.find((item) => item.id === chosenId) || pickHeroPhoto(choices, seed);
  const photoId = photo?.id ?? null;
  useEffect(() => {
    if (photoId && photoId !== chosenId) setChosenId(photoId);
  }, [photoId, chosenId]);
  return photo;
}
