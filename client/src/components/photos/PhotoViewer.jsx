import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
// Icons
import { FaCameraRetro, FaDownload, FaInfo, FaPen, FaTrashAlt } from 'react-icons/fa';
import { IoChevronBack, IoChevronForward } from 'react-icons/io5';
// Api
import { deletePhoto, getPhoto } from '@/api/travelApi';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
import useViewerAdverts from '@/hooks/useViewerAdverts';
// Components
import Modal from '@/components/common/Modal';
import ConfirmModal from '@/components/modals/ConfirmModal';
import MapIconButton from '@/components/map/MapIconButton';
import InlineAlert from '@/components/common/InlineAlert';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import FittedPhoto from './FittedPhoto';
import PhotoAlbumViewer from './PhotoAlbumViewer';
import HouseSlotCard from '@/components/plans/HouseSlotCard';
import PhotoDetailsDialog from './PhotoDetailsDialog';
import VideoPlayer from './VideoPlayer';
// Utils
import { formatDay } from '@/utils/functions/dates';
import { photoCaption } from '@/utils/photos/photoCaption';

// One photo, large. Editors can change it, confirm landmark matches, download the best
// copy kept (the original, which keeps its location, or on an Economy map the print copy:
// `bestCopy`) and delete it. Link visitors pass `shareCode`.
// A video (First Class; docs/API.md, "Videos") plays from Mux (VideoPlayer);
// one still converting says so and is checked again every few seconds. It has no
// landmark tools (landmark stamps come from photos) and no download: Mux keeps no
// original file to hand back.
// `locked`: an editor whose email address isn't verified yet sees the photo (and can
// download the original) but can't change it, and is told why.
//
// It opens at once (17 Nov 2026, the user's wish: a spinner after tapping a photo already
// on screen): `photo` is the photo as its gallery had it (with its screen-sized copy, the
// galleries ask for `display`), shown straight away over its thumbnail, while the photo's
// own reply (the download link, the landmark suggestions) loads behind it.
// `list` is the gallery it came from, `{ filters }` (a usePhotoPage list, read from the
// panel cache as it stands, paged on near the end) or `{ photos }`: Previous and Next under
// the photo step through it, as do the arrow keys and a swipe, and a tap on the photo shows
// it full screen (PhotoAlbumViewer), stepping through the same list.
//
// The layout (15 Dec 2026, the user's wishes: "get rid of the top row entirely. have more room
// for the image … the close button … in the top right", "the buttons are huge", "if i press next
// the entire component rerenders so the buttons and drop downs flash"): no title strip (the
// title is for screen readers; a caption shows with the details, the date once), the picture
// with no paper behind it, as tall as the room allows and the same height for every photo,
// round icon buttons that keep their places, the download there (switched off) before its link
// arrives. The photos either side have their own replies fetched ahead, so a step changes the
// words and nothing moves. Then (the same day, the user's wishes): the photo a little rounded,
// its top level with the close stamp's (sized to the photo itself, not a box it's fitted into,
// so no preview shows round it); under it Previous, the count and Next on the left and the
// photo's own buttons (edit, download, delete) on the right; its tags with the details
// (PhotoTagList).
//
// Then nothing but the photo and that row (17 Dec 2026, the user's wishes: "we need to stop having
// all this empty space … get rid of all the stuff on the right hand side. have all the info open
// when you press the edit button in a new modal over the top", then "i dont want the image container
// changing size. a large size like this is fine … add a black background to the photo area for
// images that naturally dont fill all the space"): one photo area, as big as the screen allows and
// the same size for every photo, on black, each photo as big as it fits in it; the close stamp in
// its top right corner; the row of buttons under it with as much room under it as over it (Modal
// `fit`). Everything else, the caption, when and where, the landmarks, the tags, the edit form, is
// PhotoDetailsDialog, over the viewer: an editor's from the edit button, anyone else's from an info
// button in its place. "6 of 37" is the whole gallery's count (usePhotoPage's `total`), not the
// pages loaded so far. From lg its caption shows in that row too, between the two (19 Dec 2026, the
// user's wish: "on large screens where we have space add the caption if there is one").
//
// The photo area's size: the screen less the dialog's room round it (Modal `fit`: none on a
// phone, where it's the whole screen: 29 Dec 2026, the user's wish, "full screen size as well so
// you cant see any of the panels behind them"; 1rem and 1.5rem beyond), its edge (1px each side), its body's padding (1rem; 0.75rem over
// and under on a phone held sideways) and the row of buttons under the photo (2.25rem, and its 1rem
// gap); never wider than 100rem, the screen-sized copies being 1600 pixels at most
const AREA_CLASS =
  'h-[calc(100dvh_-_5.25rem_-_2px)] w-[calc(100vw_-_2rem_-_2px)] sideways:h-[calc(100dvh_-_4.75rem_-_2px)] nophone:h-[calc(100dvh_-_8.25rem_-_2px)] nophone:w-[min(100rem,calc(100vw_-_4rem_-_2px))]';
const VIDEO_CHECK_EVERY_MS = 6000;
const NO_PHOTOS = [];
const SWIPE_PX = 50;
// Fetch the gallery's next page this close to the end of what's loaded
const LOAD_AHEAD = 3;

function PhotoViewer({ photoId, photo: openedWith = null, list = null, shareCode, canEdit = false, locked = false, trips, onChanged, onDeleted, onClose }) {
  // The photo on show: the one opened, then wherever Previous and Next have gone
  const [openedId, setOpenedId] = useState(photoId);
  const [currentId, setCurrentId] = useState(photoId);
  if (openedId !== photoId) {
    setOpenedId(photoId);
    setCurrentId(photoId);
  }
  // The details dialog over the viewer (an editor's edit form, anyone's info)
  const [detailsOpen, setDetailsOpen] = useState(false);
  const [confirmingDelete, setConfirmingDelete] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [actionError, setActionError] = useState(null);
  const [fullScreen, setFullScreen] = useState(false);

  // The gallery: the list the panel already has (no fresh fetch), or a fixed one
  const paged = usePhotoPage({ ...(list?.filters || {}), enabled: Boolean(list?.filters), refresh: false });
  const listed = list?.filters ? paged.photos : list?.photos || NO_PHOTOS;
  // Until the list has it (a gallery still loading), the photo it was opened with
  const items = useMemo(() => {
    if (listed.some((p) => p.id === currentId)) return listed;
    return openedWith?.id === currentId ? [openedWith] : listed;
  }, [listed, currentId, openedWith]);
  const index = items.findIndex((p) => p.id === currentId);
  const hasMore = Boolean(list?.filters && paged.nextCursor);

  // Each photo's own reply, by id, kept for going back (and edits since)
  const [details, setDetails] = useState({});
  const [failed, setFailed] = useState({});
  const askedRef = useRef(new Set());
  // The photo on show, then the ones either side, so a step finds its reply here already
  const nextId = items[index + 1]?.id ?? null;
  const previousId = items[index - 1]?.id ?? null;
  useEffect(() => {
    for (const id of [currentId, nextId, previousId]) {
      if (!id || askedRef.current.has(id)) continue;
      askedRef.current.add(id);
      getPhoto(id, { shareCode }).then(
        ({ photo: loaded }) =>
          // An edit saved meanwhile is newer: it stays
          setDetails((prev) => (prev[id] ? prev : { ...prev, [id]: loaded })),
        (err) => {
          askedRef.current.delete(id);
          setFailed((prev) => ({ ...prev, [id]: err.friendlyMessage || 'This photo could not be opened.' }));
        },
      );
    }
  }, [currentId, nextId, previousId, shareCode]);

  const item = index >= 0 ? items[index] : null;
  const own = details[currentId];
  const photo = item || own ? { ...item, ...own } : null;
  const loadError = failed[currentId] || null;

  const applyChange = (updated) => {
    setDetails((prev) => ({ ...prev, [currentId]: { ...prev[currentId], ...updated } }));
    onChanged?.(updated);
  };

  // A video Mux is still converting (editors only): opening it again asks Mux on
  // the server, so ask now and then while it's open, and when "Check now" is pressed. A
  // change (ready, or failed) also goes to the gallery.
  const [checking, setChecking] = useState(false);
  const processing = photo?.kind === 'VIDEO' && photo.videoState === 'PROCESSING';
  // The latest onChanged, so the timer below isn't restarted by every parent render
  const onChangedRef = useRef(onChanged);
  useEffect(() => {
    onChangedRef.current = onChanged;
  });
  const checkVideo = useCallback(async () => {
    setChecking(true);
    try {
      const { photo: loaded } = await getPhoto(currentId, { shareCode });
      if (loaded.videoState !== 'PROCESSING') {
        setDetails((prev) => ({ ...prev, [currentId]: loaded }));
        onChangedRef.current?.(loaded);
      }
    } catch {
      // Left as it is; the next check tries again
    } finally {
      setChecking(false);
    }
  }, [currentId, shareCode]);
  useEffect(() => {
    if (!processing) return undefined;
    const timer = window.setInterval(checkVideo, VIDEO_CHECK_EVERY_MS);
    return () => window.clearInterval(timer);
  }, [processing, checkVideo]);

  // Previous and Next: the photo changes, anything half done on the last one is let go
  const showAt = useCallback(
    (at) => {
      const next = items[at];
      if (!next) return;
      setCurrentId(next.id);
      setDetailsOpen(false);
      setConfirmingDelete(false);
      setActionError(null);
    },
    [items],
  );
  // Previous and Next, our advert in the photo's place where its gallery has one (`list.adverts`,
  // the gallery's useGalleryOffers; 29 Dec 2026, docs/adverts/PLACEMENTS.md)
  const adverts = list?.adverts ?? null;
  const { advert, step } = useViewerAdverts({ adverts, photos: items, index, onIndex: showAt });

  // Near the end of what's loaded: the gallery's next page
  const { loadMore } = paged;
  useEffect(() => {
    if (hasMore && index >= items.length - LOAD_AHEAD) loadMore();
  }, [hasMore, index, items.length, loadMore]);

  // The pictures either side, so a step shows at once
  useEffect(() => {
    for (const near of [items[index + 1], items[index - 1]]) {
      const src = near && near.kind !== 'VIDEO' ? near.displayUrl || near.thumbUrl : null;
      if (src) new Image().src = src;
    }
  }, [items, index]);

  // The arrow keys step too, outside fields, a video's controls, the details and full screen
  const keysOn = !detailsOpen && !fullScreen;
  const stepRef = useRef(step);
  useEffect(() => {
    stepRef.current = step;
  }, [step]);
  useEffect(() => {
    if (!keysOn) return undefined;
    const onKeyDown = (e) => {
      const by = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
      if (!by || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.target?.closest?.('video, input, select, textarea')) return;
      e.preventDefault();
      stepRef.current(by);
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [keysOn]);

  // A swipe across the photo steps (and isn't also a tap for full screen)
  const swipeRef = useRef(null);
  const swipedRef = useRef(false);

  const handleDelete = async () => {
    setDeleting(true);
    setActionError(null);
    try {
      await deletePhoto(currentId);
      onDeleted?.(currentId);
      onClose();
    } catch (err) {
      setActionError(err.friendlyMessage || 'The photo could not be deleted.');
      setDeleting(false);
    }
  };

  const isVideo = photo?.kind === 'VIDEO';
  const noun = isVideo ? 'Video' : 'Photo';
  // Its caption with a capital first letter, however it was typed (photoCaption)
  const caption = photoCaption(photo);
  const title = advert ? 'From My Planet View' : caption || (photo?.takenAt ? `${noun} from ${formatDay(photo.takenAt)}` : noun);
  const thing = isVideo ? 'video' : 'photo';
  // The whole gallery's count once its first page has said (a fixed list's own length), else what's
  // loaded, with a "+" while more is to come
  const total = list?.filters ? paged.total : null;
  const count = items.length;
  const countWords = Number.isInteger(total) && total >= count ? `${total}` : `${count}${hasMore ? '+' : ''}`;
  // The screen-sized copy: the gallery's link first (the one loaded already, and fetched ahead
  // for its neighbours), then the photo's own reply's (a fresh link, should the gallery's have
  // run out), its thumbnail under it until it has loaded (FittedPhoto)
  const pictureLinks = [item?.displayUrl, own?.displayUrl];
  // The photo's own buttons: an editor's edit (the details dialog with its form), download and
  // delete; anyone else, and an editor not verified yet, an info button (the same dialog, nothing
  // to change) and an editor the download. A photo's download waits for its own reply (the signed
  // link); until then it's there, switched off, so nothing moves
  const canChange = canEdit && !locked;
  const downloadLabel = photo?.bestCopy === 'PRINT' ? 'Download print copy' : 'Download original';

  return (
    <Modal title={title} onClose={onClose} fit bare>
      {/* Opened with only its id (a passport stamp): nothing to show until its reply, in the photo
          area's place and size, so nothing changes size as it arrives: the album's loading stamp, a
          camera, filling it */}
      {!photo && !loadError ? (
        <div className={`grid ${AREA_CLASS}`} data-photo-opening=''>
          <PanelEmptyState busy shape='fill' icon={<FaCameraRetro />} title='Opening photo…' />
        </div>
      ) : null}
      {!photo && loadError ? (
        <div className='grid w-[min(24rem,calc(100vw_-_3.5rem_-_2px))] pt-12'>
          <InlineAlert>{loadError}</InlineAlert>
        </div>
      ) : null}

      {photo ? (
        <div className='grid gap-4' data-photo-viewer=''>
          {/* The photo area: one size, on black, the photo as big as it fits in it; the close
              stamp sits in its corner, a failure over its foot */}
          <div className={`relative grid place-items-center overflow-hidden rounded-lg bg-photo-stage ${AREA_CLASS}`} data-photo-stage-box=''>
            {advert ? (
              // Our advert in the photo's place, filling it; a swipe across it steps on, not a press
              <div
                className='grid size-full min-h-0 touch-pan-y'
                data-photo-advert=''
                onPointerDown={(e) => {
                  swipedRef.current = false;
                  if (e.pointerType !== 'mouse') swipeRef.current = { x: e.clientX, y: e.clientY };
                }}
                onPointerUp={(e) => {
                  const start = swipeRef.current;
                  swipeRef.current = null;
                  if (!start) return;
                  const dx = e.clientX - start.x;
                  if (Math.abs(dx) > SWIPE_PX && Math.abs(dx) > Math.abs(e.clientY - start.y) * 1.5) {
                    swipedRef.current = true;
                    step(dx < 0 ? 1 : -1);
                  }
                }}
                onClickCapture={(e) => {
                  if (!swipedRef.current) return;
                  swipedRef.current = false;
                  e.preventDefault();
                  e.stopPropagation();
                }}
              >
                <HouseSlotCard card={advert} fill />
              </div>
            ) : isVideo ? (
              <VideoPlayer key={photo.id} photo={photo} checking={checking} onRefresh={checkVideo} fill />
            ) : (
              <button
                type='button'
                aria-label={`Show ${title} full screen`}
                className='grid size-full min-h-0 cursor-zoom-in touch-pan-y'
                onPointerDown={(e) => {
                  swipedRef.current = false;
                  if (e.pointerType !== 'mouse') swipeRef.current = { x: e.clientX, y: e.clientY };
                }}
                onPointerUp={(e) => {
                  const start = swipeRef.current;
                  swipeRef.current = null;
                  if (!start) return;
                  const dx = e.clientX - start.x;
                  if (Math.abs(dx) > SWIPE_PX && Math.abs(dx) > Math.abs(e.clientY - start.y) * 1.5) {
                    swipedRef.current = true;
                    step(dx < 0 ? 1 : -1);
                  }
                }}
                onPointerCancel={() => {
                  swipeRef.current = null;
                }}
                onClick={() => {
                  if (swipedRef.current) {
                    swipedRef.current = false;
                    return;
                  }
                  setFullScreen(true);
                }}
              >
                {/* As big as it fits in the area, its thumbnail in its place, the same size, only
                    until it has loaded */}
                <FittedPhoto
                  key={photo.id}
                  sources={pictureLinks}
                  placeholder={photo.thumbUrl}
                  alt={caption}
                  width={photo.width || undefined}
                  height={photo.height || undefined}
                  data-photo-picture=''
                />
              </button>
            )}
            {loadError || actionError ? (
              <div className='absolute inset-x-3 bottom-3 grid gap-2' data-photo-note=''>
                <InlineAlert>{loadError}</InlineAlert>
                <InlineAlert>{actionError}</InlineAlert>
              </div>
            ) : null}
          </div>

          {/* Under the photo: Previous, where it is and Next on the left (at either end the
              button stays, switched off, so nothing moves), and its own buttons on the right */}
          <div className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3' data-photo-controls=''>
            {count > 1 ? (
              <div className='grid grid-flow-col items-center gap-2' data-photo-steps=''>
                <MapIconButton quiet label='Previous photo' onClick={() => step(-1)} disabled={index <= 0}>
                  <IoChevronBack aria-hidden='true' />
                </MapIconButton>
                <p className='min-w-14 text-center text-sm' aria-live='polite'>
                  {`${index + 1} of ${countWords}`}
                </p>
                <MapIconButton quiet label='Next photo' onClick={() => step(1)} disabled={index >= count - 1}>
                  <IoChevronForward aria-hidden='true' />
                </MapIconButton>
              </div>
            ) : (
              <span />
            )}
            {/* Its caption between them where there's room (19 Dec 2026, the user's wish): from lg,
                one line, cut short with … (the whole of it its tooltip). Screen readers have it as
                the dialog's name already. Below lg it's unseen but still the middle cell (never
                display: none, which moved the buttons out of their column) */}
            {caption && !advert ? (
              <p className='invisible truncate text-center text-sm lg:visible' title={caption} aria-hidden='true' data-photo-row-caption=''>
                {caption}
              </p>
            ) : (
              <span />
            )}
            <div className='grid grid-flow-col items-center gap-2' data-photo-actions=''>
              {advert ? null : canChange ? (
                <MapIconButton quiet label={`Edit this ${thing}`} onClick={() => setDetailsOpen(true)} data-photo-edit=''>
                  <FaPen aria-hidden='true' />
                </MapIconButton>
              ) : (
                <MapIconButton quiet label={`About this ${thing}`} onClick={() => setDetailsOpen(true)} data-photo-about=''>
                  <FaInfo aria-hidden='true' />
                </MapIconButton>
              )}
              {canEdit && !isVideo && !advert ? (
                photo.originalUrl ? (
                  <MapIconButton quiet href={photo.originalUrl} download='' label={downloadLabel} data-photo-download=''>
                    <FaDownload aria-hidden='true' />
                  </MapIconButton>
                ) : own ? null : (
                  <MapIconButton quiet disabled label='Download' data-photo-download=''>
                    <FaDownload aria-hidden='true' />
                  </MapIconButton>
                )
              ) : null}
              {canChange && !advert ? (
                <MapIconButton danger busy={deleting} label={`Delete this ${thing}`} onClick={() => setConfirmingDelete(true)} data-photo-delete=''>
                  <FaTrashAlt aria-hidden='true' />
                </MapIconButton>
              ) : null}
            </div>
          </div>
        </div>
      ) : null}

      {/* Everything about it, over the viewer: an editor's edit form, anyone's info */}
      {detailsOpen && photo ? (
        <PhotoDetailsDialog
          photo={photo}
          canEdit={canEdit}
          locked={locked}
          trips={trips}
          onChanged={applyChange}
          onSaved={(saved) => {
            applyChange(saved);
            setDetailsOpen(false);
          }}
          onClose={() => setDetailsOpen(false)}
        />
      ) : null}

      {/* Deleting asks first, in the middle of the screen (as a moment's) */}
      {confirmingDelete ? (
        <ConfirmModal
          portal
          danger
          header={`Delete this ${thing}?`}
          message={`It will be deleted from the map for good. It can’t be brought back.`}
          confirmLabel='Delete'
          onConfirm={handleDelete}
          onClose={() => setConfirmingDelete(false)}
        />
      ) : null}

      {/* Full screen: the same list, stepping it moves this viewer along too */}
      {fullScreen && photo ? (
        <PhotoAlbumViewer
          photos={index >= 0 ? items.map((p) => (p.id === currentId ? photo : p)) : [photo]}
          index={Math.max(index, 0)}
          onIndex={showAt}
          adverts={adverts}
          hasMore={hasMore}
          total={total}
          onLoadMore={loadMore}
          onClose={() => setFullScreen(false)}
        />
      ) : null}
    </Modal>
  );
}

export default PhotoViewer;
