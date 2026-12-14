import React, { useEffect, useState } from 'react';
// Icons
import { FaCameraRetro, FaCloudUploadAlt, FaPlay, FaStamp } from 'react-icons/fa';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
// Components
import MapPanel from './MapPanel';
import MapActionButton from './MapActionButton';
import PanelEmptyState from './PanelEmptyState';
import PhotoGrid from '@/components/photos/PhotoGrid';
import PhotoAlbumViewer from '@/components/photos/PhotoAlbumViewer';
import ShareShow from '@/components/shows/ShareShow';
import SavedShows from '@/components/shows/SavedShows';
// Utils
import { countryName } from '@/utils/map/countries';
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';

// Under each photo: where it was taken
const countryOf = (photo) => (photo.countryCode ? countryName(photo.countryCode) : 'No country yet');

/**
 * The map's photo album (the toolbar's "Photo album", 16 Nov 2026, the user's wishes): every
 * photo and video on the map in the order they were added, newest first, a page at a time,
 * each with its country written under it. One opens in the album's own viewer, full screen,
 * just the picture and its title, stepping through the album (PhotoAlbumViewer): "a fun
 * album", with nothing to edit (that's the country panels and the trip pages). Viewers see
 * what they may (no hidden ones). An editor's "Add photos" at the top opens the upload panel
 * (`onAddPhotos`), and "Play my world" (`onPlay`, once there are photos; the toolbar's own stamp
 * until 24 Nov 2026, the user's wish: a shorter bar) plays the whole map's slideshow over it.
 * `photosVersion` goes up when photos change elsewhere (an upload, an edit, a delete), and the
 * list is fetched again. `showMapId` (the map's editors) adds "Make a slideshow" of photos
 * chosen from the album (ShareShow; 25 Nov 2026), and "Saved slideshows", the map's saved ones
 * to play again or share (SavedShows; 27 Nov 2026, the user's wish).
 * With no photos yet, a passport page waiting for its first stamp (PanelEmptyState, as the
 * timeline's; 14 Dec 2026, the user's wish: a line of text in an empty album looked bare) says
 * what goes here, and an editor's "Add photos" is on it instead of above it.
 */
function MapPhotosPanel({ photoSource, photosVersion = 0, onAddPhotos = null, onPlay = null, showMapId = null, onClose }) {
  const photos = usePhotoPage({ ...photoSource, ...MAP_PHOTOS });
  const { reload } = photos;
  // The photo showing in the viewer, by id (its place moves if the list reloads)
  const [viewingId, setViewingId] = useState(null);
  const viewing = viewingId ? photos.photos.findIndex((photo) => photo.id === viewingId) : -1;

  useEffect(() => {
    if (photosVersion) reload();
  }, [photosVersion, reload]);
  // Something to play: the slideshow of an empty map would show nothing
  const canPlay = Boolean(onPlay) && photos.photos.length > 0;
  const canShareShow = Boolean(showMapId) && photos.photos.length > 0;
  // The first page on its way: a passport page in the middle of the panel says so (27 Nov 2026,
  // the user's wish: a small spinner at the top looked bad); the grid's own spinner is for more
  const firstLoad = photos.loading && !photos.photos.length && !photos.error;
  // No photos at all: the empty page fills the panel, with "Add photos" on it
  const empty = !photos.photos.length && !photos.loading && !photos.error;
  const hasActions = !empty && (canPlay || Boolean(onAddPhotos) || canShareShow);
  const filled = firstLoad || empty;

  return (
    <MapPanel wide title='Photo album' onClose={onClose} fill={filled}>
      <div className={`grid gap-4 ${filled ? (hasActions ? 'grid-rows-[auto_minmax(0,1fr)]' : 'grid-rows-[minmax(0,1fr)]') : 'content-start'}`}>
      {/* Full width on phones; side by side at the start of the wide panel elsewhere, not long red bars */}
      {hasActions ? (
        <div className='grid gap-2 md:grid-flow-col md:justify-start' data-album-actions=''>
          {canPlay ? (
            <MapActionButton onClick={onPlay}>
              <FaPlay aria-hidden='true' />
              <span>Play my world</span>
            </MapActionButton>
          ) : null}
          {onAddPhotos ? <MapActionButton onClick={onAddPhotos}>Add photos</MapActionButton> : null}
          {canShareShow ? <ShareShow inMapPanel mapId={showMapId} source={{ ...photoSource, ...MAP_PHOTOS }} /> : null}
          {canShareShow ? <SavedShows mapId={showMapId} /> : null}
        </div>
      ) : null}
      {firstLoad ? (
        <PanelEmptyState busy icon={<FaCameraRetro />} title='Opening the album…' />
      ) : empty ? (
        <PanelEmptyState
          icon={<FaCameraRetro />}
          title={onAddPhotos ? 'Your album starts here' : 'No photos yet'}
          text={
            onAddPhotos
              ? 'Every photo and video on your map lands here, newest first, with the country it was taken in.'
              : 'When photos are added to this map, they show here, newest first.'
          }
          steps={
            onAddPhotos
              ? [
                  { icon: <FaCloudUploadAlt />, text: 'Add photos from your phone or computer. One with its location finds its own country.' },
                  { icon: <FaStamp />, text: 'A photo taken at a landmark can stamp your passport.' },
                ]
              : []
          }
        >
          {onAddPhotos ? <MapActionButton onClick={onAddPhotos}>Add photos</MapActionButton> : null}
        </PanelEmptyState>
      ) : (
        <PhotoGrid
          wide
          photos={photos.photos}
          loading={photos.loading}
          error={photos.error}
          hasMore={Boolean(photos.nextCursor)}
          onLoadMore={photos.loadMore}
          onOpen={(photo) => setViewingId(photo.id)}
          caption={countryOf}
        />
      )}
      </div>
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
    </MapPanel>
  );
}

export default MapPhotosPanel;
