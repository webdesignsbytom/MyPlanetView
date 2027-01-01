import React, { useCallback, useEffect, useId, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { IoChevronBack, IoChevronForward } from 'react-icons/io5';
// Components
import Button from '@/components/common/Button';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Hooks
import useMediaQuery from '@/hooks/useMediaQuery';
import useMapSettings from '@/hooks/useMapSettings';
import PassportCover from './PassportCover';
import PassportPhotoPage from './PassportPhotoPage';
import PassportPetPage from './PassportPetPage';
import PassportVisaPage from './PassportVisaPage';
import PassportBackPage from './PassportBackPage';
// Utils
import { PAGE_ZOOM_STEPS, bookFitHeight, bookLeaves, coverBoard, passportCover, phoneBookFit, visaLeafIndex } from '@/utils/passport/passportBook';
import { bookSerial } from '@/utils/passport/bearerRequest';
import { distanceUnitFor } from '@/utils/map/distanceUnits';
import { screenHeight } from '@/utils/layout/screenHeight';

const SWIPE_PX = 50;

// Two sets of travellers' pages' zooms (key → zoom) the same
const sameZooms = (a, b) => {
  const keys = Object.keys(a);
  return keys.length === Object.keys(b).length && keys.every((key) => a[key] === b[key]);
};

// How a page turns: a fade with reduced motion; a slide on phones (and touch screens),
// where pages are swiped; else a 3D page turn round the spine
function turnStyle() {
  if (typeof window === 'undefined' || !window.matchMedia) return 'fade';
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return 'fade';
  if (window.matchMedia('(max-width: 767px), (pointer: coarse)').matches) return 'slide';
  return 'turn';
}

// The 3D turn (wide screens) is a real book's: one sheet of paper turns on the spine in the
// middle, its front the earlier spread's right-hand page (or the cover) and its back the later
// spread's left-hand page. Beneath it, the earlier spread's left-hand page and the later one's
// right-hand page stay where they are until the sheet covers or uncovers them, so no page
// shows that a real book wouldn't. Forward the sheet turns from right to left; back, the other way.
const TURN_MS = 700;
const TURN_EASING = 'cubic-bezier(0.45, 0, 0.25, 1)';
// The closed cover lies in the middle, one page wide. Opening, it first slides across to the
// right-hand side, where its spine meets the middle, then turns; closing, the same backwards.
const COVER_TURN_MS = 950;
const SLIDE = 0.3; // the share of a cover's turn spent sliding
const LEFT_HALF = 'inset(0 50% 0 0)';
const RIGHT_HALF = 'inset(0 0 0 50%)';
const HIDDEN = 'inset(0 0 0 100%)';
// A clip held through the turn, or one that switches at a share of it
const hold = (clip) => [{ clipPath: clip }, { clipPath: clip }];
const switchAt = (share, before, after) => [
  { clipPath: before, offset: 0 },
  { clipPath: before, offset: share },
  { clipPath: after, offset: share + 0.001 },
  { clipPath: after, offset: 1 },
];
// The sheet darkens as it rises off the page and lightens as it lands
const dims = (from, to, start) => [
  { filter: `brightness(${from})`, offset: 0 },
  { filter: `brightness(${from})`, offset: start },
  { filter: `brightness(${to})`, offset: 1 },
];

// Opened at a place's page (`openAt`): how long the closed cover shows before it opens
const OPEN_AT_DELAY_MS = 600;

// The keys that turn the page, unless they're for a field, a dialog or the map
const TURN_KEYS = { ArrowLeft: -1, ArrowRight: 1 };
const KEEPS_ITS_KEYS = 'input, select, textarea, [contenteditable="true"], [role="dialog"], [role="application"]';

/**
 * The passport as a book (docs/FEATURE-PLAN.md, "The passport"): the cover, the travellers' pages,
 * a visa page per country and the totals, one page at a time. Pages turn with the buttons
 * under the book, the page list, the left and right arrow keys, a swipe on a phone, or a
 * double-click (turnByDoubleClick, below); a real page turn on wide screens (TURN_MS,
 * above), a slide on phones, a fade with reduced motion. The book's words can't be selected,
 * like printed paper (a double-click used to highlight the cover's). Each page is a section
 * with its own h2; the page number and name are announced as it turns.
 * `openAt` (a place's code: the celebration's "Open passport", 24 Nov 2026, the user's wish)
 * shows the closed cover a moment, then opens the book straight to that place's page: the
 * cover's own opening, the new page on the back of the turning sheet, the pages between
 * skipped. A place the book has no page for leaves it on the cover.
 * The leather is the owner's plan's, or the colour chosen for the cover (`map.passportColour`,
 * 26 Nov 2026: coverBoard), and so is the foil lettering (`map.passportLettering`, gold or
 * silver, 27 Nov 2026).
 * The pets' pages follow the travellers' (1 Jan 2027, the user's wish: PassportPetPage);
 * `petEdit` (`{ onEditPhoto, locked }`) is for the map's editors, as `travellerEdit`.
 */
function PassportBook({ passport, onOpenPhoto, openAt = null, travellerEdit = null, petEdit = null }) {
  const bookId = useId();
  // Two travellers a spread on a wide screen (a page each), one a page on a phone
  const wide = useMediaQuery('(min-width: 768px)');
  const leaves = useMemo(() => bookLeaves(passport, { perLeaf: wide ? 2 : 1 }), [passport, wide]);
  // The totals' distance in the viewer's unit (their map setting kept in this browser, else
  // miles for a map whose home is in the US or the UK), as the map's statistics show it
  const { settings } = useMapSettings();
  const distanceUnit = distanceUnitFor(settings.distanceUnit, passport.map.homeCountryCode);
  const [index, setIndex] = useState(0);
  // While a page turns: { from, dir, style, cover }, `cover` when the cover opens or closes
  const [turn, setTurn] = useState(null);
  const at = Math.min(index, leaves.length - 1);
  const currentRef = useRef(null);
  const slidingRef = useRef(null);
  const underRef = useRef(null);
  const sheetRef = useRef(null);
  const frontRef = useRef(null);
  const backRef = useRef(null);
  const swipeRef = useRef(null);
  const bookRef = useRef(null);
  const barRef = useRef(null);

  // What the travellers' pages need to show without scrolling (11 Dec 2026, the user's wish; on
  // phones too since 19 Dec 2026): each drawn once, hidden, at its natural height, in a layout
  // pass before the screen paints (`measuring`), then gone; drawn again when the passport
  // changes or the window's width does. Each page's `need` (the whole page) and `content` (the
  // part a phone draws smaller to fit, PassportLeaf's zoom). Rounds are numbered: a request
  // arriving as a measurement ends (on the first load, the passport's) is never lost.
  const [pages, setPages] = useState([]);
  const [round, setRound] = useState(0);
  const [measuredRound, setMeasuredRound] = useState(-1);
  const measuring = measuredRound !== round;
  const measureRef = useRef(null);
  useEffect(() => setRound((n) => n + 1), [passport, wide]);
  useEffect(() => {
    let width = window.innerWidth;
    const onResize = () => {
      if (window.innerWidth === width) return;
      width = window.innerWidth;
      setRound((n) => n + 1);
    };
    window.addEventListener('resize', onResize);
    return () => window.removeEventListener('resize', onResize);
  }, []);
  useLayoutEffect(() => {
    if (!measuring) return;
    const copies = measureRef.current ? [...measureRef.current.children] : [];
    const book = bookRef.current;
    // The book's own edges (its leather's border) round the leaf
    const edges = book ? book.offsetHeight - book.clientHeight : 0;
    const byKey = new Map();
    for (const copy of copies) {
      const key = copy.dataset.leafKey;
      const step = Number(copy.dataset.zoomStep);
      const content = copy.querySelector('[data-leaf-content]')?.offsetHeight ?? 0;
      const page = byKey.get(key) ?? { key, need: 0, content: 0, steps: [] };
      if (step === 1) Object.assign(page, { need: copy.offsetHeight + edges, content });
      else page.steps.push({ zoom: step, content });
      byKey.set(key, page);
    }
    setPages([...byKey.values()]);
    setMeasuredRound(round);
  }, [measuring, round]);
  // Measured again once a face the pages use has loaded (TravelFont loads when the book first
  // draws it): drawn in a stand-in face, the pages measured shorter or taller than they are
  useEffect(() => {
    const fonts = typeof document !== 'undefined' ? document.fonts : null;
    if (!fonts?.addEventListener) return undefined;
    const again = () => setRound((n) => n + 1);
    fonts.addEventListener('loadingdone', again);
    return () => fonts.removeEventListener('loadingdone', again);
  }, []);

  // Wide screens: the book a little taller than fits between its top and its page bar under it,
  // and as tall as its travellers' pages need (bookFitHeight). Phones (19 Dec 2026, the user's
  // wish: the cover and the first page fit on the screen): a passport's shape as wide as the
  // screen, taller where the travellers' pages need it as far as book and bar fit, a page still
  // too tall drawn smaller (phoneBookFit). Measured again when the window or anything above it
  // changes size; by the screen's height with the browser's bars showing, so a phone's toolbar
  // sliding away as the page scrolls doesn't move it.
  const [fit, setFit] = useState(null);
  useLayoutEffect(() => {
    const book = bookRef.current;
    const bar = barRef.current;
    if (!book || !bar) return undefined;
    const measure = () => {
      const viewport = screenHeight();
      const next = wide
        ? {
            height: bookFitHeight({
              viewport,
              top: book.getBoundingClientRect().top + window.scrollY,
              bar: bar.offsetHeight,
              need: Math.max(0, ...pages.map((page) => page.need)),
            }),
            zooms: {},
          }
        : phoneBookFit({ viewport, bar: bar.offsetHeight, width: book.offsetWidth, pages });
      setFit((now) => (now && now.height === next.height && sameZooms(now.zooms, next.zooms) ? now : next));
    };
    measure();
    window.addEventListener('resize', measure);
    const watcher = typeof ResizeObserver === 'function' ? new ResizeObserver(measure) : null;
    watcher?.observe(document.body);
    watcher?.observe(bar);
    return () => {
      window.removeEventListener('resize', measure);
      watcher?.disconnect();
    };
  }, [pages, wide]);
  const fitHeight = fit?.height ?? null;

  const go = useCallback(
    (to) => {
      if (to < 0 || to >= leaves.length || to === at) return;
      setTurn({ from: at, dir: to > at ? 1 : -1, style: turnStyle(), cover: leaves[Math.min(at, to)]?.kind === 'cover' });
      setIndex(to);
    },
    [at, leaves],
  );
  const goRef = useRef(go);
  const goToRef = useRef(go);
  const atRef = useRef(at);
  useEffect(() => {
    goRef.current = (step) => go(at + step);
    goToRef.current = go;
    atRef.current = at;
  }, [go, at]);

  // Opened at a place's page: once, from the cover, unless a page was turned meanwhile. Marked
  // done only when it turns, so React's second run of effects in development still opens it.
  const openAtIndex = useMemo(() => visaLeafIndex(leaves, openAt), [leaves, openAt]);
  const openedAtRef = useRef(false);
  useEffect(() => {
    if (openedAtRef.current || openAtIndex <= 0) return undefined;
    const timer = setTimeout(() => {
      openedAtRef.current = true;
      if (atRef.current === 0) goToRef.current(openAtIndex);
    }, OPEN_AT_DELAY_MS);
    return () => clearTimeout(timer);
  }, [openAtIndex]);

  // The arrow keys turn the page anywhere on the page, but not in a field, a dialog (the
  // photo viewer) or while a dialog is open
  useEffect(() => {
    const onKeyDown = (e) => {
      const step = TURN_KEYS[e.key];
      if (!step || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (e.target?.closest?.(KEEPS_ITS_KEYS) || document.querySelector('[aria-modal="true"]')) return;
      e.preventDefault();
      goRef.current(step);
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, []);

  // The turn itself, run before the browser paints (Web Animations, so it ends cleanly and a
  // quick second press cancels the first)
  useLayoutEffect(() => {
    if (!turn) return undefined;
    const current = currentRef.current;
    const animations = [];
    if (turn.style === 'fade') {
      animations.push(current?.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' }));
    } else if (turn.style === 'slide') {
      const options = { duration: 300, easing: 'cubic-bezier(0.2, 0.7, 0.3, 1)' };
      animations.push(current?.animate([{ transform: `translateX(${turn.dir * 100}%)` }, { transform: 'translateX(0)' }], options));
      animations.push(
        slidingRef.current?.animate([{ transform: 'translateX(0)' }, { transform: `translateX(${-turn.dir * 100}%)` }], { ...options, fill: 'forwards' }),
      );
    } else {
      // The sheet's motion is written forwards (right to left) and played backwards to turn
      // back. The pages beneath are clipped to the half that shows: forward, the new spread's
      // right-hand page (none while the closed cover slides across); back, the earlier
      // spread's left-hand page (none of the cover, which is on the sheet), with the later
      // spread's right-hand page beside it until the sheet lands on it.
      const forward = turn.dir > 0;
      const duration = turn.cover ? COVER_TURN_MS : TURN_MS;
      const flipsFrom = turn.cover ? SLIDE : 0;
      const sheet = { duration, fill: 'forwards', direction: forward ? 'normal' : 'reverse' };
      const frames = turn.cover
        ? [
            { transform: 'translateX(-25%) rotateY(0deg)', offset: 0, easing: 'ease-in-out' },
            { transform: 'translateX(0) rotateY(0deg)', offset: SLIDE, easing: TURN_EASING },
            { transform: 'translateX(0) rotateY(-180deg)', offset: 1 },
          ]
        : [
            { transform: 'rotateY(0deg)', easing: TURN_EASING },
            { transform: 'rotateY(-180deg)' },
          ];
      animations.push(sheetRef.current?.animate(frames, sheet));
      animations.push(frontRef.current?.animate(dims(1, 0.6, flipsFrom), sheet));
      animations.push(backRef.current?.animate(dims(0.6, 1, flipsFrom), sheet));
      if (forward) {
        animations.push(current?.animate(turn.cover ? switchAt(SLIDE, HIDDEN, RIGHT_HALF) : hold(RIGHT_HALF), { duration }));
      } else {
        animations.push(current?.animate(hold(turn.cover ? HIDDEN : LEFT_HALF), { duration }));
        if (turn.cover) animations.push(underRef.current?.animate(switchAt(1 - SLIDE, RIGHT_HALF, HIDDEN), { duration, fill: 'forwards' }));
      }
    }
    const running = animations.filter(Boolean);
    let done = false;
    Promise.all(running.map((animation) => animation.finished))
      .then(() => {
        if (!done) setTurn((now) => (now === turn ? null : now));
      })
      .catch(() => {});
    return () => {
      done = true;
      running.forEach((animation) => animation.cancel());
    };
  }, [turn]);

  const headingFor = (leaf) => `${bookId}-${leaf.key}`;
  // `headingId`: a measuring copy's own, so no id is on the page twice; a copy is measured at
  // full size, laid out for `measureZoom`
  const renderLeaf = (i, headingId = null, measureZoom = 1) => {
    const leaf = leaves[i];
    if (!leaf) return null;
    const pageNumber = i + 1;
    switch (leaf.kind) {
      case 'cover':
        return <PassportCover map={passport.map} headingId={headingFor(leaf)} />;
      case 'travellers':
        // This page's travellers: one a page, the owner and co-owners first
        return (
          <PassportPhotoPage
            travellers={leaf.travellers}
            // Everyone on the map, for the bearer's request on a spread with one traveller
            everyone={passport.travellers ?? []}
            bookNumber={passport.map.id ? bookSerial(passport.map.id) : null}
            pageNumber={pageNumber}
            headingId={headingId || headingFor(leaf)}
            // A phone: drawn smaller where it would otherwise not fit the screen
            zoom={headingId ? 1 : (fit?.zooms[leaf.key] ?? 1)}
            measureZoom={measureZoom}
            // The map's editors change each traveller's photo and signature here (25 Nov 2026)
            {...(travellerEdit || {})}
          />
        );
      case 'pets':
        // This page's pets (1 Jan 2027), laid out and drawn to fit as the travellers' pages
        return (
          <PassportPetPage
            pets={leaf.pets}
            pageNumber={pageNumber}
            headingId={headingId || headingFor(leaf)}
            zoom={headingId ? 1 : (fit?.zooms[leaf.key] ?? 1)}
            measureZoom={measureZoom}
            {...(petEdit || {})}
          />
        );
      case 'visa':
        return (
          <PassportVisaPage
            page={leaf.page}
            pageNumber={pageNumber}
            headingId={headingFor(leaf)}
            onOpenPhoto={onOpenPhoto}
          />
        );
      default:
        return (
          <PassportBackPage
            totals={passport.totals}
            hasVisas={passport.pages.length > 0}
            pageNumber={pageNumber}
            headingId={headingFor(leaf)}
            distanceUnit={distanceUnit}
          />
        );
    }
  };

  // A double-click turns the page as a hand would (the keyboard has the buttons and arrow
  // keys): on the closed cover it opens it; on an open spread (wide screens), on the
  // left-hand page it turns back and on the right-hand page on; on one page (phones), on.
  // Not on a control (a stamp, a button, a link), which has its own job.
  const turnByDoubleClick = (e) => {
    if (e.target.closest?.('a, button, input, select, textarea, label, [role="button"]')) return;
    // The cover itself, not the empty space beside it on wide screens
    if (leaves[at]?.kind === 'cover') return e.target.closest?.('[data-cover]') ? go(at + 1) : undefined;
    const box = e.currentTarget.getBoundingClientRect();
    const spread = window.matchMedia?.('(min-width: 768px)').matches;
    go(spread && e.clientX < box.left + box.width / 2 ? at - 1 : at + 1);
  };
  const pageListId = `${bookId}-pages`;
  // The closed cover is one page wide on wide screens, in the middle. An open page sits on
  // the cover's leather, which shows round it as on a real passport.
  // The cover's one cell is the leaf's own size (never the cover's: on a phone it's as tall as
  // the book and as wide as a passport of that height allows, PassportCover)
  const leafFrame = (i) => (leaves[i]?.kind === 'cover' ? 'grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] justify-items-center' : 'passport-board p-2 sm:p-2.5');
  // On a phone, the old page sliding out
  const sliding = turn?.style === 'slide' ? turn.from : null;
  // A 3D turn: the sheet between the earlier spread and the later one, and the page that
  // stays put beside the live one while it turns (forward, the earlier spread's left-hand
  // page, which the cover hasn't got; back, the later spread's right-hand page)
  const sheet = turn?.style === 'turn' ? { early: Math.min(turn.from, at), late: Math.max(turn.from, at) } : null;
  const under = !sheet ? null : turn.dir > 0 ? (turn.cover ? null : { leaf: sheet.early, clip: LEFT_HALF }) : { leaf: sheet.late, clip: RIGHT_HALF };

  return (
    <section aria-label='Passport book' className='grid gap-4'>
      {/* The book in its own look, the poster's, on a page in the atlas look (poster-look: 3 Dec
          2026, the user's wish: the passport keeps its look), its page bar in the page's. The
          pointing hand over the closed cover and the open pages (11 Dec 2026, the user's wish),
          as a double-click turns them; never the empty space beside the closed cover. Its
          height once measured (above); until then a passport's shape on a phone, 40rem wider up */}
      <div
        ref={bookRef}
        data-book-height={fitHeight ?? undefined}
        style={{ ...coverBoard(passport.map.passportColour, passport.map.passportLettering), ...(fitHeight ? { '--book-h': `${fitHeight}px` } : {}) }}
        className={`poster-look relative grid min-h-0 touch-pan-y select-none grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] perspective-[2200px] [&_.passport-board]:cursor-pointer [&_[data-cover]]:cursor-pointer ${fitHeight ? 'h-(--book-h)' : 'aspect-[88/125] md:aspect-auto md:h-[40rem]'} ${passportCover(passport.map.plan).look} ${turn?.style === 'slide' ? 'overflow-hidden' : ''}`}
        onPointerDown={(e) => {
          if (e.pointerType !== 'mouse') swipeRef.current = { x: e.clientX, y: e.clientY };
        }}
        onPointerUp={(e) => {
          const start = swipeRef.current;
          swipeRef.current = null;
          if (!start) return;
          const dx = e.clientX - start.x;
          const dy = e.clientY - start.y;
          if (Math.abs(dx) > SWIPE_PX && Math.abs(dx) > Math.abs(dy) * 1.5) go(at + (dx < 0 ? 1 : -1));
        }}
        onPointerCancel={() => {
          swipeRef.current = null;
        }}
      >
        {/* The travellers' and pets' pages at their natural height, hidden, for one layout pass
            (`pages`); on a phone, each laid out for every zoom it might be drawn at too */}
        {measuring ? (
          <div ref={measureRef} aria-hidden='true' inert className='invisible absolute inset-x-0 top-0 grid content-start' data-measuring-leaves=''>
            {leaves.flatMap((leaf, i) =>
              leaf.kind === 'travellers' || leaf.kind === 'pets'
                ? [1, ...(wide ? [] : PAGE_ZOOM_STEPS)].map((step, s) => (
                    <div key={`${leaf.key}-${s}`} className={`grid ${leafFrame(i)}`} data-leaf-key={leaf.key} data-zoom-step={step}>
                      {renderLeaf(i, `${bookId}-measure-${leaf.key}-${s}`, step)}
                    </div>
                  ))
                : [],
            )}
          </div>
        ) : null}
        {sliding !== null ? (
          <div ref={slidingRef} aria-hidden='true' inert className={`absolute inset-0 grid ${leafFrame(sliding)}`}>
            {renderLeaf(sliding)}
          </div>
        ) : null}
        {under ? (
          <div ref={underRef} aria-hidden='true' inert className={`absolute inset-0 grid ${leafFrame(under.leaf)}`} style={{ clipPath: under.clip }}>
            {renderLeaf(under.leaf)}
          </div>
        ) : null}
        <div ref={currentRef} key={leaves[at]?.key} className={`relative grid min-h-0 ${leafFrame(at)}`} onDoubleClick={turnByDoubleClick}>
          {renderLeaf(at)}
        </div>
        {sheet ? (
          // Front: the earlier spread's right-hand page, or the closed cover on the right-hand
          // side (the motion slides it there from the middle). Back: the later spread's
          // left-hand page, turned over so it reads right once the sheet lands on the left.
          <div ref={sheetRef} aria-hidden='true' inert className='absolute inset-0 z-10 grid transform-3d'>
            <div
              ref={frontRef}
              className={`absolute inset-0 grid backface-hidden ${turn.cover ? 'justify-items-end' : leafFrame(sheet.early)}`}
              style={turn.cover ? undefined : { clipPath: RIGHT_HALF }}
            >
              {renderLeaf(sheet.early)}
            </div>
            <div
              ref={backRef}
              className={`absolute inset-0 grid backface-hidden [transform:rotateY(180deg)] ${leafFrame(sheet.late)}`}
              style={{ clipPath: LEFT_HALF }}
            >
              {renderLeaf(sheet.late)}
            </div>
          </div>
        ) : null}
      </div>

      {/* The page list between the two buttons, in one row on every screen; on phones the
          buttons are arrows alone (17 Nov 2026, the user's wish), named "Previous page" and
          "Next page" all the same, and as tall as the list (items-stretch) */}
      {/* Under the book on every screen, never floating over it (27 Nov 2026, the user's wish:
          from 19 Nov it was kept at the window's foot on wide screens, over the book's foot);
          the book is sized so the two fit together once scrolled to, which stays put as the
          pages turn. */}
      <nav
        ref={barRef}
        aria-label='Passport pages'
        className='paper-aged ticket-edge z-10 grid grid-cols-[auto_minmax(0,1fr)_auto] items-stretch gap-3 rounded-lg px-3 py-3 text-poster-ink sm:px-4'
      >
        <Button quiet onClick={() => go(at - 1)} disabled={at === 0}>
          <IoChevronBack aria-hidden='true' />
          <span className='sr-only sm:not-sr-only'>Previous page</span>
        </Button>
        <div className='grid content-center justify-items-center'>
          <PlainOptionSelect
            id={pageListId}
            ariaLabel='Go to a page'
            value={String(at)}
            onChange={(e) => go(Number(e.target.value))}
            options={leaves.map((leaf, i) => ({ value: String(i), label: `${i + 1}. ${leaf.label}` }))}
            // Its words centred, in the box and the open list (11 Dec 2026, the user's wish)
            className='app-select-centred w-full max-w-xs'
          />
          {/* Announces each turn; the list above already shows the page, so it isn't drawn
              (drawn, it pushed the list above the buttons) */}
          <p role='status' className='sr-only'>
            Page {at + 1} of {leaves.length}: {leaves[at]?.label}
          </p>
        </div>
        <Button quiet onClick={() => go(at + 1)} disabled={at === leaves.length - 1}>
          <span className='sr-only sm:not-sr-only'>Next page</span>
          <IoChevronForward aria-hidden='true' />
        </Button>
      </nav>
    </section>
  );
}

export default PassportBook;
