import React, { useEffect, useMemo, useState } from 'react';
// Icons
import { FaCameraRetro, FaCloudUploadAlt, FaPlay, FaStamp } from 'react-icons/fa';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
import usePhotoGroups from '@/hooks/usePhotoGroups';
// Components
import MapPanel from './MapPanel';
import MapActionButton from './MapActionButton';
import PanelEmptyState from './PanelEmptyState';
import PhotoGrid from '@/components/photos/PhotoGrid';
import PhotoAlbumViewer from '@/components/photos/PhotoAlbumViewer';
import PressedChoices from '@/components/photos/PressedChoices';
import PhotoFolderGrid from '@/components/photos/PhotoFolderGrid';
import AlbumFolder from '@/components/photos/AlbumFolder';
import AlbumList from '@/components/photos/AlbumList';
import AlbumSearch from '@/components/photos/AlbumSearch';
import ShareShow from '@/components/shows/ShareShow';
import SavedShows from '@/components/shows/SavedShows';
// Utils
import { countryName } from '@/utils/map/countries';
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';
import { ALBUM_VIEWS, countryFolders, keepAlbumView, keptAlbumView, monthHeading, tripFolders } from '@/utils/photos/photoFolders';

const NO_TRIPS = [];
const VIEW_CHOICES = ALBUM_VIEWS.map((view) => ({ key: view.id, label: view.label }));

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
 * Four ways to see it (15 Dec 2026, the user's wish: "the album should have menus to order photos
 * by date, country, trip"; docs/API.md "Photo folders"): newest added, by date taken under each
 * month, by country (a folder each, and inside one its trips' smaller albums) and by trip (a
 * folder each, `trips` the map's own, and the photos on no trip). The view is kept for the visit.
 * A fifth, "Search by tag" (15 Dec 2026, the user's wish; docs/API.md "Photo tags and search"):
 * the map's tags and a search over everything the map knows (AlbumSearch), with "Play these"
 * (`onPlay({ source, country, title })`); its editors (`canTag`) tag photos and rename or delete tags.
 */
function MapPhotosPanel({ photoSource, photosVersion = 0, onAddPhotos = null, onPlay = null, showMapId = null, canTag = false, trips = NO_TRIPS, onClose }) {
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
  const [view, setView] = useState(keptAlbumView);
  // The folder open in the country or trip view
  const [folder, setFolder] = useState(null);
  const groups = usePhotoGroups({ ...photoSource, version: photosVersion, enabled: view === 'country' || view === 'trip' });
  const folders = useMemo(
    () => (view === 'country' ? countryFolders(groups.groups) : view === 'trip' ? tripFolders(groups.groups, trips) : []),
    [view, groups.groups, trips],
  );
  const chooseView = (next) => {
    setView(next);
    setFolder(null);
    keepAlbumView(next);
  };

  return (
    <MapPanel wide title='Photo album' onClose={onClose} fill={filled}>
      <div className={`grid gap-4 ${filled ? (hasActions ? 'grid-rows-[auto_minmax(0,1fr)]' : 'grid-rows-[minmax(0,1fr)]') : 'content-start'}`}>
      {/* Full width on phones; side by side in the middle of the wide panel elsewhere (15 Dec
          2026, the user's wish), not long red bars */}
      {hasActions ? (
        <div className='grid gap-2 md:grid-flow-col md:justify-center' data-album-actions=''>
          {canPlay ? (
            <MapActionButton onClick={() => onPlay()}>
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
        <>
          <PressedChoices label='Show the photos' name='album-view' options={VIEW_CHOICES} value={view} onChange={chooseView} />
          {/* The buttons apart from the photos: a dashed rule with room either side (15 Dec 2026, the user's wish) */}
          <span aria-hidden='true' data-album-rule='' className='border-t-2 border-dashed border-poster-brown/50' />
          {view === 'tags' ? (
            <AlbumSearch source={photoSource} version={photosVersion} canTag={canTag} onPlay={onPlay} />
          ) : view === 'taken' ? (
            <AlbumList key='taken' filters={{ ...photoSource, ...MAP_PHOTOS, order: 'recent' }} heading={monthHeading} caption={countryOf} version={photosVersion} />
          ) : view === 'country' || view === 'trip' ? (
            folder ? (
              <AlbumFolder
                key={folder.key}
                folder={folder}
                source={photoSource}
                groups={groups.groups}
                trips={trips}
                version={photosVersion}
                backLabel={view === 'country' ? 'All countries' : 'All trips'}
                onBack={() => setFolder(null)}
              />
            ) : (
              <PhotoFolderGrid
                label={view === 'country' ? 'Countries' : 'Trips'}
                folders={folders}
                loading={groups.loading}
                error={groups.error}
                emptyText={view === 'trip' ? 'None of the photos are on a trip yet.' : 'No photos yet.'}
                onOpen={setFolder}
              />
            )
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
              loadOnScroll
              plain
            />
          )}
        </>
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
