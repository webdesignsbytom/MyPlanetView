import React, { Suspense, lazy, useEffect, useMemo, useState } from 'react';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
import useLoadNearEnd, { canObserve } from '@/hooks/useLoadNearEnd';
import useWiderThan from '@/hooks/useWiderThan';
import useGalleryOffers from '@/hooks/useGalleryOffers';
import useHouseSlotBox from '@/hooks/useHouseSlotBox';
// Components
import PhotoAlbumViewer from '@/components/photos/PhotoAlbumViewer';
import AlbumLoading from '@/components/photos/AlbumLoading';
import AlbumLoadingMore from './AlbumLoadingMore';
import AlbumEmpty from '@/components/photos/AlbumEmpty';
import AlbumGalleryBar from './AlbumGalleryBar';
import AlbumSelectionBar from './AlbumSelectionBar';
import AlbumPhotoTile from './AlbumPhotoTile';
import AlbumPhotoRow, { AlbumRowHeadings } from './AlbumPhotoRow';
import GallerySlot from '@/components/photos/GallerySlot';
import { useAlbumPick } from './albumPick';
// Utils
import { ALBUM_CHOOSE_MAX, keepAlbumLayout, keepAlbumSort, keptAlbumLayout, keptAlbumSort, sortChoices, sortFilters } from '@/utils/photos/albumLayout';
import { photoCountWords } from '@/utils/photos/photoSearch';
import { photosAround } from '@/utils/photos/photosAround';
import { photosBeside, slotsAtRowEnds } from '@/utils/plans/houseSlotBox';

// The dialogs for the photos chosen come when they're first wanted
const ShowMakerDialog = lazy(() => import('@/components/shows/ShowMakerDialog'));
const TagPhotosDialog = lazy(() => import('@/components/photos/TagPhotosDialog'));

const NO_PHOTOS = <AlbumEmpty name='list' title='No photos here yet' />;
const NO_TAGS = [];
// The tiles: as many of at least 12rem as fit, two across on a phone (as drawn), touching, with
// no gap across or down (21 Dec 2026, the user's wish)
const TILES = 'grid grid-cols-[repeat(auto-fill,minmax(12rem,1fr))] gap-0 phone:grid-cols-2';
const ROWS = 'grid gap-2.5';
// The list's columns once the gallery is this wide (22 Dec 2026, the user's pick, "option 8");
// narrower, each row's words stack beside its photo
const ROW_COLUMNS_FROM = 760;

/**
 * One of the photo album's galleries (17 Dec 2026, the user's redesign): its photos a page at a
 * time (`filters`, usePhotoPage's), under its bar (AlbumGalleryBar: `back`, `title`, `sub`,
 * `children` in the title's place, or `note`), as tiles with where each was taken along its foot
 * (`caption(photo)`) or as a list, the next page coming by itself as the end nears. Its sort
 * (`sortKind`, a SORTS_FOR key: each sort the list's `order`) and tiles or list are kept for the
 * visit; `headingFor(sortId)` gives the headings it's split under for that sort ("Today",
 * "February 2024"), or null. A photo opens in the album's own viewer, stepping through this list.
 * The select button chooses photos instead, then plays them (`onPlay`), makes a slideshow of them
 * (the map's editors: `showMapId`, `showSource` the photos to choose more from) or tags them (its
 * editors: `canTag`, `tags` the map's, `onTagged(reply)`). `beforeGrid` goes between the bar and
 * the photos (a country's trips); `empty` fills the room with no photos (an AlbumEmpty), the
 * album's loading page while the first page comes. `version` going up fetches it again. The bar
 * stays put while the photos scroll under it. The list is slim tickets (AlbumPhotoRow), with their
 * columns' headings over them where the gallery is wide enough (`tripName(id)` names a row's
 * trip). In the album opened to choose photos (AlbumPickContext)
 * it's always choosing, the choice the dialog's, so it lasts from one view to the next.
 * `adverts` (the map's `{ every, slotKey, mapId }`; 29 Dec 2026, the user's wish: the album "like the
 * other galleries", docs/adverts/PLACEMENTS.md): an advert after every `every` photos, counted
 * along the whole gallery, under its headings too, our own filling the album's box
 * (useHouseSlotBox 'album': none on a phone on its side; as a list, 'list': one list item, a slim
 * advert); never while choosing photos. `onOpen(photo)`: a photo pressed opens there, not in the
 * album's viewer (the unplaced photos' section, 2 Jan 2027).
 */
function AlbumGallery({
  filters,
  sortKind = 'taken',
  headingFor = null,
  caption = null,
  back = null,
  title = null,
  sub = null,
  note = null,
  children = null,
  beforeGrid = null,
  empty = NO_PHOTOS,
  version = 0,
  onPlay = null,
  playTitle = null,
  showMapId = null,
  showSource = null,
  canTag = false,
  tags = NO_TAGS,
  onTagged = null,
  headingRef = null,
  tripName = null,
  adverts = null,
  onOpen = null,
}) {
  const [sort, setSort] = useState(() => keptAlbumSort(sortKind));
  const [layout, setLayout] = useState(keptAlbumLayout);
  const [scrollRef, roomy] = useWiderThan(ROW_COLUMNS_FROM);
  const photos = usePhotoPage({ ...filters, ...sortFilters(sort) });
  const { reload } = photos;
  useEffect(() => {
    if (version) reload();
  }, [version, reload]);
  // The day it opened: the newest added's "Today" and "Yesterday" stay put while it's open
  const [now] = useState(() => Date.now());
  const heading = headingFor ? headingFor(sort, now) : null;
  const pick = useAlbumPick();

  // Choosing photos: those chosen by id, in the album's order when used
  const [selecting, setSelecting] = useState(false);
  const [chosen, setChosen] = useState(() => new Set());
  const [chooseNote, setChooseNote] = useState(null);
  const [dialog, setDialog] = useState(null);
  const chosenPhotos = useMemo(() => photos.photos.filter((photo) => chosen.has(photo.id)), [photos.photos, chosen]);
  const toggle = (photo) => {
    if (!chosen.has(photo.id) && chosen.size >= ALBUM_CHOOSE_MAX) {
      setChooseNote(`That’s the most to choose at once (${ALBUM_CHOOSE_MAX}).`);
      return;
    }
    setChooseNote(null);
    setChosen((was) => {
      const next = new Set(was);
      if (next.has(photo.id)) next.delete(photo.id);
      else next.add(photo.id);
      return next;
    });
  };
  const stopChoosing = () => {
    setSelecting(false);
    setChosen(new Set());
    setChooseNote(null);
  };

  // The photo showing in the viewer, by id (its place moves if the list reloads); `onOpen` opens it
  // elsewhere instead (the unplaced photos, in the map's photo viewer, where Edit gives a country)
  const [viewingId, setViewingId] = useState(null);
  const viewing = viewingId ? photos.photos.findIndex((photo) => photo.id === viewingId) : -1;
  const press = pick ? pick.toggle : selecting ? toggle : onOpen ?? ((photo) => setViewingId(photo.id));
  const choosing = Boolean(pick) || selecting;

  // Our adverts among the photos: the box our own fills is measured from the first list of photos
  const offerSlots = useGalleryOffers({ every: adverts?.every ?? null, slotKey: adverts?.slotKey ?? 'album', plannedTrip: null, mapId: adverts?.mapId ?? null, fill: true });
  const [list, setList] = useState(null);
  const slotKind = layout === 'list' ? 'list' : 'album';
  const slotBox = useHouseSlotBox(list, slotKind, photos.photos.length > 0);
  const every = choosing ? null : offerSlots?.every;
  const isChosen = (photo) => (pick ? pick.isChosen(photo.id) : chosen.has(photo.id));

  const autoMore = canObserve();
  const nearEndRef = useLoadNearEnd({ enabled: autoMore && Boolean(photos.nextCursor) && !photos.loading && !photos.error, onLoad: photos.loadMore });
  const firstLoad = photos.loading && !photos.photos.length && !photos.error;
  const nothing = !photos.loading && !photos.photos.length && !photos.error;

  const item = (photo) => {
    const place = caption ? caption(photo) : null;
    const on = isChosen(photo);
    return (
      <li key={photo.id} className='grid'>
        {layout === 'list' ? (
          <AlbumPhotoRow photo={photo} place={place} selecting={choosing} chosen={on} onPress={press} wide={roomy} tripName={tripName} />
        ) : (
          <AlbumPhotoTile photo={photo} caption={place} selecting={choosing} chosen={on} onPress={press} />
        )}
      </li>
    );
  };
  const listClass = layout === 'list' ? ROWS : TILES;
  // Split under its headings where they change, each a section with its own list
  const sections = [];
  if (heading) {
    photos.photos.forEach((photo, index) => {
      const words = heading(photo);
      const last = sections[sections.length - 1];
      if (last && last.title === words) last.photos.push({ photo, index });
      else sections.push({ title: words, key: `${words}-${sections.length}`, photos: [{ photo, index }] });
    });
  }
  // The advert slots, each at the end of the row its photo is in, so it starts a row; the photos
  // beside our advert don't count towards the next (the user, 29 Dec 2026)
  const cardFor = (slot, index) => offerSlots.cardAt(slot, photosAround(photos.photos, index, every));
  const besideOf = (slot, index) => (cardFor(slot, index)?.house ? photosBeside(slotBox) : 0);
  const sizes = heading ? sections.map((section) => section.photos.length) : [photos.photos.length];
  const slotsAfter = slotsAtRowEnds({ sizes, every, cols: slotBox?.cols, besideOf });
  // A photo's cell, and the advert slots after it (`index`: its place in the whole gallery)
  const cells = (photo, index) => [
    item(photo),
    ...(slotsAfter.get(index) ?? []).map((slot) => <GallerySlot key={`slot-${slot}`} card={cardFor(slot, index)} slot={slot} slotKind={slotKind} box={slotBox} />),
  ];

  const changeSort = (id) => {
    setSort(id);
    keepAlbumSort(sortKind, id);
  };
  const changeLayout = (id) => {
    setLayout(id);
    keepAlbumLayout(id);
  };

  return (
    <div className='grid min-h-0 grid-rows-[auto_minmax(0,1fr)] gap-3' data-album-gallery=''>
      <div className='grid gap-3'>
        <AlbumGalleryBar
          back={back}
          title={title}
          sub={sub}
          note={note ?? (photos.photos.length && !photos.nextCursor ? photoCountWords(photos.photos.length) : null)}
          headingRef={headingRef}
          sorts={sortChoices(sortKind)}
          sort={sort}
          onSort={changeSort}
          selecting={choosing}
          // Choosing for the dialog: no button to start or stop it
          onSelecting={pick ? null : (on) => (on ? setSelecting(true) : stopChoosing())}
          layout={layout}
          onLayout={changeLayout}
        >
          {children}
        </AlbumGalleryBar>
        {selecting && !pick ? (
          <AlbumSelectionBar
            count={chosen.size}
            note={chooseNote}
            onPlay={onPlay ? () => onPlay({ source: { ...filters, photos: chosenPhotos }, title: playTitle ?? `${photoCountWords(chosenPhotos.length)} chosen` }) : null}
            onMakeShow={showMapId ? () => setDialog('show') : null}
            onTag={canTag ? () => setDialog('tag') : null}
            onChooseAll={() => {
              setChooseNote(photos.photos.length > ALBUM_CHOOSE_MAX ? `That’s the most to choose at once (${ALBUM_CHOOSE_MAX}).` : null);
              setChosen(new Set(photos.photos.slice(0, ALBUM_CHOOSE_MAX).map((photo) => photo.id)));
            }}
            onClear={() => setChosen(new Set())}
            onDone={stopChoosing}
          />
        ) : null}
      </div>

      {/* Room either side for the focus ring, reaching out past the bar's edges (-mx-1), so the
          photos line up with the bar and the controls above (19 Dec 2026, the user's report);
          where there's a scrollbar (a mouse or trackpad: a touch screen shows none on the map
          page) more room on the right, so the photos never touch it (22 Dec 2026, the user's
          wish: "a little padding between the end of them on the right and the scroll bar so they
          dont look like they are touching") */}
      <div className={`-mx-1 grid min-h-0 gap-4 overflow-y-auto overscroll-contain px-1 pointer-fine:pr-3 ${firstLoad || nothing ? 'content-stretch' : 'content-start pb-4'}`} data-album-scroll='' ref={scrollRef}>
        {beforeGrid}
        {layout === 'list' && roomy && !firstLoad && !nothing ? <AlbumRowHeadings /> : null}
        {firstLoad ? (
          <AlbumLoading />
        ) : nothing ? (
          empty
        ) : (
          <>
            {heading ? (
              sections.map((section, at) => (
                <section key={section.key} className='grid gap-3' data-photo-heading={section.title} aria-label={section.title}>
                  <h4 className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4 text-xl leading-tight text-atlas-cream phone:text-lg'>
                    <span>{section.title}</span>
                    <span aria-hidden='true' className='atlas-rule h-px' />
                  </h4>
                  <ul ref={at ? undefined : setList} className={listClass}>
                    {section.photos.flatMap(({ photo, index }) => cells(photo, index))}
                  </ul>
                </section>
              ))
            ) : (
              <ul ref={setList} className={listClass}>
                {photos.photos.flatMap(cells)}
              </ul>
            )}
            {photos.error ? (
              <p role='alert' className='text-sm text-status-critical'>
                {photos.error}
              </p>
            ) : null}
            {photos.loading ? (
              <AlbumLoadingMore />
            ) : photos.nextCursor && autoMore && !photos.error ? (
              <div ref={nearEndRef} aria-hidden='true' data-load-more-marker='' className='h-px' />
            ) : photos.nextCursor ? (
              <button type='button' onClick={photos.loadMore} className='cursor-pointer justify-self-center text-sm font-medium underline underline-offset-2'>
                {autoMore ? 'Try again' : 'Show more photos'}
              </button>
            ) : null}
          </>
        )}
      </div>

      {viewing >= 0 ? (
        <PhotoAlbumViewer
          photos={photos.photos}
          index={viewing}
          onIndex={(i) => setViewingId(photos.photos[i].id)}
          adverts={offerSlots}
          hasMore={Boolean(photos.nextCursor)}
          total={photos.total}
          onLoadMore={photos.loadMore}
          onClose={() => setViewingId(null)}
        />
      ) : null}
      {dialog === 'show' ? (
        <Suspense fallback={null}>
          <ShowMakerDialog mapId={showMapId} source={showSource ?? filters} defaultTitle={typeof title === 'string' ? title : ''} startWith={chosenPhotos} onClose={() => setDialog(null)} />
        </Suspense>
      ) : dialog === 'tag' ? (
        <Suspense fallback={null}>
          <TagPhotosDialog
            mapId={filters.mapId}
            source={filters}
            tags={tags}
            startWith={chosenPhotos}
            onDone={(reply) => {
              onTagged?.(reply);
              stopChoosing();
            }}
            onClose={() => setDialog(null)}
          />
        </Suspense>
      ) : null}
    </div>
  );
}

export default AlbumGallery;
