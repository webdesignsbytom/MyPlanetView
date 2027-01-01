import React, { Suspense, lazy, useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons: the trip planner's
import { FaHome } from 'react-icons/fa';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import GoldSwash from '@/components/common/GoldSwash';
import PlaneArrow from '@/components/common/PlaneArrow';
import LuggageTag from '@/components/map/LuggageTag';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { fillFrame } from '@/utils/plans/houseFit';
import { TRIP_AREA_LEAST, TRIP_DROPS, tripAreaMin, tripPinScale, tripShows } from '@/utils/plans/houseTrip';
import { countdownWords } from '@/utils/trips/tripCountdown';
// Styles
import '@/styles/houseTrip.css';

// The map, with the outlines of every country, loaded on its own once the advert has measured its box
const HouseTripMap = lazy(() => import('./HouseTripMap'));

const overflows = (el) => Boolean(el) && (el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1);

/**
 * The trip planner's route (its "Plan the route": home, the stops, home again, on a gold line) as a
 * row: each stop's number as the trip map's pin has it (navy, a gold edge, its number in cream),
 * its place and days under it; home a house in the planner's gold.
 */
function Route({ stops, refFn }) {
  const points = [
    { key: 'home', label: 'Home' },
    ...stops.map((stop, at) => ({ key: `stop-${at + 1}`, number: at + 1, label: stop.place, days: stop.days })),
    { key: 'home-again', label: 'Home again' },
  ];
  const end = `${50 / points.length}%`;
  return (
    <span ref={refFn} data-house-trip-route='' className='relative grid w-full' style={{ gridTemplateColumns: `repeat(${points.length}, minmax(0, 1fr))` }}>
      <span aria-hidden='true' data-house-trip-line='' className='absolute h-0.5 bg-atlas-gold-muted' style={{ left: end, right: end }} />
      {points.map((point) => (
        <span key={point.key} data-house-trip-point={point.number ?? 'home'} className='relative grid content-start justify-items-center gap-[calc(var(--fill-s)*0.3rem)] px-0.5 text-center'>
          <span
            data-house-trip-disc=''
            className={`grid place-items-center rounded-full border-2 font-bold leading-none ${point.number ? 'border-atlas-gold bg-atlas-night text-atlas-cream' : 'border-atlas-gold-muted bg-atlas-deep text-atlas-gold'}`}
          >
            {point.number ?? <FaHome />}
          </span>
          <span data-house-trip-place='' className={`text-balance font-bold uppercase leading-tight tracking-wide ${point.number ? '' : 'text-atlas-muted'}`}>
            {point.label}
          </span>
          {point.days ? (
            <span data-house-trip-days='' className='whitespace-nowrap text-atlas-muted'>
              {point.days}
            </span>
          ) : null}
        </span>
      ))}
    </span>
  );
}

/** Whether the route is too narrow to read: wider than its room, or a place or its days wider than its column. */
function crampedRoute(route) {
  if (route.scrollWidth > route.clientWidth + 1) return true;
  return [...route.querySelectorAll('[data-house-trip-point]')].some((cell) => [...cell.children].some((part) => part.getBoundingClientRect().width > cell.clientWidth + 1));
}

/**
 * The countdown to the next trip as the map shows it (TripCountdownTag's luggage tag): "12 days
 * until Japan In Spring", and under it that it's an example, with its days.
 */
function CountdownTag({ title, countdown, dates, refFn = null, className = '' }) {
  return (
    <LuggageTag as='span' ref={refFn} data-house-trip-tag='' className={`trip-tag max-w-full ${className}`}>
      <span className='grid gap-[calc(var(--fill-s)*0.2rem)]'>
        <span data-house-trip-countdown='' className='font-semibold leading-snug'>
          {countdownWords(title, countdown)}
        </span>
        <span data-house-trip-example='' className='leading-snug'>
          Example trip · {dates}
        </span>
      </span>
    </LuggageTag>
  );
}

/**
 * Our advert for trips (the map's trips page), drawn as a trip itself (31 Dec 2026, the user's
 * wish: each set of adverts in its own look), filling its box exactly whatever its size, as the
 * ticket adverts do (HouseTicketFill; docs/adverts/PLACEMENTS.md). Its ground, to the box's edges,
 * is the trip's map (HouseTripMap): the trip planner's world in its countries' colours, and on it
 * an example trip's stops as the trip page's map marks them, numbered pins joined by the dashed
 * route, each with its days; the map's countdown to it floats over the map as its luggage tag
 * does; and the trip page's navy card holds the words: a kicker in the planner's gold, the hook in
 * capitals as a trip's title with the gold swash under it, what it is, the planner's route (home,
 * the stops, home again, on its gold line) and the button. The example (`title`, `dates`,
 * `countdown`, `stops`: the card's `tripPlan`) is fixed, so nothing reads the date. The box
 * decides the layout (utils/plans/houseFit.js `fillFrame`): a column (the map's open part over
 * the card), a row (the card left, the map right), a strip (the map left, the card right) or a slim
 * one, one list item (the map's stops in a stub, the words, the tag, the button). Measured as it's
 * laid out: the tight fit when the button is wider than its room; the route goes when it's too
 * narrow; while the words don't fit it leaves parts out (TRIP_DROPS), then the map's open part;
 * the open part goes when it's too small for the pins, the tag when it leaves them no room.
 * Nothing scrolls, nothing spills. One link, telling analytics only which card.
 */
function HouseTripFill({ cardKey, to, label, hook, info, cta, title, dates, countdown, stops = [], onOpen = null }) {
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
  const drops = TRIP_DROPS[layout];

  // Fitted again once the fonts are in (the fallback's words are a different length)
  const [fonts, setFonts] = useState(0);
  useEffect(() => {
    let live = true;
    document.fonts?.ready.then(() => live && setFonts(1));
    return () => {
      live = false;
    };
  }, []);
  const sizeKey = size ? `${size.width}x${size.height}:${fonts}` : '';
  const fresh = { key: sizeKey, level: 0, picture: true, tag: true, route: true, tight: false };
  const [fit, setFit] = useState(fresh);
  const current = fit.key === sizeKey ? fit : fresh;
  const { level, picture: pictureOn, tag: tagOn, route: routeOn, tight } = current;
  const shows = (part) => tripShows(layout, level, part);
  const cardRef = useRef(null);
  const wordsRef = useRef(null);
  const areaRef = useRef(null);
  const tagRef = useRef(null);
  const routeRef = useRef(null);
  const pinScale = tripPinScale(scale, layout);

  // After each layout: the tight fit if the button is wider than its room; the route left out if
  // it's too narrow; a part left out while the words don't fit, then the map's open part; the open
  // part if it's too small for the pins; the tag if it leaves them no room
  useLayoutEffect(() => {
    if (!scale) return;
    const now = { key: sizeKey, level, picture: pictureOn, tag: tagOn, route: routeOn, tight };
    const card = cardRef.current;
    const button = card?.querySelector('[data-fill-cta]');
    if (button && !tight && layout !== 'slim') {
      const pad = getComputedStyle(card);
      const room = card.clientWidth - (parseFloat(pad.paddingLeft) || 0) - (parseFloat(pad.paddingRight) || 0);
      if (button.getBoundingClientRect().width > room + 1) {
        setFit({ ...now, tight: true });
        return;
      }
    }
    if (routeOn && routeRef.current && crampedRoute(routeRef.current)) {
      setFit({ ...now, route: false });
      return;
    }
    const overflowing = overflows(card) || overflows(wordsRef.current);
    if (overflowing && level < drops.length) {
      setFit({ ...now, level: level + 1 });
      return;
    }
    if (overflowing && pictureOn) {
      setFit({ ...now, picture: false });
      return;
    }
    const area = areaRef.current?.getBoundingClientRect();
    if (pictureOn && area && Math.min(area.width, area.height) < TRIP_AREA_LEAST) {
      setFit({ ...now, picture: false });
      return;
    }
    // The tag over the map: wider than the open part, or leaving the pins under it too little room
    const tag = layout === 'slim' ? null : tagRef.current?.getBoundingClientRect();
    if (tagOn && tag && area && (tag.width > area.width + 1 || area.bottom - tag.bottom < 72 * pinScale)) setFit({ ...now, tag: false });
  }, [sizeKey, level, pictureOn, tagOn, routeOn, tight, layout, scale, drops, pinScale]);

  // Where the map's open part is, under its tag, for the map to put the stops in its middle:
  // measured after every layout, kept while it's the same
  const [geom, setGeom] = useState(null);
  useLayoutEffect(() => {
    if (!node || !size) return;
    const box = node.getBoundingClientRect();
    const cell = areaRef.current?.getBoundingClientRect();
    const tag = layout === 'slim' ? null : tagRef.current?.getBoundingClientRect();
    let area = null;
    if (cell && cell.width > 0 && cell.height > 0) {
      const top = tag && tag.height ? tag.bottom + 4 : cell.top;
      area = { x: Math.round(cell.left - box.left), y: Math.round(top - box.top), w: Math.round(cell.width), h: Math.round(cell.bottom - top) };
      if (area.h < 40) area = null;
    }
    const next = { width: size.width, height: size.height, area, key: `${size.width}x${size.height}:${area ? `${area.x},${area.y},${area.w},${area.h}` : ''}` };
    setGeom((prev) => (prev?.key === next.key ? prev : next));
  }, [node, size, layout, sizeKey, level, pictureOn, tagOn, routeOn, tight]);

  const centred = layout === 'column';
  const align = centred ? 'justify-items-center text-center' : 'justify-items-start text-left';
  const withArea = pictureOn;
  const areaMin = tripAreaMin(scale);
  const slimArea = size && frame ? Math.round(Math.min((size.height - 2 * 0.3 * 16 * scale) * 2.4, size.width / 4)) : 0;

  const kicker = shows('kicker') ? (
    <span data-house-kicker='' data-fill-kicker='' className='font-bold uppercase tracking-xl text-atlas-gold'>
      {size && size.width < 320 ? 'Trips' : 'My Planet View · Trips'}
    </span>
  ) : null;
  const hookLine = (
    <span data-house-hook='' data-fill-hook='' className='text-balance font-bold uppercase tracking-wide text-atlas-title'>
      {hook}
    </span>
  );
  const swash = shows('rule') ? <GoldSwash className='trip-swash text-atlas-gold' /> : null;
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' className='max-w-prose text-pretty'>
      {info}
    </span>
  ) : null;
  const route = routeOn && shows('route') && stops.length ? <Route stops={stops} refFn={routeRef} /> : null;
  const button = (
    <span data-house-cta='' data-fill-cta='' className='btn-atlas w-max grid-flow-col gap-2 whitespace-nowrap'>
      <span>{cta}</span>
      <PlaneArrow />
    </span>
  );
  // The map's open part, the countdown's tag floating in its top corner as the map's notes do
  const area = withArea ? (
    <span ref={areaRef} data-fill-picture='' className='grid min-h-0 min-w-0 content-start justify-items-start' style={layout === 'slim' ? { width: slimArea } : undefined}>
      {layout !== 'slim' && tagOn ? <CountdownTag title={title} countdown={countdown} dates={dates} refFn={tagRef} /> : null}
    </span>
  ) : null;

  let card;
  if (layout === 'slim') {
    card = (
      <span ref={cardRef} data-house-trip-card='' className='atlas-card trip-pad grid min-h-0 min-w-0 grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-[calc(var(--fill-s)*1.25rem)] overflow-hidden'>
        {/* Centred, but words too long run off its foot, where they're measured */}
        <span ref={wordsRef} className='grid min-h-0 content-center-safe gap-[calc(var(--fill-s)*0.15rem)] self-stretch overflow-hidden text-left' data-fill-heading=''>
          {kicker}
          {hookLine}
          {infoLine}
        </span>
        {shows('tag') ? <CountdownTag title={title} countdown={countdown} dates={dates} /> : <span />}
        {button}
      </span>
    );
  } else {
    card = (
      <span
        ref={cardRef}
        data-house-trip-card=''
        className={`atlas-card trip-pad grid min-h-0 min-w-0 grid-cols-[minmax(0,1fr)] content-center-safe gap-[calc(var(--fill-s)*0.85rem)] overflow-hidden ${align} ${layout === 'row' ? 'max-h-full self-center' : ''}`}
      >
        <span className={`grid gap-[calc(var(--fill-s)*0.4rem)] ${align}`} data-fill-heading=''>
          {kicker}
          {hookLine}
          {swash}
        </span>
        {infoLine}
        {route}
        {button}
      </span>
    );
  }

  // The parts' order and room: a column's open part over the card, a row's card left of it, a
  // strip's and a slim one's open part on the left. A row's card is as tall as its words, on the
  // map, as a column's is (it once stood the box's full height, empty round its words), and the
  // wider part, so the route has room for its places
  let grid;
  if (layout === 'column') grid = withArea ? { gridTemplateRows: `minmax(${areaMin}px, 1fr) minmax(0, max-content)` } : { gridTemplateRows: 'minmax(0, 1fr)' };
  else if (layout === 'row') grid = { gridTemplateRows: 'minmax(0, 1fr)', gridTemplateColumns: withArea ? `minmax(0, 1.2fr) minmax(${areaMin}px, 0.8fr)` : 'minmax(0, 1fr)' };
  else if (layout === 'strip') grid = withArea ? { gridTemplateColumns: `minmax(${areaMin}px, 0.8fr) minmax(0, 1.2fr)` } : { gridTemplateColumns: 'minmax(0, 1fr)' };
  else grid = withArea ? { gridTemplateColumns: `auto minmax(0, 1fr)` } : { gridTemplateColumns: 'minmax(0, 1fr)' };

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
      data-house-look='trip'
      data-keep-navy=''
      data-fill-layout={frame ? layout : undefined}
      data-fill-level={level}
      data-fill-tight={tight ? '' : undefined}
      className={`trip-fill atlas-tokens-navy relative isolate grid size-full overflow-hidden font-atlas ${layout === 'slim' ? 'p-[calc(var(--fill-s)*0.3rem)]' : 'p-[calc(var(--fill-s)*0.75rem)]'} gap-[calc(var(--fill-s)*0.75rem)] ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': frame?.scale ?? 1, ...grid }}
    >
      {/* The trip's map to the box's edges: the sea until its land is in */}
      <span aria-hidden='true' className='poster-look absolute inset-0 -z-[1] bg-map-sea' data-house-trip-ground=''>
        {geom ? (
          <Suspense fallback={null}>
            <HouseTripMap width={geom.width} height={geom.height} area={geom.area} stops={stops} pinScale={pinScale} />
          </Suspense>
        ) : null}
      </span>
      {layout === 'row' ? card : area}
      {layout === 'row' ? area : card}
    </Link>
  );
}

export default HouseTripFill;
