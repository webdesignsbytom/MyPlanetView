import React, { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import { StarBadgeIcon } from '@/components/map/StarBadge';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { fillFrame } from '@/utils/plans/houseFit';
import {
  OWN_MAP_ASPECT,
  OWN_MAP_DROPS,
  OWN_MAP_GROUPS,
  OWN_MAP_PHOTOS,
  OWN_MAP_VISITED,
  ownMapPhotoWidth,
  ownMapFill,
  ownMapPlace,
  ownMapShade,
  ownMapRoomMin,
  ownMapSea,
  ownMapShows,
  ownMapSpot,
  ownMapStarSize,
} from '@/utils/plans/houseOwnMap';
import { PHOTO_FRAME } from '@/utils/photos/photoTile';
// Pictures: five of the advert photos (credited in utils/home/destinations.js)
import photo250Webp from '@/assets/houseCards/photos/250-300.webp';
import photo250Avif from '@/assets/houseCards/photos/250-300.avif';
import photo504Webp from '@/assets/houseCards/photos/504-300.webp';
import photo504Avif from '@/assets/houseCards/photos/504-300.avif';
import photo740Webp from '@/assets/houseCards/photos/740-300.webp';
import photo740Avif from '@/assets/houseCards/photos/740-300.avif';
import photo484Webp from '@/assets/houseCards/photos/484-300.webp';
import photo484Avif from '@/assets/houseCards/photos/484-300.avif';
import photo818Webp from '@/assets/houseCards/photos/818-300.webp';
import photo818Avif from '@/assets/houseCards/photos/818-300.avif';
// Styles
import '@/styles/houseOwnMap.css';

const PHOTO_FILES = Object.freeze({
  250: Object.freeze({ webp: photo250Webp, avif: photo250Avif }),
  504: Object.freeze({ webp: photo504Webp, avif: photo504Avif }),
  740: Object.freeze({ webp: photo740Webp, avif: photo740Avif }),
  484: Object.freeze({ webp: photo484Webp, avif: photo484Avif }),
  818: Object.freeze({ webp: photo818Webp, avif: photo818Avif }),
});

// A gold line beside the button's part, fading out at both ends (the daily game's side line)
const SIDE_LINE =
  'before:absolute before:inset-y-[calc(var(--fill-s)*0.75rem)] before:left-0 before:w-px before:bg-linear-to-b before:from-transparent before:via-atlas-gold-muted before:to-transparent';

/**
 * The example map, drawn as the home page draws its world (styles/houseOwnMap.css): the land, the
 * example's countries coloured in, their edges (no grid: 31 Dec 2026, the user: "dont have all the
 * grid lines in here"), each been-to country's star (the map's own, StarBadgeIcon) and five travel
 * photos beside their countries, each where it's big enough to see. `place` is its box, in the
 * advert's pixels.
 */
function OwnMapDrawing({ place }) {
  const star = ownMapStarSize(place.width);
  const photoWidth = ownMapPhotoWidth(place.width);
  return (
    <span
      className='absolute'
      style={{ left: place.left, top: place.top, width: place.width, height: place.height, '--own-map-blur': `${Math.max(2, Math.round(place.width * 0.006))}px` }}
      data-own-map=''
    >
      <span className='own-map-shelves'>
        <span className='own-map-layer own-map-shelf' />
      </span>
      <span className='own-map-layer own-map-land' />
      {OWN_MAP_GROUPS.map((group) => (
        <span key={group} className={`own-map-layer own-map-visit-${group}`} data-own-map-visited={group} />
      ))}
      <span className='own-map-layer own-map-edges' />
      {star
        ? OWN_MAP_VISITED.map((country) => {
            const spot = ownMapSpot(country);
            return (
              <span
                key={country.code}
                className='absolute block -translate-x-1/2 -translate-y-1/2'
                style={{ left: `${spot.x * 100}%`, top: `${spot.y * 100}%`, width: star, height: star }}
                data-own-map-star={country.code}
              >
                <StarBadgeIcon className='block size-full' />
              </span>
            );
          })
        : null}
      {photoWidth
        ? OWN_MAP_PHOTOS.map((photo) => {
            const spot = ownMapSpot(photo);
            const files = PHOTO_FILES[photo.id];
            return (
              <span
                key={photo.id}
                className='absolute block -translate-x-1/2 -translate-y-1/2'
                style={{ left: `${spot.x * 100}%`, top: `${spot.y * 100}%`, width: photoWidth, rotate: `${photo.tilt}deg` }}
                data-own-map-photo={photo.code}
              >
                <picture className={`block aspect-[3/2] overflow-hidden border-[3px] shadow-lift ${PHOTO_FRAME}`}>
                  <source type='image/avif' srcSet={files.avif} />
                  <img src={files.webp} alt='' loading='lazy' decoding='async' draggable={false} className='block size-full object-cover' />
                </picture>
              </span>
            );
          })
        : null}
    </span>
  );
}

/**
 * Our advert for making a map of your own, shown to people looking at someone else's shared map,
 * drawn as the map itself (31 Dec 2026, the user's wish: each set of adverts in its own look; docs/
 * adverts/ADVERT-DESIGNS.md "The map itself"), filling its box exactly whatever its size, as the
 * ticket adverts do (HouseTicketFill; docs/adverts/PLACEMENTS.md). No card: the map page's sea is the
 * advert, to the box's edges, light and dark pages alike, and on it the whole world as someone's own
 * map, drawn as the home page draws its world (the countries been to coloured in with the map's own
 * colours, the rest not yet, their edges, the map's grid, the visited stars, three travel photos
 * beside their countries). The words are written on the open sea, which deepens under them as an
 * atlas's ocean does (`ownMapSea`), in the map's own lettering on the sea: "From My Planet View",
 * the hook, what it is, the home page's short lines of what the site does (`points`, `{ stub, line
 * }`), and the button. The box decides the layout (utils/plans/houseFit.js `fillFrame`): a column
 * (the hook, the map, the rest of the words under it), a row (the map, the words in two columns under it), a strip (the
 * map, then the words and button) or a slim one (the map, the words, the button behind a gold line).
 * The map is always the whole world, as big as its room takes it (utils/plans/houseOwnMap.js
 * `ownMapPlace`). Measured as it's laid out: while the words don't fit, or the map would be too
 * small to see, it leaves parts out (OWN_MAP_DROPS). Nothing scrolls, nothing spills. One link,
 * telling analytics only which card.
 */
function HouseOwnMapFill({ cardKey, to, label, hook, info, cta, points = [], onOpen = null }) {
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
  const stacked = layout === 'column' || layout === 'row';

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
  const fresh = { key: sizeKey, level: 0, tight: false, room: null };
  const [fit, setFit] = useState(fresh);
  const { level, tight, room } = fit.key === sizeKey ? fit : fresh;
  const shows = (part) => ownMapShows(layout, level, part);
  const faceRef = useRef(null);
  const roomRef = useRef(null);
  // The widest the map may be: from edge to edge of the box over the words, else its room
  const boxWidth = size?.width ?? 0;
  const widest = (at) => (stacked ? boxWidth : at.width);

  // After each layout: the tight fit if the button is wider than its room, then leave a part out
  // while the words don't fit, or while the map would be too small to see (the line of what it is
  // last: in the smallest box, the map, the hook and the button), then where the map sits in its room
  useLayoutEffect(() => {
    if (!scale || !node) return;
    const now = { key: sizeKey, level, tight, room };
    const face = faceRef.current;
    // The button wider than the words' room (a narrow box, 180 wide: squeezed, it lost its arrow)
    const button = face?.querySelector('[data-fill-cta]');
    const column = button?.closest('[data-own-map-col]');
    if (button && column && !tight) {
      const pad = getComputedStyle(column);
      const width = column.clientWidth - (parseFloat(pad.paddingLeft) || 0) - (parseFloat(pad.paddingRight) || 0);
      if (button.getBoundingClientRect().width > width + 1) {
        setFit({ ...now, tight: true });
        return;
      }
    }
    const drops = OWN_MAP_DROPS[layout];
    const overflowing = face && (face.scrollHeight > face.clientHeight + 1 || face.scrollWidth > face.clientWidth + 1);
    if (overflowing) {
      if (level < drops.length) setFit({ ...now, level: level + 1 });
      return;
    }
    const box = node.getBoundingClientRect();
    const at = roomRef.current?.getBoundingClientRect();
    if (!at) return;
    // A row's map may run from the box's top and edges, over the padding, down to the words: as
    // wide as it can be (31 Dec 2026, the user: "have the map as wide as possible")
    const next =
      layout === 'row'
        ? { left: 0, top: 0, width: Math.round(box.width), height: Math.round(at.bottom - box.top) }
        : { left: Math.round(at.left - box.left), top: Math.round(at.top - box.top), width: Math.round(at.width), height: Math.round(at.height) };
    if (level < drops.length && ownMapPlace(next, stacked ? boxWidth : next.width).height < ownMapRoomMin(scale, layout)) {
      setFit({ ...now, level: level + 1 });
      return;
    }
    if (!room || next.left !== room.left || next.top !== room.top || next.width !== room.width || next.height !== room.height) setFit({ ...now, room: next });
  }, [sizeKey, level, tight, room, layout, scale, node, stacked, boxWidth]);

  const centred = layout === 'column';
  const kicker = shows('kicker') ? (
    <span data-own-map-kicker='' className='font-bold uppercase tracking-xl text-atlas-gold'>
      From My Planet View
    </span>
  ) : null;
  const heading = (
    <span className={`grid gap-[calc(var(--fill-s)*0.35rem)] ${centred ? 'justify-items-center text-center' : 'justify-items-start text-left'}`} data-fill-heading=''>
      {kicker}
      <span data-house-hook='' data-fill-hook='' className='text-balance font-semibold'>
        {hook}
      </span>
    </span>
  );
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' className={`max-w-prose text-pretty ${centred ? 'justify-self-center text-center' : 'text-left'}`}>
      {info}
    </span>
  ) : null;
  // The home page's lines of what the site does: the word on its ticket's stub, gold, then the line
  const pointList =
    points.length && stacked && shows('points') ? (
      <span data-house-points='' data-own-map-points='' className={`grid grid-cols-[auto_minmax(0,1fr)] items-baseline gap-x-3 gap-y-[calc(var(--fill-s)*0.35rem)] text-left ${centred ? 'justify-self-center' : ''}`}>
        {points.map((point) => (
          <React.Fragment key={point.stub}>
            <span data-own-map-stub='' className='font-bold uppercase tracking-xl text-atlas-gold'>
              {point.stub}
            </span>
            <span>{point.line}</span>
          </React.Fragment>
        ))}
      </span>
    ) : null;
  const button = (
    <span data-house-cta='' data-fill-cta='' className='btn-atlas w-max grid-flow-col gap-2 whitespace-nowrap'>
      <span>{cta}</span>
      <PlaneArrow />
    </span>
  );
  const roomPart = <span ref={roomRef} className='min-h-0 min-w-0' data-own-map-room='' />;
  // The map's room never taller than the whole world drawn across the box
  const cap = size ? Math.round(size.width / OWN_MAP_ASPECT) : 0;

  let face;
  if (layout === 'slim' || layout === 'strip') {
    // One row: the map's room, the whole world as tall as the row (at most a quarter of its width;
    // a strip's two fifths), then the words, and the button (a slim one's behind a gold line)
    const slim = layout === 'slim';
    const pad = (slim ? 0.3 : 0.75) * 16 * scale;
    const roomWidth = size ? Math.round(Math.min((size.height - 2 * pad) * OWN_MAP_ASPECT, size.width * (slim ? 0.24 : 0.4))) : 0;
    face = (
      <span
        className={`grid min-h-0 grid-rows-[minmax(0,1fr)] items-stretch ${slim ? 'gap-[calc(var(--fill-s)*0.3rem)]' : 'gap-[calc(var(--fill-s)*0.5rem)]'}`}
        style={{ gridTemplateColumns: `${roomWidth}px minmax(0,1fr)${slim ? ' auto' : ''}` }}
        data-own-map-row=''
      >
        {roomPart}
        {/* Centred, but words too long run off its foot, where they're measured */}
        <span ref={faceRef} data-own-map-col={slim ? undefined : ''} className={`own-map-pad own-map-words grid min-h-0 content-center-safe justify-items-start overflow-hidden ${slim ? 'gap-[calc(var(--fill-s)*0.2rem)]' : 'gap-[calc(var(--fill-s)*0.7rem)]'}`}>
          {heading}
          {infoLine}
          {slim ? null : button}
        </span>
        {slim ? (
          <span className={`own-map-pad relative grid content-center justify-items-center ${SIDE_LINE}`} data-fill-stub=''>
            {button}
          </span>
        ) : null}
      </span>
    );
  } else if (layout === 'row') {
    // The map across the top, the words under it: the hook and what it is left, the lines of what
    // the site does and the button right. The map's room is all the box over the words, so the
    // world runs edge to edge as soon as it's tall enough (31 Dec 2026, the user: "have the map as
    // wide as possible")
    face = (
      <span
        ref={faceRef}
        className='own-map-pad grid min-h-0 gap-[calc(var(--fill-s)*0.9rem)] overflow-hidden'
        style={{ gridTemplateRows: 'minmax(0,1fr) auto' }}
        data-own-map-face=''
      >
        {roomPart}
        <span className='own-map-words grid grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)] items-center gap-x-[calc(var(--fill-s)*2.5rem)]' data-own-map-band=''>
          <span className='grid content-center gap-[calc(var(--fill-s)*0.6rem)]'>
            {heading}
            {infoLine}
          </span>
          <span className='grid content-center justify-items-start gap-[calc(var(--fill-s)*1rem)]' data-own-map-col=''>
            {pointList}
            {button}
          </span>
        </span>
      </span>
    );
  } else {
    // The hook over the map, the rest under it
    const rows = ['auto', `minmax(0,${cap}px)`, infoLine ? 'auto' : null, pointList ? 'auto' : null, 'auto'].filter(Boolean);
    face = (
      <span
        ref={faceRef}
        className='own-map-pad own-map-words grid min-h-0 content-evenly justify-items-center gap-[calc(var(--fill-s)*0.8rem)] overflow-hidden'
        style={{ gridTemplateRows: rows.join(' ') }}
        data-own-map-col=''
        data-own-map-face=''
      >
        {heading}
        {roomPart}
        {infoLine}
        {pointList}
        {button}
      </span>
    );
  }

  // A row's map fills the box, behind the words, on a shade where they lie on it (31 Dec 2026, the
  // user: "have the map fill the container")
  const filled = layout === 'row' && size && room;
  const place = room ? (filled ? ownMapFill(size) : ownMapPlace(room, widest(room))) : null;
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
      data-house-look='map'
      data-fill-layout={frame ? layout : undefined}
      data-fill-level={level}
      data-fill-tight={tight ? '' : undefined}
      className={`own-map-fill relative isolate grid size-full overflow-hidden font-atlas text-map-sea-ink ${layout === 'slim' ? 'p-[calc(var(--fill-s)*0.3rem)]' : 'p-[calc(var(--fill-s)*0.75rem)]'} ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': frame?.scale ?? 1, backgroundColor: 'var(--map-sea-mid)' }}
    >
      <span aria-hidden='true' className='pointer-events-none absolute inset-0 -z-[1] overflow-hidden' style={place ? { backgroundImage: ownMapSea(place, layout) } : undefined} data-own-map-sea=''>
        {place ? <OwnMapDrawing place={place} /> : null}
        {filled ? <span className='absolute inset-0' style={{ backgroundImage: ownMapShade(room.height, size.height) }} data-own-map-shade='' /> : null}
      </span>
      <span aria-hidden='true' className='grid min-h-0'>
        {face}
      </span>
    </Link>
  );
}

export default HouseOwnMapFill;
