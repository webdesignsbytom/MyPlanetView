import React from 'react';
// Icons
import { FaCameraRetro } from 'react-icons/fa';
// Components
import IconStamp from '@/components/common/IconStamp';

/**
 * At the foot of the album's photos while the next page loads: the album's own loading stamp (the
 * dashed ring turning round the camera stamp, as AlbumLoading's page), smaller, with its words
 * under it in the page's lettering (17 Dec 2026, the user's wish: "the loading spinner at the
 * bottom of this page should be the custom photo loading spinner"). A status.
 */
function AlbumLoadingMore() {
  return (
    <div role='status' data-album-more-loading='' className='grid justify-items-center gap-2 py-3'>
      <span className='grid w-16'>
        <IconStamp icon={<FaCameraRetro />} busy />
      </span>
      <p className='-rotate-1 font-travel text-lg uppercase leading-tight tracking-wide text-poster-red-deep'>Loading more photos…</p>
    </div>
  );
}

export default AlbumLoadingMore;
