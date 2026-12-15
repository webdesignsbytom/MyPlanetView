import React, { Suspense, lazy, useEffect, useId, useState } from 'react';
// Icons
import { FaPlay, FaTag, FaTimes } from 'react-icons/fa';
// Api
import { searchPhotos } from '@/api/travelApi';
// Hooks
import usePhotoTags from '@/hooks/usePhotoTags';
// Components
import AlbumList from './AlbumList';
import AlbumTagActions from './AlbumTagActions';
import MapActionButton from '@/components/map/MapActionButton';
import TextInput from '@/components/ui/TextInput';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
// Utils
import { countryName } from '@/utils/map/countries';
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';
import {
  PHOTO_SEARCH_MAX,
  SEARCH_DELAY_MS,
  chooseFilter,
  dropFilter,
  filterWords,
  filtersTitle,
  groupResults,
  listFilters,
  photoCountWords,
  resultWords,
  searchShowSource,
  tagFilter,
} from '@/utils/photos/photoSearch';

// "Tag photos" (the album's editors): its dialog's code comes when it's opened
const TagPhotosDialog = lazy(() => import('./TagPhotosDialog'));

const countryOf = (photo) => (photo.countryCode ? countryName(photo.countryCode) : 'No country yet');
const CHIP = 'grid grid-flow-col items-center gap-1 rounded-full border-2 px-3 py-1 text-sm font-semibold';

// What a search finds, asked for a moment after the last key (SEARCH_DELAY_MS), the newest answer kept
function useSearchResults({ mapId = null, shareCode = null }, text) {
  const [state, setState] = useState({ text: '', results: [], loading: false, error: null });
  const words = text.trim();
  useEffect(() => {
    if (!words) return undefined;
    let current = true;
    setState((prev) => ({ ...prev, loading: true, error: null }));
    const timer = window.setTimeout(() => {
      searchPhotos({ mapId, shareCode }, words).then(
        (reply) => current && setState({ text: words, results: reply.results || [], loading: false, error: null }),
        (err) => current && setState({ text: words, results: [], loading: false, error: err.friendlyMessage || 'The search didn’t work. Please try again.' }),
      );
    }, SEARCH_DELAY_MS);
    return () => {
      current = false;
      window.clearTimeout(timer);
    };
  }, [mapId, shareCode, words]);
  return words ? state : { text: '', results: [], loading: false, error: null };
}

/**
 * The photo album's "Search by tag" (docs/API.md "Photo tags and search"; 15 Dec 2026, the user's
 * wish: "we need a search by tag button in here", and the rest of docs/JOBS.md job 11). The map's
 * tags with how many photos have each; a search box that also finds what the map knows (a place, a
 * landmark, a trip, a year, a moment's kind, a One Shot, a caption's words). Choosing one shows
 * those photos, and another narrows them ("France" and "sunset"), each a filter to take off;
 * "Play these" plays them. The map's editors (`canTag`) "Tag photos" (several at once) and rename
 * or delete the tag chosen across the map (AlbumTagActions). Anyone who sees the map searches it,
 * a share link's visitors too; nobody else changes anything. `source` is `{ mapId }` or
 * `{ shareCode }`; `version` goes up when photos change elsewhere.
 */
function AlbumSearch({ source, version = 0, canTag = false, onPlay = null }) {
  const uid = useId();
  const [text, setText] = useState('');
  const [filters, setFilters] = useState([]);
  const [tagging, setTagging] = useState(false);
  // Bumped after a change of our own (tagged, renamed): the list on screen is fetched again
  const [changed, setChanged] = useState(0);
  const { tags, loading: tagsLoading, error: tagsError, setTags } = usePhotoTags({ ...source, version: version + changed });
  const found = useSearchResults(source, text);
  const groups = groupResults(found.results);
  const { country, tripId, search } = listFilters(filters);
  const listSource = { ...source, ...MAP_PHOTOS, ...(country ? { country } : {}), ...(tripId ? { tripId } : {}), ...(search ? { search } : {}) };
  const chosenTag = filters.find((filter) => filter.kind === 'tag')?.value ?? null;
  const chosenTagCount = chosenTag ? (tags ?? []).find((t) => t.tag.toLowerCase() === chosenTag.toLowerCase())?.count : null;

  const choose = (result) => {
    setFilters((prev) => chooseFilter(prev, result));
    setText('');
  };
  const submit = (event) => {
    event.preventDefault();
    if (groups.length) choose(groups[0].results[0]);
  };
  const tagsChanged = (reply, { renamed, removed } = {}) => {
    if (reply?.tags) setTags(reply.tags);
    if (renamed) setFilters((prev) => chooseFilter(prev, { kind: 'tag', value: renamed, label: renamed }));
    if (removed) setFilters((prev) => dropFilter(prev, 'tag'));
    setChanged((n) => n + 1);
  };

  return (
    <div className='grid gap-4' data-album-search=''>
      <form role='search' aria-label='Photo search' onSubmit={submit} className='grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-end'>
        <div className='grid gap-1'>
          <label htmlFor={`${uid}-q`} className='text-sm font-medium'>
            Search the photos
          </label>
          <TextInput
            id={`${uid}-q`}
            type='search'
            value={text}
            onChange={(e) => setText(e.target.value)}
            maxLength={PHOTO_SEARCH_MAX}
            placeholder='A tag, a place, a trip, a year…'
            autoComplete='off'
            spellCheck={false}
          />
        </div>
        {canTag ? (
          <MapActionButton quiet onClick={() => setTagging(true)}>
            <FaTag aria-hidden='true' />
            <span>Tag photos</span>
          </MapActionButton>
        ) : null}
      </form>

      {/* What the search finds, as it's typed */}
      {text.trim() ? (
        <section aria-label='Search results' className='grid gap-3' data-search-results=''>
          {found.loading && !found.results.length ? (
            <div className='grid place-items-center py-2' role='status'>
              <LoadingSpinner />
              <span className='sr-only'>Searching…</span>
            </div>
          ) : found.error ? (
            <p role='alert' className='text-sm text-status-critical'>
              {found.error}
            </p>
          ) : !groups.length ? (
            <p role='status' className='text-sm' data-search-empty=''>
              {`Nothing found for “${text.trim()}”.`}
            </p>
          ) : (
            groups.map((group) => (
              <div key={group.kind} className='grid gap-2'>
                <h3 className='text-sm font-semibold uppercase tracking-wide opacity-80'>{group.heading}</h3>
                <ul className='grid gap-2 sm:grid-cols-2 lg:grid-cols-3'>
                  {group.results.map((result) => (
                    <li key={`${result.kind}:${result.value}`} className='grid'>
                      <button
                        type='button'
                        onClick={() => choose(result)}
                        data-search-result={`${result.kind}:${result.value}`}
                        className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 rounded-md border-2 border-poster-brown/50 px-3 py-2 text-left text-sm hover:border-poster-red/80'
                      >
                        <span className='truncate font-semibold'>{resultWords(result)}</span>
                        <span className='text-xs opacity-80'>{photoCountWords(result.count)}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            ))
          )}
        </section>
      ) : null}

      {/* The filters chosen, each to take off */}
      {filters.length ? (
        <div className='grid gap-3'>
          <ul aria-label='Showing photos with' className='grid grid-flow-row justify-start gap-2 sm:grid-flow-col sm:auto-cols-max'>
            {filters.map((filter) => (
              <li key={filter.kind}>
                <button
                  type='button'
                  onClick={() => setFilters((prev) => dropFilter(prev, filter.kind))}
                  aria-label={`Take off ${filterWords(filter)}`}
                  data-search-filter={filter.kind}
                  className={`${CHIP} border-poster-red bg-poster-paper text-poster-red-deep`}
                >
                  <span>{filterWords(filter)}</span>
                  <FaTimes aria-hidden='true' />
                </button>
              </li>
            ))}
          </ul>
          <div className='grid gap-2 md:grid-flow-col md:justify-start' data-search-actions=''>
            {onPlay ? (
              <MapActionButton onClick={() => onPlay({ source: searchShowSource(source, filters), country, title: filtersTitle(filters) })}>
                <FaPlay aria-hidden='true' />
                <span>Play these</span>
              </MapActionButton>
            ) : null}
            {canTag && chosenTag ? <AlbumTagActions mapId={source.mapId} tag={chosenTag} count={chosenTagCount} onChanged={tagsChanged} /> : null}
            <button type='button' onClick={() => setFilters([])} className='justify-self-start text-sm font-medium underline underline-offset-2'>
              Clear the search
            </button>
          </div>
          <AlbumList key={`${JSON.stringify(filters)}:${changed}`} filters={listSource} caption={countryOf} version={version} emptyText='No photos match all of these.' />
        </div>
      ) : (
        // Nothing chosen: the map's tags, each a way in
        <section aria-labelledby={`${uid}-tags`} className='grid gap-2' data-photo-tags=''>
          <h3 id={`${uid}-tags`} className='text-sm font-semibold uppercase tracking-wide opacity-80'>
            Tags
          </h3>
          {tags?.length ? (
            <ul className='grid grid-flow-row justify-start gap-2 sm:grid-cols-[repeat(auto-fill,minmax(9rem,max-content))]'>
              {tags.map(({ tag, count }) => (
                <li key={tag} className='grid'>
                  <button
                    type='button'
                    onClick={() => setFilters([tagFilter(tag)])}
                    data-photo-tag={tag}
                    className={`${CHIP} border-poster-brown/60 hover:border-poster-red/80`}
                  >
                    <span className='truncate'>{tag}</span>
                    <span className='text-xs font-normal opacity-80'>{count.toLocaleString('en-GB')}</span>
                  </button>
                </li>
              ))}
            </ul>
          ) : tagsLoading ? (
            <div className='grid place-items-center py-2' role='status'>
              <LoadingSpinner />
              <span className='sr-only'>Loading the tags…</span>
            </div>
          ) : tagsError ? (
            <p role='alert' className='text-sm text-status-critical'>
              {tagsError}
            </p>
          ) : (
            <p className='text-sm' data-no-tags=''>
              {canTag
                ? 'No tags yet. Open a photo to tag it, or press “Tag photos” to tag several at once. You can still search for places, trips, years and captions.'
                : 'No tags yet. You can still search for places, trips, years and captions.'}
            </p>
          )}
        </section>
      )}

      {tagging ? (
        <Suspense fallback={null}>
          <TagPhotosDialog
            mapId={source.mapId}
            source={listSource}
            tags={tags ?? []}
            onDone={(reply) => tagsChanged(reply)}
            onClose={() => setTagging(false)}
          />
        </Suspense>
      ) : null}
    </div>
  );
}

export default AlbumSearch;
