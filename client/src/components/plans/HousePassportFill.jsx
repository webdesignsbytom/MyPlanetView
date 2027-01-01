import React, { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons: Feather's, as the shop's
import { FiCheck } from 'react-icons/fi';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import EntryStamp from '@/components/passport/EntryStamp';
import LandmarkStamp from '@/components/passport/LandmarkStamp';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { PASSPORT_DROPS, passportFrame, passportPictureMin, passportStampsFit } from '@/utils/plans/housePassportFit';
// Styles
import '@/styles/housePassport.css';

// The book's paper: its faint printed rings (PassportLeaf's)
const RINGS = 'bg-[repeating-radial-gradient(circle_at_50%_45%,transparent_0_14px,color-mix(in_oklab,var(--colour9)_7%,transparent)_14px_15px)]';
// An open spread's pages: two, the fold between
const OPEN = new Set(['spread', 'strip', 'slim']);

/**
 * The visa page's stamps filling the room they're given (utils/plans/housePassportFit.js
 * `passportStampsFit`): the country's entry stamp (EntryStamp's) and its landmarks' (LandmarkStamp's),
 * printed clean and turned as the book turns them, set out the way that draws them biggest, the
 * entry stamp alone where the landmarks would be too small to read (`entryOnly`, or a list item's).
 */
function PassportStamps({ entry, stamps, entryOnly = false }) {
  const [node, setNode] = useState(null);
  const room = useBoxSize(node);
  const fit = room ? passportStampsFit(room.width, room.height, entry.countryCode, stamps, { entryOnly }) : null;
  return (
    <span ref={setNode} data-house-art='stamps' data-stamps-arrangement={fit?.arrangement} className='grid size-full min-h-0 min-w-0 place-items-center'>
      {fit ? (
        <span className='relative block' style={{ width: fit.width, height: fit.height }}>
          {fit.stamps.map((item) => (
            <span key={item.key} data-stamp-kind={item.kind} className='absolute grid' style={{ left: item.left, top: item.top, width: item.width }}>
              {item.kind === 'entry' ? (
                <EntryStamp countryCode={entry.countryCode} status='VISITED' enteredOn={entry.enteredOn} worn={false} />
              ) : (
                <LandmarkStamp stamp={item.stamp} countryCode={entry.countryCode} worn={false} />
              )}
            </span>
          ))}
        </span>
      ) : null}
    </span>
  );
}

/**
 * The passport advert drawn as a page of the passport book, filling its box exactly, whatever its
 * size (31 Dec 2026, the user's wishes: every advert fits "any size the advert will appear in", each
 * set in its own look, and "a passport has nothing to do with the scrap book"). The book as
 * PassportBook draws it: Business's navy cover showing round the page to the box's edges, the cream
 * paper with its faint printed rings and the page block's edges, the running head ("My Planet View"
 * and "Passport") over a dashed rule, the page number at the foot; on a wide box the book open, the
 * fold down the middle. The words as a visa page has them: the hook in the lettering of a country's
 * name, `note` under it as its status line ("Free on every plan"), what you get (`info`), the points
 * and the button (btn-atlas, the plane after its words); the page's stamps, Japan's entry stamp
 * (`entry`) and three landmarks' (`stamps`), as big as their room. The box decides the shape
 * (`passportFrame`, from the ticket adverts' fillFrame): one page, the open book, or one list item.
 * Measured as it's laid out: while the words don't fit, it leaves parts out, least needed first
 * (PASSPORT_DROPS), and the stamps go when they'd be too small to read. Nothing scrolls, nothing
 * spills. Always the light paper, its own ground on a light or a dark page. One link, as
 * HouseCardPassport's, telling analytics only which card.
 */
function HousePassportFill({ cardKey, to, label, hook, info, note = '', entry, stamps = [], points = [], cta, onOpen = null }) {
  const seen = useCallback(() => trackHouseCardShown(cardKey), [cardKey]);
  const seenRef = useSeenOnce(seen);
  const [node, setNode] = useState(null);
  const ref = useCallback(
    (el) => {
      seenRef(el);
      setNode(el);
    },
    [seenRef],
  );
  const size = useBoxSize(node);
  const frame = size ? passportFrame(size.width, size.height) : null;
  const layout = frame?.layout ?? 'column';
  const shape = frame?.shape ?? 'page';
  const scale = frame?.scale ?? 0;
  const open = OPEN.has(shape);

  // Fitted again once the fonts are in (the fallback's words are a different length)
  const [fonts, setFonts] = useState(0);
  useEffect(() => {
    let live = true;
    document.fonts?.ready.then(() => live && setFonts(1));
    return () => {
      live = false;
    };
  }, []);
  // What's left out so far for this size (`dropped`), the tight fit, the running head's short
  // form, and a list item's line of what it is under its button rather than beside it
  const sizeKey = size ? `${size.width}x${size.height}:${fonts}` : '';
  const fresh = { key: sizeKey, dropped: [], tight: 0, shortHead: false, sideStack: false };
  const [fit, setFit] = useState(fresh);
  const current = fit.key === sizeKey ? fit : fresh;
  const { dropped, tight, shortHead, sideStack } = current;
  const shows = (part) => !dropped.includes(part);
  const headRef = useRef(null);
  const pictureRef = useRef(null);

  // After each layout: the running head's short form if it's wider than its page, the tight fit if
  // the button's wider than its room (tighter still if it still is), then a part left out while a
  // face's words don't fit (each face its own, PASSPORT_DROPS), then the stamps if they're smaller
  // than a stamp can be read
  useLayoutEffect(() => {
    if (!scale || !node) return;
    const now = { key: sizeKey, dropped, tight, shortHead, sideStack };
    const head = headRef.current;
    if (head && !shortHead && [...head.children].some((part) => part.scrollWidth > part.clientWidth + 1)) {
      setFit({ ...now, shortHead: true });
      return;
    }
    const button = node.querySelector('[data-fill-cta]');
    const holder = button?.closest('[data-fill-face]');
    if (button && holder && tight < 2) {
      const pad = getComputedStyle(holder);
      const room = holder.clientWidth - (parseFloat(pad.paddingLeft) || 0) - (parseFloat(pad.paddingRight) || 0);
      if (button.getBoundingClientRect().width > room + 1) {
        setFit({ ...now, tight: tight + 1 });
        return;
      }
    }
    for (const face of node.querySelectorAll('[data-fill-face]')) {
      if (!(face.scrollHeight > face.clientHeight + 1 || face.scrollWidth > face.clientWidth + 1)) continue;
      // A list item's line of what it is squeezed beside its button: under it first
      if (face.dataset.fillFace === 'side' && shape === 'slim' && !sideStack && !dropped.includes('info')) {
        setFit({ ...now, sideStack: true });
        return;
      }
      const next = (face.dataset.fillDrops || '').split(' ').find((part) => part && !dropped.includes(part));
      if (next) {
        setFit({ ...now, dropped: [...dropped, next] });
        return;
      }
    }
    const picture = pictureRef.current?.getBoundingClientRect();
    if (picture && !dropped.includes('picture') && Math.min(picture.width, picture.height) < passportPictureMin(scale, layout)) setFit({ ...now, dropped: [...dropped, 'picture'] });
  }, [node, sizeKey, dropped, tight, shortHead, sideStack, shape, layout, scale]);

  const drops = PASSPORT_DROPS[shape];
  const facing = (face) => ({ 'data-fill-face': face, 'data-fill-drops': drops[face]?.join(' ') ?? '' });
  const withPicture = Boolean(entry) && shows('picture');
  const listItem = shape === 'slim' || shape === 'slimLeaf';

  const head =
    !listItem && shows('head') ? (
      <span
        ref={headRef}
        data-house-kicker=''
        data-fill-head=''
        className={`grid whitespace-nowrap border-b border-dashed border-colour9/50 text-center font-travel uppercase tracking-2xl text-colour9 ${open ? 'grid-cols-2' : 'grid-cols-[minmax(0,1fr)]'}`}
      >
        {open ? (
          <>
            <span className='overflow-hidden'>{CompanyName}</span>
            <span className='overflow-hidden'>Passport</span>
          </>
        ) : (
          <span className='overflow-hidden'>{shortHead ? CompanyName : `${CompanyName} · Passport`}</span>
        )}
      </span>
    ) : (
      <span />
    );
  const foot =
    !listItem && shows('foot') ? (
      <span data-fill-foot='' className={`grid font-travel text-colour9 ${open ? 'grid-cols-2' : 'text-center'}`}>
        {open ? (
          <>
            <span className='text-left'>12</span>
            <span className='text-right'>13</span>
          </>
        ) : (
          <span>13</span>
        )}
      </span>
    ) : (
      <span />
    );
  const heading = (
    <span className='grid gap-[calc(var(--fill-s)*0.4rem)]' data-fill-heading=''>
      <span data-house-hook='' data-fill-hook='' className='text-balance font-travel uppercase text-colour6'>
        {hook}
      </span>
      {note && shows('note') ? (
        <span data-fill-note='' className='text-colour9'>
          {note}
        </span>
      ) : null}
    </span>
  );
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' className='max-w-prose text-pretty'>
      {info}
    </span>
  ) : null;
  const pointList =
    points.length && shows('points') && !listItem && shape !== 'strip' ? (
      <span data-house-points='' data-fill-points='' className='grid gap-y-[calc(var(--fill-s)*0.4rem)]'>
        {points.map((point) => (
          <span key={point} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-2'>
            <FiCheck className='translate-y-[0.2em] text-colour9' />
            <span>{point}</span>
          </span>
        ))}
      </span>
    ) : null;
  const button = (
    <span data-house-cta='' data-fill-cta='' className='btn-atlas w-max grid-flow-col gap-2 whitespace-nowrap'>
      <span>{cta}</span>
      <PlaneArrow />
    </span>
  );
  const picture = (className = '', entryOnly = false, style = undefined) =>
    withPicture ? (
      <span ref={pictureRef} data-fill-picture='' className={`grid min-h-0 min-w-0 ${className}`} style={style}>
        <PassportStamps entry={entry} stamps={stamps} entryOnly={entryOnly} />
      </span>
    ) : null;
  // A list item's entry stamp as wide as the page is tall, twice over (its shape), at most two
  // fifths of its page
  const slimPicture = (() => {
    if (!size || !listItem) return 0;
    const edge = Math.max(8, 8 * scale);
    const pad = Math.max(6, 8 * scale);
    const page = open ? (size.width - 2 * edge) / 2 : size.width - 2 * edge;
    return Math.round(Math.min((size.height - 2 * edge - 2 * pad) * 2, page * 0.4));
  })();
  // The stamps' room on one page: never more than this tall, the room past it shared out
  const pictureCap = Math.round(340 * (scale || 1));
  const pictureMin = passportPictureMin(scale || 1, layout);
  const gap = 'gap-[calc(var(--fill-s)*0.9rem)]';

  let body;
  if (shape === 'page') {
    const rows = ['auto', infoLine ? 'auto' : null, withPicture ? `minmax(${pictureMin}px,${pictureCap}px)` : null, pointList ? 'auto' : null, 'auto'].filter(Boolean);
    body = (
      <span {...facing('words')} className={`fill-pad grid min-h-0 content-evenly overflow-hidden ${gap}`} style={{ gridTemplateRows: rows.join(' ') }}>
        {heading}
        {infoLine}
        {picture('size-full')}
        {pointList}
        {button}
      </span>
    );
  } else if (shape === 'leaf') {
    body = (
      <span
        {...facing('words')}
        className='fill-pad grid min-h-0 grid-rows-[minmax(0,1fr)] gap-[calc(var(--fill-s)*1.5rem)] overflow-hidden'
        style={{ gridTemplateColumns: withPicture ? 'minmax(0,1fr) minmax(0,0.75fr)' : 'minmax(0,1fr)' }}
      >
        <span className={`grid min-h-0 content-center-safe justify-items-start ${gap}`}>
          {heading}
          {infoLine}
          {pointList}
          {button}
        </span>
        {picture('size-full')}
      </span>
    );
  } else if (shape === 'spread') {
    body = (
      <span className='grid min-h-0 grid-cols-2 grid-rows-[minmax(0,1fr)]'>
        <span {...facing('words')} className={`fill-pad grid min-h-0 content-center-safe justify-items-start overflow-hidden ${gap}`}>
          {heading}
          {infoLine}
          {pointList}
          {button}
        </span>
        <span className='fill-pad grid min-h-0 grid-rows-[minmax(0,1fr)]'>{picture('size-full')}</span>
      </span>
    );
  } else if (shape === 'strip') {
    body = (
      <span className='grid min-h-0 grid-cols-2 grid-rows-[minmax(0,1fr)]'>
        <span {...facing('words')} className={`fill-pad grid min-h-0 content-center-safe justify-items-start overflow-hidden ${gap}`}>
          {heading}
          {infoLine}
        </span>
        <span
          {...facing('side')}
          className={`fill-pad grid min-h-0 content-center-safe justify-items-center overflow-hidden ${gap}`}
          style={{ gridTemplateRows: withPicture ? 'minmax(0,1fr) auto' : 'auto' }}
        >
          {picture('size-full')}
          {button}
        </span>
      </span>
    );
  } else if (shape === 'slim') {
    body = (
      <span className='grid min-h-0 grid-cols-2 grid-rows-[minmax(0,1fr)]'>
        <span
          {...facing('words')}
          className='fill-pad grid min-h-0 grid-rows-[minmax(0,1fr)] items-center-safe gap-[calc(var(--fill-s)*1rem)] overflow-hidden'
          style={{ gridTemplateColumns: withPicture ? `${slimPicture}px minmax(0,1fr)` : 'minmax(0,1fr)' }}
        >
          {picture('size-full', true)}
          {heading}
        </span>
        <span
          {...facing('side')}
          className={`fill-pad grid min-h-0 overflow-hidden ${sideStack || !infoLine ? 'content-center-safe justify-items-start gap-[calc(var(--fill-s)*0.4rem)]' : 'grid-cols-[minmax(0,1fr)_auto] grid-rows-[minmax(0,1fr)] items-center-safe gap-[calc(var(--fill-s)*1rem)]'}`}
        >
          {infoLine}
          {button}
        </span>
      </span>
    );
  } else {
    body = (
      <span
        {...facing('words')}
        className='fill-pad grid min-h-0 grid-rows-[minmax(0,1fr)] items-center-safe gap-[calc(var(--fill-s)*1rem)] overflow-hidden'
        style={{ gridTemplateColumns: withPicture ? `${slimPicture}px minmax(0,1fr) auto` : 'minmax(0,1fr) auto' }}
      >
        {picture('size-full', true)}
        <span className='grid min-h-0 content-center-safe gap-[calc(var(--fill-s)*0.3rem)]'>
          {heading}
          {infoLine}
        </span>
        {button}
      </span>
    );
  }

  return (
    <Link
      ref={ref}
      to={to}
      onClick={() => {
        trackHouseCardChosen(cardKey);
        onOpen?.();
      }}
      aria-label={label}
      data-house-card={cardKey}
      data-house-look='passport'
      data-fill-layout={frame ? layout : undefined}
      data-fill-shape={frame ? shape : undefined}
      data-fill-dropped={dropped.join(' ')}
      data-fill-level={dropped.length}
      data-fill-tight={tight || undefined}
      className={`passport-fill poster-look passport-business relative isolate grid size-full overflow-hidden text-left [color-scheme:light] ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': scale || 1 }}
    >
      {/* The cover round the page, to the box's edges (its shadow inside the box) */}
      <span aria-hidden='true' className='passport-board absolute inset-0 -z-[1]' />
      <span
        aria-hidden='true'
        className={`passport-pages relative grid min-h-0 grid-cols-[minmax(0,1fr)] bg-paper-cream ${RINGS} text-colour4 ${open ? 'bg-[length:50%_100%]' : ''}`}
        style={{ gridTemplateRows: listItem ? 'minmax(0,1fr)' : 'auto minmax(0,1fr) auto' }}
      >
        {listItem ? null : head}
        {body}
        {listItem ? null : foot}
        {open ? <span className='passport-fold pointer-events-none absolute inset-y-0 left-1/2 w-[calc(var(--fill-s)*3rem)] -translate-x-1/2' /> : null}
      </span>
    </Link>
  );
}

export default HousePassportFill;
