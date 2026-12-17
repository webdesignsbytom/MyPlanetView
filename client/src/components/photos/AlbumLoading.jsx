import React from 'react';
// Icons
import { FaCameraRetro } from 'react-icons/fa';
// Components
import PanelEmptyState from '@/components/map/PanelEmptyState';

/**
 * The photo album's loading page (PanelEmptyState `busy`: a dashed ring turning round the camera
 * stamp, over faint passport stamps), the one it opens with, for every wait inside it too: a view
 * or a folder's photos, the folders, the tags (17 Dec 2026, the user's wish: "if i change tab or
 * filter and it has to go through a loading screen. it should use the custom album loading
 * spinner"). It fills the room left in the album under its buttons, which keeps its whole height
 * (MapPanel `tall`). `title` says what's on its way.
 */
function AlbumLoading({ title = 'Loading the photos…' }) {
  return <PanelEmptyState busy icon={<FaCameraRetro />} title={title} />;
}

export default AlbumLoading;
