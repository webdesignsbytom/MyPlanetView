import React from 'react';
// Icons
import { FaCameraRetro } from 'react-icons/fa';
// Components
import ListLoading from '@/components/common/ListLoading';

/**
 * At the foot of the album's photos while the next page loads: the album's own loading stamp (the
 * dashed ring turning round the camera stamp, as AlbumLoading's page), smaller, with its words
 * under it in the page's lettering (17 Dec 2026, the user's wish: "the loading spinner at the
 * bottom of this page should be the custom photo loading spinner"). A status.
 */
function AlbumLoadingMore() {
  return <ListLoading icon={<FaCameraRetro />} words='Loading more photos…' data-album-more-loading='' />;
}

export default AlbumLoadingMore;
