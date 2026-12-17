import React, { Suspense, lazy, useId, useState } from 'react';
// Icons
import { FaCameraRetro, FaPlay, FaPlus, FaSearch, FaTag, FaTags, FaTimes } from 'react-icons/fa';
// Components
import PanelEmptyState from '@/components/map/PanelEmptyState';
import AlbumLoading from '@/components/photos/AlbumLoading';
import AlbumEmpty from '@/components/photos/AlbumEmpty';
import AlbumTagActions from '@/components/photos/AlbumTagActions';
import AlbumSidebar from './AlbumSidebar';
import AlbumGallery from './AlbumGallery';
import TagIcon from './TagIcon';
import { ALBUM_PILL, ALBUM_QUIET_PILL } from './AlbumActions';
// Utils
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';
import { photoPlace } from '@/utils/photos/albumLayout';
import { dropFilter, filterWords, filtersTitle, listFilters, photoCountWords, searchShowSource, tagFilter } from '@/utils/photos/photoSearch';

// "Tag photos" (the album's editors): its dialog's code comes when it's opened
const TagPhotosDialog = lazy(() => import('@/components/photos/TagPhotosDialog'));

const NO_TAGS_TEXT = 'When this map’s photos are tagged, the tags show here. The search above already finds places, trips, years and captions.';
const TAGGING_STEPS = [
  { icon: <FaTag />, text: 'Press “Tag photos” to give several photos a tag at once: sunset, food, family.' },
  { icon: <FaCameraRetro />, text: 'Or choose photos in any of the album’s views and tag them, or open one on a country’s ticket.' },
  { icon: <FaSearch />, text: 'The search above already finds places, trips, years and captions.' },
];
// The filters chosen match no photo
const NOTHING_MATCHES = (
  <AlbumEmpty name='search' icon={<FaSearch />} title='Nothing matches' text='No photos have all of these. Take one off above, or clear the search.' />
);
// A tag down a phone's chips: chosen, burgundy
const CHIP = 'grid cursor-pointer grid-flow-col items-center gap-1.5 whitespace-nowrap rounded-full border px-3 py-1.5 text-sm font-semibold transition motion-reduce:transition-none';
const CHIP_UP = 'border-atlas-gold-muted bg-atlas-raised text-atlas-cream hover:border-atlas-gold';
const CHIP_ON = 'border-atlas-gold bg-linear-to-b from-(--atlas-red-top) to-(--atlas-red) text-atlas-cream';
// A filter over the photos: a tag by its name alone, as drawn ("Mountains"); the others say what
// they are ("Country: Italy")
const shownFilter = (filter) => (filter.kind === 'tag' ? filter.label : filterWords(filter));

/**
 * The photo album's "Search by tag" (docs/API.md "Photo tags and search"; 17 Dec 2026, the user's
 * redesign): the map's tags down the side, each with its icon and how many photos have it, "All
 * tags" first (no tag chosen) and an editor's "Tag photos" under them; on a phone a row of chips.
 * The search at the album's top adds its finds as filters (`filters`, `onFilters`: the panel's, a
 * place, a trip, a year, words…), each taken off with its cross, the photos they all have beside
 * them, with "Play these" (`onPlay`) and, a tag chosen, its editors' rename and delete
 * (AlbumTagActions; `onTagsChanged(reply, { renamed, removed })`). With nothing chosen the album's
 * page says what to do; with no tags yet, how to tag them. `tags` the map's (usePhotoTags), `source`
 * `{ mapId }` or `{ shareCode }`; `gallery` is what every gallery gets.
 */
function AlbumTagView({ source, tags = null, tagsLoading = false, tagsError = null, filters, onFilters, canTag = false, onPlay = null, onTagsChanged, version = 0, onPhone = false, gallery }) {
  const uid = useId();
  const [tagging, setTagging] = useState(false);
  const { country, tripId, search } = listFilters(filters);
  const listSource = { ...source, ...MAP_PHOTOS, ...(country ? { country } : {}), ...(tripId ? { tripId } : {}), ...(search ? { search } : {}) };
  const chosenTag = filters.find((filter) => filter.kind === 'tag')?.value ?? null;
  const chosenTagCount = chosenTag ? (tags ?? []).find((t) => t.tag.toLowerCase() === chosenTag.toLowerCase())?.count : null;
  const sameTag = (tag) => Boolean(chosenTag) && tag.toLowerCase() === chosenTag.toLowerCase();
  const chooseTag = (tag) => onFilters((was) => (tag ? [...dropFilter(was, 'tag'), tagFilter(tag)] : dropFilter(was, 'tag')));
  const tagButton = canTag ? (
    <button type='button' onClick={() => setTagging(true)} className={onPhone ? `${CHIP} ${CHIP_UP}` : `${ALBUM_QUIET_PILL} justify-self-start`} data-tag-photos=''>
      <FaPlus aria-hidden='true' className='text-xs' />
      <span>Tag photos</span>
    </button>
  ) : null;

  // The map's tags: down the side, or a phone's chips
  let tagList = null;
  if (tags?.length) {
    tagList = onPhone ? (
      <ul aria-label='Tags' className='grid auto-cols-max grid-flow-col gap-2 overflow-x-auto pb-1' data-photo-tags=''>
        {tags.map(({ tag, count }) => (
          <li key={tag} className='grid'>
            <button type='button' aria-pressed={sameTag(tag)} onClick={() => chooseTag(sameTag(tag) ? null : tag)} data-photo-tag={tag} className={`${CHIP} ${sameTag(tag) ? CHIP_ON : CHIP_UP}`}>
              <span>{tag}</span>
              <span className='text-xs font-normal opacity-80'>{count.toLocaleString('en-GB')}</span>
            </button>
          </li>
        ))}
        {tagButton ? <li className='grid'>{tagButton}</li> : null}
      </ul>
    ) : (
      <div className='grid content-start gap-4' data-photo-tags=''>
        <AlbumSidebar
          name='tags'
          label='Tags'
          rows={[
            { key: '', label: 'All tags', icon: <FaTags />, current: !chosenTag, onSelect: () => chooseTag(null), data: { 'data-all-tags': '' } },
            ...tags.map(({ tag, count }) => ({
              key: tag,
              label: tag,
              sub: photoCountWords(count),
              icon: <TagIcon tag={tag} />,
              current: sameTag(tag),
              onSelect: () => chooseTag(tag),
              data: { 'data-photo-tag': tag },
            })),
          ]}
        />
        {tagButton}
      </div>
    );
  }

  let main;
  if (filters.length) {
    main = (
      <AlbumGallery
        key={JSON.stringify(filters)}
        {...gallery}
        filters={listSource}
        sortKind='taken'
        caption={photoPlace}
        version={version}
        empty={NOTHING_MATCHES}
        back={{ label: 'Clear the search', onBack: () => onFilters([]) }}
        playTitle={filtersTitle(filters)}
        beforeGrid={
          onPlay || (canTag && chosenTag) ? (
            <div className='grid gap-2 md:grid-flow-col md:justify-start' data-search-actions=''>
              {onPlay ? (
                <button type='button' onClick={() => onPlay({ source: searchShowSource(source, filters), country, title: filtersTitle(filters) })} className={`${ALBUM_PILL} justify-self-start`}>
                  <FaPlay aria-hidden='true' className='text-sm' />
                  <span>Play these</span>
                </button>
              ) : null}
              {canTag && chosenTag ? <AlbumTagActions mapId={source.mapId} tag={chosenTag} count={chosenTagCount} onChanged={onTagsChanged} /> : null}
            </div>
          ) : null
        }
      >
        <ul aria-label='Showing photos with' className='grid grid-flow-row justify-start gap-2 sm:grid-flow-col sm:auto-cols-max'>
          {filters.map((filter) => (
            <li key={filter.kind} className='grid'>
              <button
                type='button'
                onClick={() => onFilters((was) => dropFilter(was, filter.kind))}
                aria-label={`Take off ${shownFilter(filter)}`}
                data-search-filter={filter.kind}
                className='grid cursor-pointer grid-cols-[minmax(0,1fr)_auto] items-center gap-2.5 text-left text-2xl leading-tight text-atlas-title phone:text-xl'
              >
                <span className='truncate'>{shownFilter(filter)}</span>
                <span aria-hidden='true' className='grid size-7 place-items-center rounded-full border border-atlas-gold-muted text-xs text-atlas-cream'>
                  <FaTimes />
                </span>
              </button>
            </li>
          ))}
        </ul>
      </AlbumGallery>
    );
  } else if (tags?.length) {
    // Tags, none chosen: what to do, filling the room
    main = (
      <div className='grid' data-tag-help=''>
        <PanelEmptyState
          titleId={`${uid}-help`}
          icon={<FaTags />}
          title={canTag ? 'Your tags' : 'Tags on this map'}
          text={onPhone ? 'Press a tag to see its photos, or search above for a place, a trip or a year.' : 'Press a tag on the left to see its photos, or search above for a place, a trip or a year.'}
        />
      </div>
    );
  } else if (tagsLoading) {
    main = <AlbumLoading title='Loading the tags…' />;
  } else if (tagsError) {
    main = (
      <p role='alert' className='text-sm text-status-critical'>
        {tagsError}
      </p>
    );
  } else {
    main = (
      <div className='grid' data-no-tags=''>
        <PanelEmptyState
          icon={<FaTags />}
          title={canTag ? 'Tag your photos' : 'No tags yet'}
          text={canTag ? 'Tags are your own words for your photos. Each one shows here, a press away from its photos.' : NO_TAGS_TEXT}
          steps={canTag ? TAGGING_STEPS : []}
        >
          {tagButton}
        </PanelEmptyState>
      </div>
    );
  }

  const dialog = tagging ? (
    <Suspense fallback={null}>
      <TagPhotosDialog mapId={source.mapId} source={listSource} tags={tags ?? []} onDone={(reply) => onTagsChanged(reply)} onClose={() => setTagging(false)} />
    </Suspense>
  ) : null;

  if (onPhone || !tagList) {
    return (
      <div className={`grid min-h-0 gap-3 ${onPhone && tagList ? 'grid-rows-[auto_minmax(0,1fr)]' : 'grid-rows-[minmax(0,1fr)]'}`} data-album-search=''>
        {onPhone ? tagList : null}
        {main}
        {dialog}
      </div>
    );
  }
  return (
    <div className='grid min-h-0 grid-cols-[minmax(13rem,17rem)_minmax(0,1fr)] gap-5' data-album-search='' data-album-columns=''>
      <div className='grid min-h-0 content-start overflow-y-auto border-r border-atlas-gold-muted/50 pb-4 pr-4' data-album-list=''>
        {tagList}
      </div>
      {main}
      {dialog}
    </div>
  );
}

export default AlbumTagView;
