import React from 'react';
// Icons
import { FaCameraRetro } from 'react-icons/fa';
// Components
import PanelEmptyState from '@/components/map/PanelEmptyState';

/**
 * The photo album's empty page: a view, a folder or a search with no photos to show (17 Dec 2026,
 * the user's wish: "make sure all the other container option for the gallery have a similar thing
 * when their are no images"). The album's own empty page (PanelEmptyState, as AlbumLoading is its
 * loading page), filling the room left under the album's buttons, which keeps its whole height
 * (MapPanel `tall`). `name` marks which (`data-album-empty`); `icon`, `title`, `text`, `steps` and
 * `children` (a button) are PanelEmptyState's.
 */
function AlbumEmpty({ name, icon = <FaCameraRetro />, title, text = null, steps = [], children = null }) {
  return (
    <div className='grid' data-album-empty={name}>
      <PanelEmptyState icon={icon} title={title} text={text} steps={steps}>
        {children}
      </PanelEmptyState>
    </div>
  );
}

export default AlbumEmpty;
