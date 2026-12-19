import React, { useEffect } from 'react';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
// Components
import PhotoGrid from './PhotoGrid';
// Utils
import { FOR_THE_VISIT } from '@/utils/data/panelCache';

/**
 * One trip's photos in a country's ticket (15 Dec 2026, the user's wish: "if i clicked on vietnam
 * i could find my images for the 2012 trip the 2015 trip and the 2020 trip"): `filters` the
 * country's list narrowed to the trip (or to no trip), each opening in the photo viewer with this
 * list (`onOpenPhoto(photo, { filters })`). `version` going up fetches it again. No cream frame
 * round the photos, as the ticket's album (16 Dec 2026, the user's wish). Once loaded, shown for
 * the whole visit and checked quietly each time, as the ticket's own album (19 Dec 2026).
 */
function CountryTripPhotos({ filters, onOpenPhoto, version = 0, emptyText }) {
  const photos = usePhotoPage({ ...filters, showFor: FOR_THE_VISIT });
  const { reload } = photos;
  useEffect(() => {
    if (version) reload();
  }, [version, reload]);
  return (
    <PhotoGrid
      narrow
      photos={photos.photos}
      loading={photos.loading}
      error={photos.error}
      hasMore={Boolean(photos.nextCursor)}
      onLoadMore={photos.loadMore}
      onOpen={(photo) => onOpenPhoto(photo, { filters })}
      emptyText={emptyText}
      plain
    />
  );
}

export default CountryTripPhotos;
