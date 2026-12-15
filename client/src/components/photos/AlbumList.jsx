import React, { useEffect, useState } from 'react';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
// Components
import PhotoGrid from './PhotoGrid';
import PhotoAlbumViewer from './PhotoAlbumViewer';

/**
 * One of the photo album's lists (a folder's, or the album by date taken): its photos a page at
 * a time, each opening in the album's own viewer, stepping through this list. `heading(photo)`
 * splits it under headings (the months), `caption(photo)` writes a line under each. `version`
 * going up (photos changed elsewhere) fetches it again. The photos have no cream frame, as the
 * album's own list (16 Dec 2026, the user's wish).
 */
function AlbumList({ filters, heading = null, caption = null, emptyText = 'No photos here yet.', version = 0 }) {
  const photos = usePhotoPage(filters);
  const { reload } = photos;
  useEffect(() => {
    if (version) reload();
  }, [version, reload]);
  const [viewingId, setViewingId] = useState(null);
  const viewing = viewingId ? photos.photos.findIndex((photo) => photo.id === viewingId) : -1;
  return (
    <>
      <PhotoGrid
        wide
        photos={photos.photos}
        loading={photos.loading}
        error={photos.error}
        hasMore={Boolean(photos.nextCursor)}
        onLoadMore={photos.loadMore}
        onOpen={(photo) => setViewingId(photo.id)}
        caption={caption}
        heading={heading}
        emptyText={emptyText}
        loadOnScroll
        plain
      />
      {viewing >= 0 ? (
        <PhotoAlbumViewer
          photos={photos.photos}
          index={viewing}
          onIndex={(i) => setViewingId(photos.photos[i].id)}
          hasMore={Boolean(photos.nextCursor)}
          onLoadMore={photos.loadMore}
          onClose={() => setViewingId(null)}
        />
      ) : null}
    </>
  );
}

export default AlbumList;
