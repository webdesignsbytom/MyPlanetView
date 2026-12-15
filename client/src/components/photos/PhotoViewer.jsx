import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
// Icons
import { FaDownload, FaPen, FaTrashAlt } from 'react-icons/fa';
import { IoChevronBack, IoChevronForward } from 'react-icons/io5';
// Api
import { deletePhoto, getPhoto } from '@/api/travelApi';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
// Components
import Modal from '@/components/common/Modal';
import ConfirmModal from '@/components/modals/ConfirmModal';
import MapIconButton from '@/components/map/MapIconButton';
import InlineAlert from '@/components/common/InlineAlert';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import PhotoAlbumViewer from './PhotoAlbumViewer';
import PhotoEditForm from './PhotoEditForm';
import PhotoLandmarkList from './PhotoLandmarkList';
import PhotoTagList from './PhotoTagList';
import PhotoThemeLine from '@/components/themes/PhotoThemeLine';
import { PHOTO_THEMES_ON } from '@/utils/constants/features';
import VideoPlayer from './VideoPlayer';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
// Utils
import { countryName } from '@/utils/map/countries';
import { formatDay } from '@/utils/functions/dates';
import { formatVideoLength } from '@/utils/photos/videoLength';

// One photo, large. Editors can change it, confirm landmark matches, download the best
// copy kept (the original, which keeps its location, or on an Economy map the print copy:
// `bestCopy`) and delete it. Link visitors pass `shareCode`.
// A video (First Class; docs/API.md, "Videos") plays from Cloudflare Stream (VideoPlayer);
// one still converting says so and is checked again every few seconds. It has no
// landmark tools (landmark stamps come from photos) and no download: Stream keeps no
// original file to hand back.
// `locked`: an editor whose email address isn't verified yet sees the photo (and can
// download the original) but can't change it, and is told why.
//
// It opens at once (17 Nov 2026, the user's wish: a spinner after tapping a photo already
// on screen): `photo` is the photo as its gallery had it (with its screen-sized copy, the
// galleries ask for `display`), shown straight away over its thumbnail, while the photo's
// own reply (its themes, the download link, the landmark suggestions) loads behind it.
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
  const [editing, setEditing] = useState(false);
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

  // A video Cloudflare is still converting (editors only): opening it again asks Stream on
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
      setEditing(false);
      setConfirmingDelete(false);
      setActionError(null);
    },
    [items],
  );
  const step = useCallback((by) => showAt(index + by), [showAt, index]);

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

  // The arrow keys step too, outside fields, a video's controls, the edit form and full screen
  const keysOn = !editing && !fullScreen;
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
  const title = photo?.caption || (photo?.takenAt ? `${noun} from ${formatDay(photo.takenAt)}` : noun);
  const thing = isVideo ? 'video' : 'photo';
  const count = items.length;
  // Its thumbnail (already on screen in the gallery) behind the screen-sized copy, which
  // paints over it once it has arrived
  const thumbBehind = photo?.thumbUrl && photo.displayUrl ? { backgroundImage: `url("${photo.thumbUrl}")` } : undefined;
  // The photo's own buttons: editors', none while its form is open. A photo's download waits
  // for its own reply (the signed link); until then it's there, switched off, so nothing moves
  const showActions = canEdit && !editing;
  const downloadLabel = photo?.bestCopy === 'PRINT' ? 'Download print copy' : 'Download original';

  return (
    <Modal title={title} onClose={onClose} widest fill bare>
      {/* Opened with only its id (a passport stamp): nothing to show until its reply */}
      {!photo && !loadError ? (
        <div className='grid place-items-center py-10' role='status'>
          <LoadingSpinner md />
          <span className='sr-only'>Opening photo…</span>
        </div>
      ) : null}
      {!photo ? (
        <div className='grid pe-12'>
          <InlineAlert>{loadError}</InlineAlert>
        </div>
      ) : null}

      {photo ? (
        <div
          className='grid gap-x-5 gap-y-3 [grid-template-areas:"top"_"picture"_"controls"_"details"] md:grid-cols-[minmax(0,1fr)_17rem] md:grid-rows-[auto_auto] md:[grid-template-areas:"picture_details"_"controls_details"]'
          data-photo-viewer=''
        >
          {/* On a phone the close stamp's room above the picture; beside it from md */}
          <div aria-hidden='true' className='h-10 [grid-area:top] md:hidden' />

          <div className='grid h-[55vh] content-start justify-items-center [grid-area:picture] md:h-[70vh]' data-photo-stage-box=''>
            {isVideo ? (
              <VideoPlayer key={photo.id} photo={photo} checking={checking} onRefresh={checkVideo} />
            ) : (
              <button
                type='button'
                aria-label={`Show ${title} full screen`}
                className='grid max-h-full max-w-full cursor-zoom-in touch-pan-y justify-items-center'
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
                <img
                  key={photo.id}
                  src={photo.displayUrl || photo.thumbUrl}
                  alt={photo.caption || ''}
                  width={photo.width || undefined}
                  height={photo.height || undefined}
                  style={thumbBehind}
                  // The photo's own shape, as big as the box allows (its width and height give
                  // the shape before it loads), with its thumbnail filling it meanwhile; the box
                  // is the same height for every photo, so the row under it never moves; its
                  // corners a little rounded
                  className='h-auto max-h-[55vh] w-auto max-w-full rounded-lg bg-cover bg-center bg-no-repeat md:max-h-[70vh]'
                  data-photo-picture=''
                />
              </button>
            )}
          </div>

          {/* Under the photo: Previous, where it is and Next on the left (at either end the
              button stays, switched off, so nothing moves), and its own buttons on the right */}
          <div className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 [grid-area:controls]' data-photo-controls=''>
            {count > 1 ? (
              <div className='grid grid-flow-col items-center gap-2' data-photo-steps=''>
                <MapIconButton quiet label='Previous photo' onClick={() => step(-1)} disabled={index <= 0}>
                  <IoChevronBack aria-hidden='true' />
                </MapIconButton>
                <p className='min-w-14 text-center text-sm' aria-live='polite'>
                  {`${index + 1} of ${count}${hasMore ? '+' : ''}`}
                </p>
                <MapIconButton quiet label='Next photo' onClick={() => step(1)} disabled={index >= count - 1}>
                  <IoChevronForward aria-hidden='true' />
                </MapIconButton>
              </div>
            ) : (
              <span />
            )}
            <span />
            <div className='grid grid-flow-col items-center gap-2' data-photo-actions=''>
              {showActions && !locked ? (
                <MapIconButton quiet label={`Edit this ${thing}`} onClick={() => setEditing(true)} data-photo-edit=''>
                  <FaPen aria-hidden='true' />
                </MapIconButton>
              ) : null}
              {showActions && !isVideo ? (
                photo.originalUrl ? (
                  <MapIconButton quiet href={photo.originalUrl} label={downloadLabel} data-photo-download=''>
                    <FaDownload aria-hidden='true' />
                  </MapIconButton>
                ) : own ? null : (
                  <MapIconButton quiet disabled label='Download' data-photo-download=''>
                    <FaDownload aria-hidden='true' />
                  </MapIconButton>
                )
              ) : null}
              {showActions && !locked ? (
                <MapIconButton danger busy={deleting} label={`Delete this ${thing}`} onClick={() => setConfirmingDelete(true)} data-photo-delete=''>
                  <FaTrashAlt aria-hidden='true' />
                </MapIconButton>
              ) : null}
            </div>
          </div>

          {/* One column the details keep to: an auto column grew to their widest row, and
              its buttons ran 17px onto the dialog's edge (19 Nov 2026, the audit). From md it
              starts under the close stamp, beside the photo */}
          <div className='grid min-w-0 grid-cols-[minmax(0,1fr)] content-start gap-4 [grid-area:details] md:pt-12' data-photo-details=''>
            {photo.caption ? (
              <p className='break-words font-semibold leading-snug' data-photo-caption=''>
                {photo.caption}
              </p>
            ) : null}
            <dl className='grid gap-1 text-sm'>
              {photo.takenAt ? (
                <div className='grid grid-cols-reg gap-2'>
                  <dt className='font-medium'>Taken</dt>
                  <dd>{formatDay(photo.takenAt)}</dd>
                </div>
              ) : null}
              {isVideo && photo.durationS ? (
                <div className='grid grid-cols-reg gap-2'>
                  <dt className='font-medium'>Length</dt>
                  <dd>{formatVideoLength(photo.durationS)}</dd>
                </div>
              ) : null}
              {photo.countryCode ? (
                <div className='grid grid-cols-reg gap-2'>
                  <dt className='font-medium'>Country</dt>
                  <dd>{countryName(photo.countryCode)}</dd>
                </div>
              ) : null}
              {photo.hidden ? <p className='text-status-warning'>Hidden from viewers</p> : null}
            </dl>
            <InlineAlert>{loadError}</InlineAlert>

            {editing ? (
              <PhotoEditForm
                photo={photo}
                trips={trips}
                onCancel={() => setEditing(false)}
                onSaved={(saved) => {
                  applyChange(saved);
                  setEditing(false);
                }}
              />
            ) : isVideo ? null : (
              <PhotoLandmarkList photo={photo} canEdit={canEdit && !locked} onChanged={applyChange} />
            )}
            {/* Its tags (15 Dec 2026, the user's wish: "display any image tags and allow people
                to add new tags"): from the photo's own reply, or its gallery's */}
            {editing ? null : <PhotoTagList key={photo.id} photo={photo} canEdit={canEdit && !locked} onChanged={applyChange} />}
            {/* The monthly themes it's in, and entering this month's (editors; docs/API.md
                "Photo themes"): from the photo's own reply */}
            {!PHOTO_THEMES_ON || editing || isVideo || !own ? null : <PhotoThemeLine photo={photo} canEdit={canEdit && !locked && !shareCode} onChanged={applyChange} />}
            {/* The bucket list items it was ticked off with (10 Dec 2026, the user's wish: photos
                "tagged as a bucket list item"): from the photo's own reply */}
            {editing || !photo.bucketItems?.length ? null : (
              <p className='text-sm' data-photo-bucket=''>
                <span className='font-semibold'>Bucket list:</span> {photo.bucketItems.map((item) => item.title).join(', ')}
              </p>
            )}

            <InlineAlert>{actionError}</InlineAlert>
            {canEdit && locked ? <VerifyFirstNote action='change or delete photos' /> : null}
          </div>
        </div>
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
          hasMore={hasMore}
          onLoadMore={loadMore}
          onClose={() => setFullScreen(false)}
        />
      ) : null}
    </Modal>
  );
}

export default PhotoViewer;
