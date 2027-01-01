import React, { Suspense, lazy, useCallback, useEffect, useId, useMemo, useRef, useState } from 'react';
// Icons
import { FaPlay } from 'react-icons/fa';
// Hooks
import useModalA11y from '@/hooks/useModalA11y';
import useEscapeKeyLock from '@/hooks/useEscapeKeyLock';
import useWakeLock from '@/hooks/useWakeLock';
import usePrefersReducedMotion from '@/hooks/usePrefersReducedMotion';
import useSlideshowPhotos from '@/hooks/useSlideshowPhotos';
import useSlideshowMoments from '@/hooks/useSlideshowMoments';
import useGalleryOffers from '@/hooks/useGalleryOffers';
import usePlannedTripPlace from '@/hooks/usePlannedTripPlace';
// Components
import PaperStripHeader from '@/components/common/PaperStripHeader';
import InlineAlert from '@/components/common/InlineAlert';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import SlidePhoto from './SlidePhoto';
import SlideVideo from './SlideVideo';
import SlideTitleCard from './SlideTitleCard';
import SlideIntroCard from './SlideIntroCard';
import SlideMomentCard from './SlideMomentCard';
import SlideCaption from './SlideCaption';
import SlideEndCard from './SlideEndCard';
import SlideshowControls from './SlideshowControls';
import SlideshowOffer from './SlideshowOffer';
// Utils
import { getStoredItem, setStoredItem } from '@/utils/functions/safeStorage';
import {
  ADVERT_AROUND,
  DEFAULT_SLIDE_SPEED,
  SLIDE_FETCH_AHEAD,
  SLIDE_SPEEDS,
  SLIDE_SPEED_STORAGE_KEY,
  TITLE_CARD_SECONDS,
  MOMENT_CARD_SECONDS,
  buildSlides,
  newShuffleSeed,
  photoPlace,
  withAdvertSlides,
} from '@/utils/photos/slideshow';
import { formatDay } from '@/utils/functions/dates';
import { photoCaption } from '@/utils/photos/photoCaption';
import { showLink } from '@/utils/shows/showRules';
import { showShare } from '@/utils/sharing/shareLinks';

// The end card's "Share" opens one of these, fetched on the first press
const ShareCardDialog = lazy(() => import('@/components/shareCard/ShareCardDialog'));
const ShowMakerDialog = lazy(() => import('@/components/shows/ShowMakerDialog'));

const SWIPE_PX = 40;
const PRELOAD_AHEAD = 2;
// An Escape this soon after full screen ended was the one that ended it (a browser telling the
// page of the press after the change), so it doesn't close the show too
const ESCAPE_AFTER_FULLSCREEN_MS = 500;

// The viewer's own speed, kept from an earlier show; else `fallback` (a shared slideshow's own)
function storedSpeed(fallback = DEFAULT_SLIDE_SPEED) {
  const value = Number(getStoredItem(SLIDE_SPEED_STORAGE_KEY));
  if (SLIDE_SPEEDS.includes(value)) return value;
  return SLIDE_SPEEDS.includes(fallback) ? fallback : DEFAULT_SLIDE_SPEED;
}

// What a photo is, for its alt text: its caption (a capital first letter), else its place and day
const altFor = (photo) =>
  photoCaption(photo) || [photoPlace(photo), photo.takenAt ? formatDay(photo.takenAt) : null].filter(Boolean).join(', ') || 'Photo';

// Keys that belong to what has focus (typing, a button pressed with Space)
const ownsKey = (target) => Boolean(target?.closest?.('input, textarea, select, [contenteditable="true"]'));

/**
 * A slideshow of a map's photos (worldwide), one country's, or one trip's (docs/FEATURE-
 * PLAN.md, "Slideshows"), full screen over the page. `source` is `{ mapId }`, `{ tripId }`
 * or `{ shareCode }`, with `shotFrom` and `shotTo` (days, `shotTo` not included) for a year's
 * look back's (8 Dec 2026) and `search` for the album's search's ("Play these", 15 Dec 2026: no
 * moments then); `country` keeps one country's. The worldwide show (`titleCards`)
 * puts the country's poster up whenever the country changes.
 *
 * - **Order:** oldest taken first; "Shuffle" starts it again in a new random order (a new
 *   seed each time, so the server pages the same order: docs/API.md, "Slideshows").
 * - **Controls:** play and pause, back and forward, 3, 5 or 8 seconds a photo
 *   (remembered), the arrow keys and Space, a swipe on touch screens, full screen.
 * - **Behind the scenes:** the next pages arrive as it plays; the next two photos are
 *   fetched ahead; the screen stays awake while it plays (useWakeLock); with reduced
 *   motion it cuts from photo to photo with no fade or zoom.
 * - **Screen readers:** a modal dialog; each slide's words are announced when it's moved
 *   by hand, not while it plays by itself (as a carousel does).
 * Viewers never get hidden photos: the API leaves them out.
 * - **Videos** (First Class): a video plays through (muted until its sound button is
 *   pressed), then the show moves on, instead of on the timer; one this browser can't
 *   play shows its poster frame for the usual time (SlideVideo).
 * - **Adverts** (docs/adverts/PLACEMENTS.md, docs/API.md "Travel offers"): where the map's
 *   galleries show cards (`adEvery` set), two slides of their own: one halfway, up for a photo's
 *   time, and one just before the end card, up for twice that (withAdvertSlides; 29 Dec 2026), a
 *   travel offer or our own (SlideshowOffer). The end card has none.
 *   `nextTrip`, `canFetchTrips` and `mapKey` are as for CountryPanel's.
 * - **A shared slideshow** (`source` `{ showCode }`, docs/API.md "Photo slideshows"; 25 Nov
 *   2026): its own photos in its own order, no moments, opening on a card with its title
 *   (`intro`, and `photoCount`), each photo up for `startSpeed` seconds unless this browser
 *   has a speed of its own; `endNote` goes on the end card (the page's "Make your own map").
 * - `onEnd` is called each time the show reaches its end card (a shared map's "Make your own
 *   map" card comes after it: docs/API.md "Where sign-ups come from").
 * - **Share** on the end card (19 Dec 2026, the user's wish): a saved show (`showCode`) its own
 *   link, in the share dialog; any other show, for the map's editors (`makeShow`: `{ mapId,
 *   source, defaultTitle }`, ShowMakerDialog's), "Make a slideshow" with the show's photos ticked,
 *   to save it and get its link. Neither for anyone else. The dialog goes over the show, outside
 *   its stage (whose swipes and keys would move the show behind it), the show's own full screen
 *   left first, as a dialog over the page can't show over it.
 */
function Slideshow({
  source,
  country = null,
  title,
  titleCards = false,
  adEvery = null,
  nextTrip = null,
  canFetchTrips = true,
  mapKey = '',
  intro = null,
  photoCount = null,
  startSpeed = DEFAULT_SLIDE_SPEED,
  endNote = null,
  makeShow = null,
  onEnd,
  onClose,
}) {
  const titleId = useId();
  const playRef = useRef(null);
  const reducedMotion = usePrefersReducedMotion();

  const [shuffle, setShuffle] = useState(false);
  const [seed, setSeed] = useState(newShuffleSeed);
  const [run, setRun] = useState(0);
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(true);
  const [speed, setSpeed] = useState(() => storedSpeed(startSpeed));
  const [readyId, setReadyId] = useState(null);
  // Full screen: the browser's, with the show's own frame in it; or `filled`, the show filling a
  // page already full screen (below)
  const [fullscreen, setFullscreen] = useState(false);
  const [filled, setFilled] = useState(false);
  // The page itself full screen (the phone menu's "Full screen", the F key), not the show's own
  const [pageFullscreen, setPageFullscreen] = useState(false);
  // The show's own full screen, as the browser last said, and when full screen last ended
  const ownFullscreenRef = useRef(false);
  const leftFullscreenAtRef = useRef(-Infinity);
  const [notice, setNotice] = useState(null);
  // Videos: muted until asked (then for the rest of the show), the one that couldn't play
  // (it shows its poster on the timer), and one that ended before the next page arrived
  const [muted, setMuted] = useState(true);
  const [videoFailedId, setVideoFailedId] = useState(null);
  const [videoEndedId, setVideoEndedId] = useState(null);
  // The end card's share dialog (or "Make a slideshow") is open
  const [sharing, setSharing] = useState(false);

  // Escape (useModalA11y's; 2 Jan 2027, the browser test run's finding 29: one Escape left full
  // screen and closed the show too; the user, who first reported it on 19 Dec 2026: "closing the
  // slideshow full screen should not exit the apps full screen mode"). A press the browser takes to leave full
  // screen does only that, as no page can stop it, and the show stays. Over a page that's full
  // screen, the show keeps the key where the browser lets it (useEscapeKeyLock): the page stays
  // full screen, and the first press stops the show filling the screen, the next closes it. A
  // press held down (the browser's "hold Esc to leave full screen") closes nothing.
  const escapeKey = useEscapeKeyLock(pageFullscreen);
  const escapeShow = () => {
    if (escapeKey.held()) return;
    const browserTakesIt = Boolean(document.fullscreenElement) && !escapeKey.kept();
    if (browserTakesIt || Date.now() - leftFullscreenAtRef.current < ESCAPE_AFTER_FULLSCREEN_MS) return;
    if (ownFullscreenRef.current && document.fullscreenElement) document.exitFullscreen().catch(() => {});
    else if (filled) setFilled(false);
    else onClose();
  };
  const dialogRef = useModalA11y(escapeShow);

  const list = useSlideshowPhotos({
    mapId: source.mapId,
    tripId: source.tripId,
    shareCode: source.shareCode,
    showCode: source.showCode,
    shotFrom: source.shotFrom,
    shotTo: source.shotTo,
    search: source.search ?? null,
    // The photos chosen in the photo album ("Play these"): just those
    photos: source.photos ?? null,
    country: country || undefined,
    order: shuffle ? 'shuffle' : 'taken',
    seed,
    run,
  });
  // The map's (or trip's, or country's) dated moments, as cards between the photos of a
  // show in date order (none when shuffled); the show waits for them, so its slides don't move
  // A shared slideshow has none: only the photos chosen for it; nor the album's search ("Play
  // these"), whose photos are a tag's or a landmark's, not the map's story
  const moments = useSlideshowMoments({ source, country, enabled: !shuffle && !source.showCode && !source.search && !source.photos });
  // How many the whole show holds, for its middle advert: the first page's count, a shared show's
  // own, or once every page is in
  const showTotal = list.total ?? photoCount ?? (list.complete ? list.photos.length : null);
  const slides = useMemo(() => {
    if (!moments.ready) return [];
    const built = buildSlides(list.photos, { titleCards, complete: list.complete, moments: moments.moments, intro });
    return adEvery ? withAdvertSlides(built, { total: showTotal }) : built;
  }, [list.photos, titleCards, list.complete, moments, intro, adEvery, showTotal]);
  const slide = slides[index] || null;
  // The show's first photo, which its end card shows again (19 Dec 2026, the user's design)
  const firstPhoto = useMemo(() => slides.find((s) => s.type === 'photo')?.photo ?? null, [slides]);
  const photoNumber = useMemo(() => slides.slice(0, index + 1).filter((s) => s.type === 'photo').length, [slides, index]);
  const canFullscreen = typeof document !== 'undefined' && Boolean(document.fullscreenEnabled);

  // Start again from the first photo: a new order when shuffled (a new show, a new seed)
  const restart = useCallback((nextShuffle) => {
    setShuffle(nextShuffle);
    if (nextShuffle) setSeed(newShuffleSeed());
    setRun((r) => r + 1);
    setIndex(0);
    setReadyId(null);
  }, []);

  const lastIndex = slides.length - 1;
  const next = useCallback(() => setIndex((i) => (i < lastIndex ? i + 1 : i)), [lastIndex]);
  const previous = useCallback(() => setIndex((i) => (i > 0 ? i - 1 : i)), []);
  const atEnd = slide?.type === 'end';
  const onEndRef = useRef(onEnd);
  onEndRef.current = onEnd;
  useEffect(() => {
    if (atEnd) onEndRef.current?.();
  }, [atEnd]);
  const togglePlay = useCallback(() => {
    // Playing again from the end card starts the show over
    if (!playing && atEnd) restart(shuffle);
    setPlaying(!playing);
  }, [playing, atEnd, restart, shuffle]);
  const playAgain = (shuffled) => {
    setPlaying(true);
    restart(shuffled);
  };

  // The server lost its place in the shuffled order (a photo deleted or hidden as it
  // played): start the show again, in a new order
  useEffect(() => {
    if (!list.stale) return;
    setNotice('The photos changed while the show played, so it started again.');
    restart(true);
  }, [list.stale, restart]);

  // The show's adverts: the same cards whichever slide they're on
  const plannedTrip = usePlannedTripPlace(nextTrip, { canFetch: canFetchTrips && Boolean(adEvery) });
  const adverts = useGalleryOffers({
    every: adEvery,
    slotKey: `${mapKey}:show:${country || source.tripId || 'all'}`,
    placement: 'SLIDESHOW',
    country,
    plannedTrip,
    mapId: source.mapId ?? null,
    fill: true,
  });
  const advertCard = useMemo(() => {
    if (slide?.type !== 'advert' || !adverts) return null;
    const before = slides.slice(0, index).filter((s) => s.type === 'photo').slice(-ADVERT_AROUND);
    return adverts.cardAt(slide.slot, before.reverse().map((s) => s.photo));
  }, [slide, adverts, slides, index]);

  const slideId = slide?.id ?? null;
  const slideType = slide?.type ?? null;
  const slideDouble = Boolean(slide?.double);
  // A video that can play moves the show on when it ends, not on the timer
  const playsThrough = slideType === 'photo' && slide.photo.kind === 'VIDEO' && videoFailedId !== slideId;
  // A slide with no picture to wait for is ready at once. (By its id and kind: the list of
  // slides is rebuilt as each page arrives, and that mustn't restart the clock.)
  useEffect(() => {
    if (slideId && slideType !== 'photo') setReadyId(slideId);
  }, [slideId, slideType]);

  // Playing: each slide stays up for the chosen time from when it's ready (a title card
  // no longer than TITLE_CARD_SECONDS); at the end card the show stops
  const hasNext = index < lastIndex;
  useEffect(() => {
    if (!playing || !slideId || readyId !== slideId) return undefined;
    if (slideType === 'end') {
      setPlaying(false);
      return undefined;
    }
    if (!hasNext) return undefined; // the next page is still coming
    // A video moves on when it ends (videoEnded); one that ended while the next page was
    // still coming moves on now
    if (playsThrough && videoEndedId !== slideId) return undefined;
    const seconds = playsThrough
      ? 0
      : slideType === 'advert'
        ? (slideDouble ? 2 : 1) * speed
        : slideType === 'card' || slideType === 'intro'
        ? Math.min(speed, TITLE_CARD_SECONDS)
        : slideType === 'moment'
          ? Math.max(speed, MOMENT_CARD_SECONDS)
          : speed;
    const timer = window.setTimeout(() => setIndex((i) => i + 1), seconds * 1000);
    return () => window.clearTimeout(timer);
  }, [playing, slideId, slideType, slideDouble, readyId, speed, hasNext, playsThrough, videoEndedId]);

  // A video played through: on to the next slide (while the show plays)
  const videoEnded = (id) => {
    if (id !== slideId || !playing) return;
    if (hasNext) setIndex((i) => i + 1);
    else setVideoEndedId(id);
  };
  // Leaving a slide forgets that its video had ended, so coming back plays it again
  useEffect(() => {
    setVideoEndedId(null);
  }, [index]);

  // The next page, before the show gets to the end of this one
  const { loadMore, nextCursor, loading } = list;
  useEffect(() => {
    if (nextCursor && !loading && index >= slides.length - SLIDE_FETCH_AHEAD) loadMore();
  }, [index, slides.length, nextCursor, loading, loadMore]);

  // The next two photos' display copies, fetched ahead so they show at once
  const preloadedRef = useRef(new Map());
  useEffect(() => {
    const ahead = slides.slice(index + 1).filter((s) => s.type === 'photo').slice(0, PRELOAD_AHEAD);
    for (const { photo } of ahead) {
      const url = photo.displayUrl || photo.thumbUrl;
      if (!url || preloadedRef.current.has(url)) continue;
      const image = new Image();
      image.decoding = 'async';
      image.src = url;
      preloadedRef.current.set(url, image);
    }
    // Keep only a few in hand
    for (const url of [...preloadedRef.current.keys()].slice(0, -PRELOAD_AHEAD * 2)) preloadedRef.current.delete(url);
  }, [slides, index]);

  // The screen stays awake while it plays
  useWakeLock(playing && slides.length > 0);

  // Full screen: the show's own frame, followed as the browser enters and leaves it. When the
  // page is full screen already (the phone menu's "Full screen", the F key), the show never asks
  // the browser: leaving a show's full screen inside the page's took the page's away too on a
  // phone, its bars coming back (19 Dec 2026, the user's report). There the show just fills the
  // screen (`filled`), and stops when the page leaves full screen. Only the show's own full screen
  // is ever left by the show (closing, sharing): never the page's (2 Jan 2027, finding 29).
  useEffect(() => {
    const dialog = dialogRef.current;
    const onChange = () => {
      const own = Boolean(dialog) && document.fullscreenElement === dialog;
      ownFullscreenRef.current = own;
      setFullscreen(own);
      setPageFullscreen(Boolean(document.fullscreenElement) && !own);
      if (!document.fullscreenElement) {
        setFilled(false);
        leftFullscreenAtRef.current = Date.now();
      }
    };
    // Opened over a page full screen already: its Escape is kept from the start
    setPageFullscreen(Boolean(document.fullscreenElement) && document.fullscreenElement !== dialog);
    document.addEventListener('fullscreenchange', onChange);
    return () => {
      document.removeEventListener('fullscreenchange', onChange);
      if (dialog && document.fullscreenElement === dialog) document.exitFullscreen().catch(() => {});
    };
  }, [dialogRef]);
  const toggleFullscreen = () => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    if (document.fullscreenElement === dialog) document.exitFullscreen().catch(() => {});
    else if (filled) setFilled(false);
    else if (document.fullscreenElement) setFilled(true);
    else dialog.requestFullscreen?.().catch(() => {});
  };

  // The speed is remembered in this browser
  const chooseSpeed = (seconds) => {
    setSpeed(seconds);
    setStoredItem(SLIDE_SPEED_STORAGE_KEY, String(seconds));
  };

  // Keys anywhere while it's open: arrows step, Space plays and pauses (a focused button
  // takes its own Space press). Escape is useModalA11y's (escapeShow, above). None while the
  // share dialog is over it (its own fields and buttons take them).
  useEffect(() => {
    if (sharing) return undefined;
    const onKeyDown = (e) => {
      if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || ownsKey(e.target)) return;
      if (e.key === 'ArrowRight') {
        e.preventDefault();
        next();
      } else if (e.key === 'ArrowLeft') {
        e.preventDefault();
        previous();
      } else if (e.key === ' ' && !e.target?.closest?.('button, a')) {
        e.preventDefault();
        togglePlay();
      }
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [next, previous, togglePlay, sharing]);

  // Sharing from the end card: out of the show's own full screen first
  const canShare = Boolean(source.showCode || makeShow);
  const openShare = () => {
    const dialog = dialogRef.current;
    if (dialog && document.fullscreenElement === dialog) document.exitFullscreen().catch(() => {});
    setSharing(true);
  };
  const showTitle = intro || title;
  const shareWords = source.showCode
    ? showShare({ link: showLink(window.location.origin, source.showCode), title: showTitle, own: false })
    : null;

  // Opening: focus goes to Play (useModalA11y put it on the first control, the close stamp)
  useEffect(() => {
    playRef.current?.querySelector('button')?.focus();
  }, []);

  // A swipe on a touch screen: left for the next, right for the one before
  const swipeRef = useRef(null);
  const swipeHandlers = {
    onPointerDown: (e) => {
      swipeRef.current = { x: e.clientX, y: e.clientY };
    },
    onPointerUp: (e) => {
      const start = swipeRef.current;
      swipeRef.current = null;
      if (!start) return;
      const dx = e.clientX - start.x;
      const dy = e.clientY - start.y;
      if (Math.abs(dx) < SWIPE_PX || Math.abs(dx) < Math.abs(dy) * 1.5) return;
      if (dx < 0) next();
      else previous();
    },
    onPointerCancel: () => {
      swipeRef.current = null;
    },
  };

  const empty = !list.loading && !list.error && list.complete && !list.photos.length;
  const counter = slide?.type === 'photo' ? `Photo ${photoNumber}${list.complete ? ` of ${list.photos.length}` : ''}` : '';

  // On a phone, either way up, the show fills the screen and a photo its whole stage, with no
  // margin or padding round either; on its side the bars above and below are half height
  // (29 Dec 2026, the user's wishes: "its not filling the screen", "no padding at all around the
  // images", "make the top and bottom rows wiht the buttons half the height")
  const bareStage = slide?.type === 'photo' || slide?.type === 'advert';

  return (
    <>
    <div className={`fixed inset-0 z-50 grid bg-scrim ${filled ? '' : 'nophone:p-4'}`} onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div
        ref={dialogRef}
        role='dialog'
        aria-modal='true'
        aria-labelledby={titleId}
        data-fills-screen={filled ? '' : undefined}
        // Navy on every page, light or dark mode: a player, its photos on the dark
        data-keep-navy=''
        // A plain brown edge, not ticket-edge: its dashed inner frame ran just under the top
        // edge, the stage covered it, and the header's and footer's perforations cut across
        // it (16 Nov 2026, the user: the dashed border merged with the real one)
        className={`grid h-full min-h-0 w-full grid-rows-[auto_minmax(0,1fr)_auto] overflow-hidden border-2 border-poster-brown bg-paper-cream text-colour4 shadow-paper ${
          filled ? '' : 'sm:mx-auto sm:max-w-6xl'
        }`}
      >
        <PaperStripHeader titleId={titleId} title={title} onClose={onClose} closeLabel='Close the slideshow' slimSideways />

        <div
          {...swipeHandlers}
          data-slide-id={slide?.id ?? ''}
          data-slide-kind={slide?.type ?? ''}
          data-slide-index={index}
          // One fixed cell, so the photo's max-h-full and max-w-full have a size to keep to
          className={`paper-aged relative grid min-h-0 touch-pan-y grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center overflow-hidden p-3 text-poster-ink sm:p-6 ${bareStage ? 'phone:p-0' : ''}`}
          data-slide-bare={bareStage ? '' : undefined}
        >
          {list.error ? (
            <InlineAlert>{list.error}</InlineAlert>
          ) : empty ? (
            <p className='font-travel text-xl uppercase tracking-wide'>No photos to play yet.</p>
          ) : !slide ? (
            // The panels' loading page filling the stage (20 Dec 2026, the user's wish: a plain
            // spinner on the navy looked bare): the dashed ring turning round a play stamp, over
            // the faint passport stamps
            <div data-slideshow-loading='' className='grid h-full min-h-0 w-full grid-rows-[minmax(0,1fr)] self-stretch justify-self-stretch'>
              <PanelEmptyState busy shape='fill' icon={<FaPlay className='translate-x-[8%]' />} title='Loading the photos…' />
            </div>
          ) : slide.type === 'photo' && slide.photo.kind === 'VIDEO' ? (
            <SlideVideo
              key={slide.id}
              photo={slide.photo}
              alt={altFor(slide.photo)}
              playing={playing}
              muted={muted}
              onMutedChange={setMuted}
              reducedMotion={reducedMotion}
              onReady={setReadyId}
              onEnded={videoEnded}
              onFailed={setVideoFailedId}
            />
          ) : slide.type === 'photo' ? (
            <SlidePhoto key={slide.id} photo={slide.photo} alt={altFor(slide.photo)} reducedMotion={reducedMotion} onReady={setReadyId} />
          ) : slide.type === 'intro' ? (
            <SlideIntroCard key={slide.id} title={slide.title} photoCount={photoCount} />
          ) : slide.type === 'card' ? (
            <SlideTitleCard key={slide.id} countryCode={slide.countryCode} first={!slides.slice(0, index).some((s) => s.type === 'card')} />
          ) : slide.type === 'moment' ? (
            <SlideMomentCard key={slide.id} moment={slide.moment} />
          ) : slide.type === 'advert' ? (
            <SlideshowOffer key={slide.id} card={advertCard} onLeave={onClose} />
          ) : (
            <SlideEndCard
              photo={firstPhoto}
              onPlayAgain={() => playAgain(false)}
              onShuffleAndPlay={() => playAgain(true)}
              onShare={canShare ? openShare : null}
            >
              {endNote}
            </SlideEndCard>
          )}
        </div>

        <footer className='grid gap-3 border-t-2 border-dashed border-poster-brown px-4 py-3 sm:px-6 sideways:gap-1 sideways:py-0.5'>
          {/* Only the controls show here (16 Nov 2026, the user's wish: no caption or count
              under the slide). What's on screen is for screen readers, read out when the
              show is moved by hand (not while it plays by itself) */}
          <p className='sr-only' aria-live={playing ? 'off' : 'polite'} aria-atomic='true'>
            <SlideCaption slide={slide} photoCount={list.photos.length} counter={counter} />
          </p>
          {notice ? <InlineAlert tone='info'>{notice}</InlineAlert> : null}
          <SlideshowControls
            playing={playing}
            onPlayPause={togglePlay}
            onPrevious={previous}
            onNext={next}
            canPrevious={index > 0}
            canNext={hasNext}
            shuffle={shuffle}
            onShuffle={() => restart(!shuffle)}
            speed={speed}
            onSpeed={chooseSpeed}
            fullscreen={fullscreen || filled}
            canFullscreen={canFullscreen}
            onFullscreen={toggleFullscreen}
            playRef={playRef}
          />
        </footer>
      </div>
    </div>
    {sharing ? (
      <Suspense fallback={null}>
        {shareWords ? (
          <ShareCardDialog
            link={{ url: shareWords.link, message: shareWords.message, subject: shareWords.subject, contentType: shareWords.contentType }}
            title={`Share ${shareWords.name}`}
            onClose={() => setSharing(false)}
          />
        ) : (
          <ShowMakerDialog
            mapId={makeShow.mapId}
            source={makeShow.source}
            defaultTitle={makeShow.defaultTitle}
            startWith={list.photos}
            onClose={() => setSharing(false)}
          />
        )}
      </Suspense>
    ) : null}
    </>
  );
}

export default Slideshow;
