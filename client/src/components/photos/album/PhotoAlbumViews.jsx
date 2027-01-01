import React, { useCallback, useMemo, useState } from 'react';
// Hooks
import usePhotoGroups from '@/hooks/usePhotoGroups';
import usePhotoTags from '@/hooks/usePhotoTags';
// Components
import AlbumViewSelect from './AlbumViewSelect';
import AlbumSearchBox from './AlbumSearchBox';
import AlbumGallery from './AlbumGallery';
import AlbumDateView from './AlbumDateView';
import AlbumFolderView from './AlbumFolderView';
import AlbumTagView from './AlbumTagView';
import AlbumUnplacedView from './AlbumUnplacedView';
// Utils
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';
import { ALBUM_VIEW_IDS, UNPLACED_VIEW, albumViewChoices, keepAlbumView, keptAlbumView } from '@/utils/photos/photoFolders';
import { addedHeading, addedMonthHeading, photoPlace } from '@/utils/photos/albumLayout';
import { chooseFilter, dropFilter, photoCountWords } from '@/utils/photos/photoSearch';

const NO_TRIPS = [];
// The newest added: "Today", "Last 7 days"…, or each month added for the oldest first
const addedHeadings = (sort, now) => (sort === 'addedOldest' ? addedMonthHeading : (photo) => addedHeading(photo, now));

/**
 * The photo album's five ways to see the map's photos, shared by the toolbar's "Photo album"
 * (MapPhotosPanel) and the album opened to choose photos (AlbumPickerDialog; 18 Dec 2026, the
 * user's wish: "if it can open the album container we already have in the menu bar that would be
 * great … cutting down on repeated code"). It keeps which view shows (for the visit), the search's
 * filters, the folders and the tags (`enabled`: not while the album has nothing to show), and
 * hands its caller the parts to lay out, `children({ view, viewPicker, search, body })`: the
 * dropdown of views (AlbumViewSelect), the search (AlbumSearchBox, `searchPlaceholder`) and the
 * chosen view (Newest added's AlbumGallery, AlbumDateView, AlbumFolderView with `trips`, or
 * AlbumTagView). Every gallery plays chosen photos (`onPlay`), makes a slideshow of them
 * (`showMapId`) or tags them (`canTag`), where given; `editor` (an editor of the map) words the
 * folders' empty pages for one. `photosVersion` going up fetches the lists again. `adverts`
 * (`{ every, slotKey, mapId }`, the map's): our adverts among every gallery's photos; none in the
 * album opened to choose photos. `onPlacePhoto(photo)` (the map's editors': its photo viewer, where
 * Edit gives a country) adds the "Unplaced photos" section while there are some (2 Jan 2027, the
 * browser test run's finding 16; the user: "add a section on the album for unplaced"): last in the
 * dropdown with their count; without it, or once every photo has a country, the first view shows.
 */
function PhotoAlbumViews({
  photoSource,
  photosVersion = 0,
  enabled = true,
  onPhone = false,
  searchPlaceholder = 'Search photos…',
  trips = NO_TRIPS,
  editor = false,
  onPlay = null,
  showMapId = null,
  canTag = false,
  adverts = null,
  onPlacePhoto = null,
  children,
}) {
  const [chosenView, setView] = useState(keptAlbumView);
  const chooseView = (next) => {
    setView(next);
    keepAlbumView(next);
  };
  // The search's filters ("Search by tag"), chosen from the search box or the tags
  const [filters, setFilters] = useState([]);
  // Bumped after a change of our own (tagged, renamed): the lists on screen are fetched again
  const [changed, setChanged] = useState(0);
  const version = photosVersion + changed;
  const groups = usePhotoGroups({ ...photoSource, version: photosVersion, enabled });
  const { tags, loading: tagsLoading, error: tagsError, setTags } = usePhotoTags({ ...photoSource, version, enabled });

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

  const total = groups.groups?.total ?? null;
  // The unplaced photos' count once the folders are here (null until then, so the section opened
  // from the upload's note stays while they come)
  const unplacedCount = groups.groups ? (groups.groups.unplaced?.count ?? 0) : null;
  const unplacedGone = !onPlacePhoto || unplacedCount === 0;
  const view = chosenView === UNPLACED_VIEW && unplacedGone ? ALBUM_VIEW_IDS[0] : chosenView;
  const tripsById = useMemo(() => new Map(trips.map((trip) => [trip.id, trip])), [trips]);
  const tripName = useCallback((id) => tripsById.get(id)?.title || null, [tripsById]);
  // What every gallery gets: playing chosen photos, a slideshow of them, tagging them
  const gallery = {
    // A row's trip, by name, in the list (AlbumPhotoRow)
    tripName,
    onPlay,
    showMapId,
    showSource: { ...photoSource, ...MAP_PHOTOS },
    canTag,
    tags: tags ?? [],
    onTagged: tagsChanged,
    adverts,
  };

  const viewPicker = <AlbumViewSelect value={view} onChange={chooseView} views={onPlacePhoto ? albumViewChoices(unplacedCount, view) : null} />;
  const search = <AlbumSearchBox source={photoSource} onChoose={searchFor} placeholder={searchPlaceholder} />;

  let body;
  if (view === UNPLACED_VIEW) {
    body = <AlbumUnplacedView key={UNPLACED_VIEW} source={photoSource} count={unplacedCount} version={version} onPlace={onPlacePhoto} gallery={gallery} />;
  } else if (view === 'taken') {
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
        editor={editor}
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

  return children({ view, viewPicker, search, body });
}

export default PhotoAlbumViews;
