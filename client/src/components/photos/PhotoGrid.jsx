import React, { Suspense, lazy, useState } from 'react';
// Icons
import { FaCameraRetro } from 'react-icons/fa';
// Hooks
import useLoadNearEnd, { canObserve } from '@/hooks/useLoadNearEnd';
// Components
import PhotoThumb from './PhotoThumb';
import PhotoHeadedGrid from './PhotoHeadedGrid';
import GallerySlot from './GallerySlot';
import ListLoading from '@/components/common/ListLoading';
// Hooks (the box our own advert fills)
import useHouseSlotBox from '@/hooks/useHouseSlotBox';
// Utils
import { photoGridGap } from '@/utils/photos/photoTile';
import { photosAround } from '@/utils/photos/photosAround';
import { photosBeside, slotsAtRowEnds } from '@/utils/plans/houseSlotBox';

// The drag-to-rearrange grid (and dnd-kit) download only when an editor rearranges;
// pointing at or focusing the button starts it early
const loadSortableGrid = () => import('./SortablePhotoGrid');
const SortablePhotoGrid = lazy(loadSortableGrid);

// A grid of photos with "Show more" paging. `narrow` for narrow places (a map panel);
// `wide` for the map's wide Photos panel (76% of a large screen; 16 Nov 2026, the user's
// wish): three across on phones, then as many columns of at least 9rem as fit, so
// thousands of photos need less scrolling.
// With `onMove(photoId, afterId)` (editors), "Rearrange photos" lets them drag photos
// into a new order; it returns a promise, and a failure is shown under the grid.
// `offerSlots` (useGalleryOffers): a travel offer card after every `every` photos (docs/API.md,
// "Travel offers"), each one grid cell like a photo, in reading and keyboard order, with "No ads
// with Business" under it for someone signed in (NoAdsLink; 9 Dec 2026). Never while
// rearranging, and the `photos` themselves never include them. A slot no offer fits is our own card
// instead (`card.house`: HouseSlotCard, utils/plans/houseCards.js), so no slot is empty.
// `slotKind` ('country', 'trip', 'album'; 29 Dec 2026, the user's sizes, docs/adverts/PLACEMENTS.md):
// our card fills a box of whole rows of photos measured for the gallery and the screen
// (useHouseSlotBox), photos beside it where it takes part of the row; none where the gallery has
// none (the album on a phone on its side). Without it, our card is a banner across the row.
// `caption(photo)`: a line of text under each photo (the map's Photos panel: its country).
// `heading(photo)`: the photos split under headings where it changes (the album by date taken:
// "March 2015"; 15 Dec 2026), each its own list; no offer cards or rearranging then.
// `loadOnScroll` (the photo album; 15 Dec 2026, the user's wish): no "Show more photos" button,
// the next page loads by itself as the grid's end comes near (useLoadNearEnd); after a failure,
// "Try again". A browser that can't tell keeps the button.
// `plain` (a country's ticket; 16 Dec 2026, the user's wish): the photos with no cream frame, and
// no gap between them across or down (18 Dec 2026, the user's wish).
// `loadingPage` (the photo album's lists, AlbumLoading): shown in the grid's place while its first
// page loads, in place of the small spinner, which stays for the pages after it. The grid keeps to
// the top of a taller space (the album's room under its buttons).
// `emptyPage` (the same lists, AlbumEmpty; 17 Dec 2026, the user's wish): shown in the grid's place
// when there are no photos, in place of `emptyText`.
function PhotoGrid({
  photos,
  loading,
  error,
  hasMore,
  onLoadMore,
  onOpen,
  onMove,
  offerSlots = null,
  slotKind = null,
  emptyText = 'No photos yet.',
  narrow = false,
  wide = false,
  caption = null,
  heading = null,
  loadOnScroll = false,
  plain = false,
  loadingPage = null,
  emptyPage = null,
}) {
  const [arranging, setArranging] = useState(false);
  const [moveError, setMoveError] = useState(null);
  const [list, setList] = useState(null);
  const slotBox = useHouseSlotBox(list, slotKind, photos.length > 0);
  const autoMore = loadOnScroll && canObserve();
  const nearEndRef = useLoadNearEnd({ enabled: autoMore && hasMore && !loading && !error, onLoad: onLoadMore });
  const columnsClass = wide
    ? 'grid-cols-3 md:grid-cols-[repeat(auto-fill,minmax(9rem,1fr))]'
    : narrow
      ? 'grid-cols-3'
      : 'grid-cols-3 sm:grid-cols-4 lg:grid-cols-6';
  const canArrange = Boolean(onMove) && !heading && photos.length > 1;
  const showArranging = arranging && canArrange;

  const move = (photoId, afterId) => {
    setMoveError(null);
    onMove(photoId, afterId).catch((err) => setMoveError(err.friendlyMessage || 'That move could not be saved.'));
  };

  // The plain grid, with its offer cards unless it stands in for the rearranging one: a slot after
  // every `every` photos, at a row's end; where our advert takes part of the row (`slotKind`), the
  // photos beside it don't count towards the next (the user, 29 Dec 2026)
  const every = showArranging || heading ? null : offerSlots?.every;
  const cardFor = (slot, index) => offerSlots.cardAt(slot, photosAround(photos, index, every));
  const besideOf = (slot, index) => (slotKind && cardFor(slot, index)?.house ? photosBeside(slotBox) : 0);
  const slotsAfter = slotsAtRowEnds({ sizes: [photos.length], every, cols: slotKind ? slotBox?.cols : 0, besideOf });
  const tiles = [];
  const tilesBeforeArranging = [];
  photos.forEach((photo, index) => {
    const tile = (
      <li key={photo.id} className={caption ? 'grid content-start gap-1' : undefined}>
        <PhotoThumb photo={photo} onOpen={onOpen} plain={plain} />
        {caption ? <span className='truncate text-center text-xs'>{caption(photo)}</span> : null}
      </li>
    );
    tiles.push(tile);
    tilesBeforeArranging.push(tile);
    // An advert's slot (GallerySlot): our own advert filling its box, or a travel offer's cell
    for (const slot of slotsAfter.get(index) ?? []) tiles.push(<GallerySlot key={`slot-${slot}`} card={cardFor(slot, index)} slot={slot} slotKind={slotKind} box={slotBox} />);
  });

  const gap = photoGridGap(plain);
  const plainGrid = heading ? (
    <PhotoHeadedGrid photos={photos} tiles={tiles} heading={heading} columnsClass={columnsClass} />
  ) : (
    <ul ref={setList} className={`grid ${gap} ${columnsClass}`}>
      {tiles}
    </ul>
  );
  const arrangingFallback = <ul className={`grid ${gap} ${columnsClass}`}>{tilesBeforeArranging}</ul>;

  if (loadingPage && loading && !photos.length && !error) return loadingPage;
  if (emptyPage && !loading && !photos.length && !error) return emptyPage;

  return (
    <div className='grid content-start gap-3'>
      {canArrange ? (
        <div className='grid justify-items-start gap-1'>
          <button
            type='button'
            onClick={() => setArranging((on) => !on)}
            onPointerEnter={loadSortableGrid}
            onFocus={loadSortableGrid}
            className='text-sm font-medium underline underline-offset-2'
          >
            {showArranging ? 'Done rearranging' : 'Rearrange photos'}
          </button>
          {showArranging ? (
            <p className='text-xs opacity-80'>
              Drag a photo to its new place. On a touch screen, press and hold it first. The order is saved as you go.
            </p>
          ) : null}
        </div>
      ) : null}

      {photos.length ? (
        showArranging ? (
          <Suspense fallback={arrangingFallback}>
            <SortablePhotoGrid photos={photos} onMove={move} columnsClass={columnsClass} plain={plain} />
          </Suspense>
        ) : (
          plainGrid
        )
      ) : !loading && !error ? (
        <p className='text-sm opacity-80'>{emptyText}</p>
      ) : null}

      {error || moveError ? (
        <p role='alert' className='text-sm text-status-critical'>
          {error || moveError}
        </p>
      ) : null}

      {/* The photos' own loading stamp, the camera in its turning ring (19 Dec 2026, the user's
          wish: never a plain spinner) */}
      {loading ? (
        <ListLoading icon={<FaCameraRetro />} words='Loading photos…' data-list-loading='photos' />
      ) : hasMore && autoMore && !error ? (
        <div ref={nearEndRef} aria-hidden='true' data-load-more-marker='' className='h-px' />
      ) : hasMore ? (
        <button type='button' onClick={onLoadMore} className='justify-self-center text-sm font-medium underline underline-offset-2'>
          {autoMore ? 'Try again' : 'Show more photos'}
        </button>
      ) : null}
    </div>
  );
}

export default PhotoGrid;
