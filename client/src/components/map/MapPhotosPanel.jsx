import React, { useEffect, useState } from 'react';
// Icons
import { FaCameraRetro, FaCloudUploadAlt, FaStamp } from 'react-icons/fa';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
import usePhotoGroups from '@/hooks/usePhotoGroups';
import usePhotoTags from '@/hooks/usePhotoTags';
import useMediaQuery from '@/hooks/useMediaQuery';
// Components
import MapPanel from './MapPanel';
import MapActionButton from './MapActionButton';
import PanelEmptyState from './PanelEmptyState';
import AlbumViewSelect from '@/components/photos/album/AlbumViewSelect';
import AlbumSearchBox from '@/components/photos/album/AlbumSearchBox';
import AlbumActions from '@/components/photos/album/AlbumActions';
import AlbumGallery from '@/components/photos/album/AlbumGallery';
import AlbumDateView from '@/components/photos/album/AlbumDateView';
import AlbumFolderView from '@/components/photos/album/AlbumFolderView';
import AlbumTagView from '@/components/photos/album/AlbumTagView';
// Utils
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';
import { keepAlbumView, keptAlbumView } from '@/utils/photos/photoFolders';
import { addedHeading, addedMonthHeading, photoPlace } from '@/utils/photos/albumLayout';
import { chooseFilter, dropFilter, photoCountWords } from '@/utils/photos/photoSearch';
import { PHONE_QUERY } from '@/utils/layout/phone';

const NO_TRIPS = [];
// Room for the dropdown and the search on the header's row, and for the buttons' words
const ROOMY_HEADER = '(min-width: 1280px) and (min-height: 500px)';
const WORDED_BUTTONS = '(min-width: 1536px) and (min-height: 500px)';
// The newest added: "Today", "Last 7 days"…, or each month added for the oldest first
const addedHeadings = (sort, now) => (sort === 'addedOldest' ? addedMonthHeading : (photo) => addedHeading(photo, now));

/**
 * The map's photo album (the toolbar's "Photo album", 16 Nov 2026, the user's wishes), laid out as
 * the user drew it (17 Dec 2026): on its top row, after its name, a dropdown of the five ways to
 * see it (AlbumViewSelect: Newest added, By date taken, By country, By trip, Search by tag; kept
 * for the visit), the search (AlbumSearchBox: anything the map knows, chosen as a filter of
 * "Search by tag"), and "Play my world" (`onPlay`, once there are photos), an editor's "Add photos"
 * (`onAddPhotos`, the upload panel) and the map's editors' "Slideshows" (`showMapId`: make one,
 * the saved ones) (AlbumActions). Where the row has no room (a laptop, a phone) the buttons are
 * round icons and the dropdown and search go on a row of their own under it, as drawn for a phone.
 * Newest added is the photos alone, under "Today", "Last 7 days" and each month; the other views
 * have their list down the side (AlbumDateView: the years and months; AlbumFolderView: the
 * countries or the trips, `trips` the map's own; AlbumTagView: the tags), the photos of what's
 * chosen beside it, and on a phone the list alone until one is pressed. Every gallery
 * (AlbumGallery) sorts, shows tiles or a list, and chooses photos to play (`onPlay` with the
 * photos), make a slideshow of or tag (`canTag`). A photo opens in the album's own viewer.
 * The panel is always its whole height (MapPanel `tall`); with no photos yet the album's own
 * empty page fills it (with "Add photos" for an editor), its loading page while the first page
 * comes. `photosVersion` goes up when photos change elsewhere, and the lists are fetched again.
 */
function MapPhotosPanel({ photoSource, photosVersion = 0, onAddPhotos = null, onPlay = null, showMapId = null, canTag = false, trips = NO_TRIPS, onClose }) {
  const onPhone = useMediaQuery(PHONE_QUERY);
  const roomy = useMediaQuery(ROOMY_HEADER);
  const worded = useMediaQuery(WORDED_BUTTONS);
  // The newest added's first page: whether there are photos at all (the same list its gallery shows)
  const photos = usePhotoPage({ ...photoSource, ...MAP_PHOTOS });
  const { reload } = photos;
  useEffect(() => {
    if (photosVersion) reload();
  }, [photosVersion, reload]);
  const firstLoad = photos.loading && !photos.photos.length && !photos.error;
  const empty = !photos.photos.length && !photos.loading && !photos.error;
  const filled = firstLoad || empty;

  const [view, setView] = useState(keptAlbumView);
  const chooseView = (next) => {
    setView(next);
    keepAlbumView(next);
  };
  // The search's filters ("Search by tag"), chosen from the search box or the tags
  const [filters, setFilters] = useState([]);
  // Bumped after a change of our own (tagged, renamed): the lists on screen are fetched again
  const [changed, setChanged] = useState(0);
  const version = photosVersion + changed;
  const groups = usePhotoGroups({ ...photoSource, version: photosVersion, enabled: !filled });
  const { tags, loading: tagsLoading, error: tagsError, setTags } = usePhotoTags({ ...photoSource, version, enabled: !filled });

  const tagsChanged = (reply, { renamed, removed } = {}) => {
    if (reply?.tags) setTags(reply.tags);
    if (renamed) setFilters((was) => chooseFilter(was, { kind: 'tag', value: renamed, label: renamed }));
    if (removed) setFilters((was) => dropFilter(was, 'tag'));
    setChanged((n) => n + 1);
  };
  const searchFor = (result) => {
    setFilters((was) => chooseFilter(was, result));
    chooseView('tags');
  };

  const canPlay = Boolean(onPlay) && photos.photos.length > 0;
  const canMakeShows = Boolean(showMapId) && photos.photos.length > 0;
  const total = groups.groups?.total ?? null;
  // What every gallery gets: playing chosen photos, a slideshow of them, tagging them
  const gallery = {
    onPlay,
    showMapId: canMakeShows ? showMapId : null,
    showSource: { ...photoSource, ...MAP_PHOTOS },
    canTag,
    tags: tags ?? [],
    onTagged: tagsChanged,
  };

  const viewPicker = <AlbumViewSelect value={view} onChange={chooseView} />;
  // A phone's box is half a row: a shorter word in it
  const search = <AlbumSearchBox source={photoSource} onChoose={searchFor} placeholder={onPhone ? 'Search…' : 'Search photos…'} />;
  const actions =
    canPlay || onAddPhotos || canMakeShows ? (
      <AlbumActions
        labelled={worded}
        small={onPhone}
        canPlay={canPlay}
        onPlay={onPlay}
        onAddPhotos={onAddPhotos}
        showMapId={canMakeShows ? showMapId : null}
        source={{ ...photoSource, ...MAP_PHOTOS }}
      />
    ) : null;
  const header = filled ? null : roomy ? (
    <div className='grid grid-cols-[auto_minmax(0,13rem)_minmax(8rem,1fr)_auto] items-center gap-3' data-album-header=''>
      <span aria-hidden='true' className='h-8 w-px bg-atlas-gold-muted/60' />
      {viewPicker}
      {search}
      {actions ?? <span />}
    </div>
  ) : (
    actions
  );

  let body;
  if (view === 'taken') {
    body = <AlbumDateView key='taken' groups={groups.groups} loading={groups.loading} error={groups.error} source={photoSource} version={version} onPhone={onPhone} total={total} gallery={gallery} />;
  } else if (view === 'country' || view === 'trip') {
    body = (
      <AlbumFolderView
        key={view}
        kind={view}
        groups={groups.groups}
        loading={groups.loading}
        error={groups.error}
        trips={trips}
        source={photoSource}
        version={version}
        onPhone={onPhone}
        editor={Boolean(onAddPhotos)}
        gallery={gallery}
      />
    );
  } else if (view === 'tags') {
    body = (
      <AlbumTagView
        key='tags'
        source={photoSource}
        tags={tags}
        tagsLoading={tagsLoading}
        tagsError={tagsError}
        filters={filters}
        onFilters={setFilters}
        canTag={canTag}
        onPlay={onPlay}
        onTagsChanged={tagsChanged}
        version={version}
        onPhone={onPhone}
        gallery={gallery}
      />
    );
  } else {
    body = (
      <AlbumGallery
        key='added'
        {...gallery}
        filters={{ ...photoSource, ...MAP_PHOTOS }}
        sortKind='added'
        headingFor={addedHeadings}
        caption={photoPlace}
        version={version}
        note={total ? photoCountWords(total) : null}
      />
    );
  }

  return (
    <MapPanel wide tall fill={filled} scroll={filled} actions={header} actionsGrow={roomy && !filled} compactHeader title='Photo album' onClose={onClose}>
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
        <div className={`grid min-h-0 gap-4 py-4 ${roomy ? 'grid-rows-[minmax(0,1fr)]' : 'grid-rows-[auto_minmax(0,1fr)]'}`} data-album-body='' data-album-view={view}>
          {/* No room on the header's row: the dropdown and the search on a row of their own */}
          {roomy ? null : (
            <div className='grid grid-cols-[minmax(0,13rem)_minmax(0,1fr)] items-center gap-3 phone:grid-cols-2' data-album-controls=''>
              {viewPicker}
              {search}
            </div>
          )}
          {body}
        </div>
      )}
    </MapPanel>
  );
}

export default MapPhotosPanel;
