import React, { useEffect, useId, useRef } from 'react';
import { createPortal } from 'react-dom';
// Icons
import { IoChevronBack, IoChevronForward } from 'react-icons/io5';
// Hooks
import useModalA11y from '@/hooks/useModalA11y';
import useViewerAdverts from '@/hooks/useViewerAdverts';
// Components
import CloseStamp from '@/components/common/CloseStamp';
import MapRoundButton from '@/components/map/MapRoundButton';
import FittedPhoto from './FittedPhoto';
import VideoPlayer from './VideoPlayer';
import HouseSlotCard from '@/components/plans/HouseSlotCard';
// Utils
import { countryName } from '@/utils/map/countries';
import { photoCaption } from '@/utils/photos/photoCaption';

const SWIPE_PX = 50;
// Fetch the next page this close to the end of what's loaded
const LOAD_AHEAD = 3;

/** A photo's title in the album: its caption (a capital first letter), else its country. */
const albumTitle = (photo) => photoCaption(photo) || (photo?.countryCode ? countryName(photo.countryCode) : 'Photo');

/**
 * The photo album's viewer (16 Nov 2026, the user's wish: "just the image and the title in
 * full screen; this is just a fun album"): the photo as big as the screen allows, its title,
 * and nothing to edit (editing is in the country panels and on the trip pages, through
 * PhotoViewer). The title is cut short to one line. On black (15 Dec 2026, the user's wishes:
 * "a black background", "as tall and wide as possible. the buttons can be absolute so their
 * rows dont take up space"): the photo fills the screen, the title and close stamp over its
 * top, back and forward over its bottom corners, their arrows gold like their rings. Back
 * and forward with those, the arrow keys or a swipe; the next
 * page of the album loads as the end comes near, and the neighbours' pictures are fetched
 * ahead. A video plays (VideoPlayer) once it's ready. Over everything, portalled; Escape or
 * the close stamp shuts it, focus back on the photo it opened from.
 * `photos` are the album's list items (with `displayUrl`: MAP_PHOTOS asks for it).
 */
// `total`: the whole list's count when known (usePhotoPage's; 17 Dec 2026), said in place of "or more".
// `adverts` (its gallery's useGalleryOffers; 29 Dec 2026, docs/adverts/PLACEMENTS.md): our advert
// filling the screen in a photo's place where the gallery has one (useViewerAdverts)
function PhotoAlbumViewer({ photos, index, onIndex, adverts = null, hasMore = false, total = null, onLoadMore, onClose }) {
  const dialogRef = useModalA11y(onClose);
  const titleId = useId();
  const swipeRef = useRef(null);
  const swipedRef = useRef(false);
  const count = photos.length;
  const photo = photos[index];
  const { advert, step: advertStep } = useViewerAdverts({ adverts, photos, index, onIndex });

  // Back and forward, past our advert where there's one, never past either end
  const go = (step) => {
    const next = index + step;
    if (advert || (next >= 0 && next < count)) advertStep(step);
  };

  // The arrow keys step through the album wherever focus is (a mouse click on a stamp lets
  // go of it), but not inside a video's own controls
  const goRef = useRef(go);
  useEffect(() => {
    goRef.current = go;
  });
  useEffect(() => {
    const onKeyDown = (e) => {
      const step = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
      if (!step || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.target?.closest?.('video, input, select, textarea')) return;
      e.preventDefault();
      goRef.current(step);
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, []);

  useEffect(() => {
    if (hasMore && index >= count - LOAD_AHEAD) onLoadMore?.();
  }, [hasMore, index, count, onLoadMore]);

  // The pictures either side, so a step shows at once
  useEffect(() => {
    for (const near of [photos[index + 1], photos[index - 1]]) {
      if (near?.displayUrl && near.kind !== 'VIDEO') new Image().src = near.displayUrl;
    }
  }, [photos, index]);

  if (!photo) return null;
  const title = advert ? 'From My Planet View' : albumTitle(photo);
  const isVideo = photo.kind === 'VIDEO';

  return createPortal(
    <div
      ref={dialogRef}
      role='dialog'
      aria-modal='true'
      aria-labelledby={titleId}
      className='fixed inset-0 z-50 grid grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] bg-photo-stage text-atlas-cream'
      data-photo-stage=''
      // The atlas's cream and gold on the black in light or dark mode
      data-keep-navy=''
    >
      {/* The photo's one row and column fill the whole screen, so the photo has a size to fill
          (an auto row grew to the photo: 19 Nov 2026, the audit) */}
      <div
        className='grid min-h-0 touch-pan-y grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center overflow-hidden'
        onPointerDown={(e) => {
          if (e.pointerType !== 'mouse') swipeRef.current = { x: e.clientX, y: e.clientY };
        }}
        onPointerUp={(e) => {
          const start = swipeRef.current;
          swipeRef.current = null;
          if (!start) return;
          const dx = e.clientX - start.x;
          if (Math.abs(dx) > SWIPE_PX && Math.abs(dx) > Math.abs(e.clientY - start.y) * 1.5) {
            swipedRef.current = true;
            go(dx < 0 ? 1 : -1);
          }
        }}
        onPointerCancel={() => {
          swipeRef.current = null;
        }}
        // A swipe across our advert steps on, never opens it
        onClickCapture={(e) => {
          if (!swipedRef.current) return;
          swipedRef.current = false;
          e.preventDefault();
          e.stopPropagation();
        }}
      >
        {advert ? (
          // Clear of the close stamp over the top and Back and Next over the foot, so nothing covers its words
          <div className='grid size-full px-3 pt-16 pb-16' data-album-advert=''>
            <HouseSlotCard card={advert} fill />
          </div>
        ) : isVideo && photo.videoUrl ? (
          <div className='grid w-full max-w-5xl'>
            <VideoPlayer key={photo.id} photo={photo} />
          </div>
        ) : (
          // The whole screen, the photo as big as it fits in it, its own shape; its thumbnail (the
          // gallery's tile) in its place, the same size, only until it has loaded (21 Dec 2026, the
          // user's report: it sat at its own size, popping in, a small photo left small)
          <FittedPhoto
            key={photo.id}
            sources={isVideo ? [] : [photo.displayUrl]}
            placeholder={photo.thumbUrl}
            alt={title}
            width={photo.width || undefined}
            height={photo.height || undefined}
            data-album-picture=''
          />
        )}
      </div>

      {/* The title and close stamp over the photo's top, on a shade that fades into it, so
          the title reads on a light photo; only the stamp takes a press */}
      <header
        className='pointer-events-none absolute inset-x-0 top-0 grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 bg-linear-to-b from-photo-stage/70 to-transparent px-4 pt-3 pb-8'
        data-photo-stage-top=''
      >
        {/* Our advert says whose it is itself: its title for screen readers only */}
        <h2 id={titleId} className={advert ? 'sr-only' : 'truncate font-travel text-lg uppercase leading-tight tracking-wide sm:text-2xl'}>
          {title}
        </h2>
        <div className='pointer-events-auto'>
          <CloseStamp label='Close the photo' onClick={onClose} />
        </div>
      </header>

      {/* Back and forward over the photo's bottom corners, taking no row of their own; at
          either end of the album the button stays, switched off, so nothing moves */}
      <div className='absolute bottom-3 left-3 [&_svg]:text-atlas-gold' data-photo-step='back'>
        <MapRoundButton label='Previous photo' onClick={() => go(-1)} disabled={index === 0 && !advert}>
          <IoChevronBack aria-hidden='true' />
        </MapRoundButton>
      </div>
      <div className='absolute right-3 bottom-3 [&_svg]:text-atlas-gold' data-photo-step='forward'>
        <MapRoundButton label='Next photo' onClick={() => go(1)} disabled={index >= count - 1 && !advert}>
          <IoChevronForward aria-hidden='true' />
        </MapRoundButton>
      </div>
      {/* Where it is in the album, for screen readers only: the screen shows just the photo */}
      <p role='status' className='sr-only'>{advert ? 'From My Planet View' : `Photo ${index + 1} of ${Number.isInteger(total) && total >= count ? total : `${count}${hasMore ? ' or more' : ''}`}: ${title}`}</p>
    </div>,
    document.body,
  );
}

export default PhotoAlbumViewer;
