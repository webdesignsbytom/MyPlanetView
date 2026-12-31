import React, { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import GoldSwash from '@/components/common/GoldSwash';
import PlaneArrow from '@/components/common/PlaneArrow';
import HouseSpreadScene from '@/components/plans/HouseSpreadScene';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { fillFrame } from '@/utils/plans/houseFit';
import { SPREAD_ASPECT, SPREAD_DROPS, spreadMinWidth, spreadShows, spreadSize } from '@/utils/plans/houseSpread';
import { tripPinScale } from '@/utils/plans/houseTrip';
// Styles
import '@/styles/houseSpread.css';

/** Whether `el`'s content is taller or wider than it is. */
const overflows = (el) => Boolean(el) && (el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1);

/** `el`'s width less its padding. */
function roomIn(el) {
  const style = getComputedStyle(el);
  return el.clientWidth - (parseFloat(style.paddingLeft) || 0) - (parseFloat(style.paddingRight) || 0);
}

// The faint world's coloured countries (the home page's, styles/home.css)
const GROUND_GROUPS = [1, 2, 3, 4, 5, 7];
// Each ticket tilted a little, as tickets dropped on a desk (the home page's)
const TICKET_TILTS = ['-rotate-1', 'rotate-1', '-rotate-[0.5deg]'];

/** One of the home page's slim navy tickets: its word on the stub behind a punched perforation, its line, its small line. */
function SlimTicket({ ticket, tilt }) {
  return (
    <span
      className={`hs-ticket relative grid overflow-hidden rounded-xl border border-atlas-gold-muted bg-linear-to-b from-(--atlas-raised) to-(--atlas-deep) text-atlas-cream shadow-paper outline-1 outline-offset-[-5px] outline-dashed outline-atlas-gold-muted/70 ${tilt}`}
      data-spread-ticket={ticket.stub}
    >
      <span className='hs-ticket-stub grid place-items-center border-r-2 border-dashed border-atlas-gold-muted/80 bg-linear-to-b from-(--atlas-raised) to-transparent px-1 font-bold uppercase tracking-wider text-atlas-gold'>{ticket.stub}</span>
      <span className='grid content-center gap-[calc(var(--fill-s)*0.3rem)] px-[calc(var(--fill-s)*0.9rem)] py-[calc(var(--fill-s)*0.55rem)]'>
        <span className='hs-ticket-line font-bold leading-snug text-atlas-title'>{ticket.line}</span>
        {ticket.small ? <span className='hs-ticket-small font-semibold uppercase tracking-xl text-atlas-gold'>{ticket.small}</span> : null}
      </span>
      <span className='hs-notch -top-[calc(var(--fill-s)*0.5rem)]' />
      <span className='hs-notch -bottom-[calc(var(--fill-s)*0.5rem)]' />
    </span>
  );
}

/**
 * Our own advert drawn as the home page's top (components/home/HomeHero.jsx; 31 Dec 2026, the user,
 * of the map and trip adverts: "i hate these so much. try some new versions", and of the home page's
 * top: "this screenshot i took looks amazing and would be a better ad"), filling its box exactly:
 * the home page's navy with its faint world across it; the words as its top's (the site's name and a
 * gold line, the hook in big capitals, the gold swash, what it is in italics, the `tickets` as its
 * slim navy tickets, the site's button with its plane) and the photo spread (HouseSpreadScene,
 * `scene`: a map on a deckle-edged print, travel photos over its corners, stamps round them). The
 * box decides the layout (utils/plans/houseFit.js `fillFrame`): a column (the words over the spread,
 * the button under it), a row or a strip (the words on the left, the spread on the right) or one
 * list item (slim: the spread small, the hook, the button). Its lettering scales with the box
 * (--fill-s). Measured as it's laid out: while the words don't fit, or the spread would be too small,
 * it leaves parts out, least needed first (SPREAD_DROPS). Nothing scrolls, nothing spills. One link,
 * telling analytics only which card. In the site's pages' look (atlas-paperwork, the home page's), so
 * its tickets have their round corners wherever it's shown, as the home page's (31 Dec 2026, the
 * user: "they are square not rounded").
 */
function HouseSpreadFill({ cardKey, to, label, hook, info, cta, scene, tickets = [], stops = [], onOpen = null }) {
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
  const frame = size ? fillFrame(size.width, size.height) : null;
  const layout = frame?.layout ?? 'column';
  const scale = frame?.scale ?? 0;
  // The spread's room, measured
  const [roomNode, setRoomNode] = useState(null);
  const room = useBoxSize(roomNode);
  const spread = room ? spreadSize(room.width, room.height) : null;

  // Fitted again once the fonts are in (the fallbacks' words are a different length)
  const [fonts, setFonts] = useState(0);
  useEffect(() => {
    const set = document.fonts;
    if (!set) return undefined;
    let live = true;
    const bump = () => live && setFonts((n) => n + 1);
    set.ready.then(bump);
    set.addEventListener?.('loadingdone', bump);
    return () => {
      live = false;
      set.removeEventListener?.('loadingdone', bump);
    };
  }, []);
  const sizeKey = size ? `${size.width}x${size.height}:${fonts}` : '';
  const fresh = { key: sizeKey, level: 0, tight: false };
  const [fit, setFit] = useState(fresh);
  const { level, tight } = fit.key === sizeKey ? fit : fresh;
  const shows = (part) => spreadShows(layout, level, part);
  const wordsRef = useRef(null);
  const slim = layout === 'slim';
  const spreadWidth = spread?.width ?? 0;

  // After each layout: the tight fit if the button is wider than its room, then a part left out
  // while the words don't fit or the spread is smaller than it may be
  useLayoutEffect(() => {
    if (!scale) return;
    const now = { key: sizeKey, level, tight };
    const words = wordsRef.current;
    if (!words) return;
    const button = node?.querySelector('[data-fill-cta]');
    if (button && !tight && button.getBoundingClientRect().width > roomIn(button.parentElement) + 1) {
      setFit({ ...now, tight: true });
      return;
    }
    if (level >= SPREAD_DROPS[layout].length) return;
    if (overflows(words) || (spreadWidth && spreadWidth < spreadMinWidth(scale, layout))) setFit({ ...now, level: level + 1 });
  }, [sizeKey, level, tight, layout, scale, node, spreadWidth]);

  const kicker = shows('kicker') ? (
    <span data-house-kicker='' data-fill-kicker='' className='grid grid-cols-[auto_minmax(calc(var(--fill-s)*1.5rem),calc(var(--fill-s)*3.5rem))] items-center gap-[calc(var(--fill-s)*0.75rem)] whitespace-nowrap'>
      <span>From My Planet View</span>
      <span className='hs-rule' />
    </span>
  ) : null;
  const heading = (
    <span className='grid justify-items-start gap-[calc(var(--fill-s)*0.7rem)]' data-fill-heading=''>
      {kicker}
      <span data-house-hook='' data-fill-hook='' className='text-balance'>
        {hook}
      </span>
      {shows('swash') ? <GoldSwash className='hs-swash' /> : null}
    </span>
  );
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' className='max-w-prose text-pretty'>
      {info}
    </span>
  ) : null;
  // Inset a little each side, so the tilted tickets' corners stay inside the words
  const ticketList =
    tickets.length && shows('tickets') ? (
      <span data-house-points='' data-fill-points='' className='grid w-full max-w-[calc(var(--fill-s)*26rem)] gap-[calc(var(--fill-s)*0.6rem)] px-1 py-[calc(var(--fill-s)*0.3rem)]'>
        {tickets.map((ticket, i) => (
          <SlimTicket key={ticket.stub} ticket={ticket} tilt={TICKET_TILTS[i % TICKET_TILTS.length]} />
        ))}
      </span>
    ) : null;
  const button = (
    <span data-house-cta='' data-fill-cta='' className='btn-atlas w-max grid-flow-col gap-2 whitespace-nowrap'>
      <span>{cta}</span>
      <PlaneArrow />
    </span>
  );
  const spreadRoom = (className = '') => (
    <span ref={setRoomNode} className={`grid min-h-0 min-w-0 place-items-center ${className}`} data-spread-room=''>
      {spread && spread.width > 0 ? <HouseSpreadScene scene={scene} size={spread} stops={stops} pinScale={tripPinScale(scale, layout) * (spread.width / 640)} /> : null}
    </span>
  );

  let face;
  if (slim) {
    // One list item: the spread small, the hook, the button
    const across = size ? Math.round(Math.max(0, size.height - 8) * SPREAD_ASPECT) : 0;
    face = (
      <span className='hs-pad grid min-h-0 grid-rows-[minmax(0,1fr)] items-center gap-[calc(var(--fill-s)*1rem)]' style={{ gridTemplateColumns: `${across}px minmax(0,1fr) auto` }}>
        {spreadRoom('self-stretch')}
        <span ref={wordsRef} className='grid min-h-0 content-center-safe overflow-hidden'>
          {heading}
        </span>
        <span className='grid'>{button}</span>
      </span>
    );
  } else if (layout === 'row' || layout === 'strip') {
    // The words and the button on the left, the spread on the right
    face = (
      <span className={`hs-pad grid min-h-0 grid-rows-[minmax(0,1fr)] gap-[calc(var(--fill-s)*1.5rem)] ${layout === 'row' ? 'grid-cols-[minmax(0,0.8fr)_minmax(0,1.2fr)]' : 'grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)]'}`}>
        {/* Room at its foot for the button's shadow */}
        <span ref={wordsRef} className={`ground-inset grid min-h-0 content-center-safe justify-items-start overflow-hidden pb-[calc(var(--fill-s)*0.6rem)] ${layout === 'row' ? 'gap-[calc(var(--fill-s)*1.1rem)]' : 'gap-[calc(var(--fill-s)*0.7rem)]'}`}>
          {heading}
          {infoLine}
          {ticketList}
          {button}
        </span>
        {spreadRoom()}
      </span>
    );
  } else {
    // A column: the words, the spread taking what's left, the button
    face = (
      <span className='hs-pad grid min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[auto_minmax(0,1fr)_auto] gap-[calc(var(--fill-s)*1rem)]'>
        <span ref={wordsRef} className='ground-inset grid min-h-0 justify-items-start gap-[calc(var(--fill-s)*0.9rem)] overflow-hidden'>
          {heading}
          {infoLine}
          {ticketList}
        </span>
        {spreadRoom()}
        <span className='grid justify-items-start pb-[calc(var(--fill-s)*0.4rem)]'>{button}</span>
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
      data-house-look='spread'
      data-fill-layout={frame ? layout : undefined}
      data-fill-level={level}
      data-fill-tight={tight ? '' : undefined}
      className={`house-spread atlas-paperwork atlas-band relative isolate grid size-full overflow-hidden text-left font-atlas ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': scale || 1 }}
    >
      <span aria-hidden='true' className='hs-ground hs-ground-land' />
      {GROUND_GROUPS.map((group) => (
        <span key={group} aria-hidden='true' className={`hs-ground hs-ground-visit hs-ground-visit-${group}`} />
      ))}
      <span aria-hidden='true' className='hs-ground hs-ground-edges' />
      <span aria-hidden='true' className='relative grid min-h-0 min-w-0'>
        {face}
      </span>
    </Link>
  );
}

export default HouseSpreadFill;
