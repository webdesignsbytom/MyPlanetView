import React, { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons: Feather's, as the shop's
import { FiCheck } from 'react-icons/fi';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import BinderRings from '@/components/scrapbook/art/BinderRings';
import Doodle from '@/components/scrapbook/art/Doodle';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { fillFrame } from '@/utils/plans/houseFit';
import { PICTURE_OVER, SCRAP_DROPS, modelPlaces, scrapPictureMin, scrapShows } from '@/utils/plans/houseScrapFit';
// Styles
import '@/styles/scrapbook.css';
import '@/styles/houseScrap.css';

// A turned part (the label, the note card) reaches this far past its own box
const TURN_ROOM = 3;

/**
 * Whether the words don't fit the face: more than it holds, or a part (`data-fill-part`) running
 * into its padding (centred, a part too tall pokes past both ends of its row, into the padding the
 * overflow alone doesn't count: 31 Dec 2026, the row's label and button were touching its edges)
 */
function spills(face) {
  if (face.scrollHeight > face.clientHeight + 1 || face.scrollWidth > face.clientWidth + 1) return true;
  const box = face.getBoundingClientRect();
  const pad = getComputedStyle(face);
  const top = box.top + (parseFloat(pad.paddingTop) || 0) - TURN_ROOM;
  const bottom = box.bottom - (parseFloat(pad.paddingBottom) || 0) + TURN_ROOM;
  return [...face.querySelectorAll('[data-fill-part]')].some((part) => {
    const rect = part.getBoundingClientRect();
    return rect.height > 0 && (rect.top < top || rect.bottom > bottom);
  });
}

/**
 * The landmarks' models stuck on as die-cut stickers (the scrapbook's .scrap-model: a white edge
 * cut round each, lifted off the card), as big as fits their room both ways (`one`: the middle one
 * alone, for a strip or a list item).
 */
function ScrapModels({ models, one = false }) {
  const [room, setRoom] = useState(null);
  const size = useBoxSize(room);
  const { aspect, places } = modelPlaces(one ? models.slice(0, 1) : models);
  const height = size ? Math.max(0, Math.floor(Math.min(size.height, size.width / aspect))) : 0;
  return (
    <span ref={setRoom} className='grid size-full min-h-0 min-w-0 place-items-center' data-house-art='models'>
      {height ? (
        <span className='relative block' style={{ width: Math.floor(height * aspect), height }} data-scrap-models={places.length}>
          {places.map(({ model, x, width, front }) => (
            <img
              key={model.src}
              src={model.src}
              alt=''
              width={Math.round(320 * model.aspect)}
              height={320}
              loading='lazy'
              decoding='async'
              draggable='false'
              className='scrap-model'
              data-scrap-front={front ? '' : undefined}
              style={{ left: `${(x * 100).toFixed(2)}%`, width: `${(width * 100).toFixed(2)}%` }}
            />
          ))}
        </span>
      ) : null}
    </span>
  );
}

/**
 * Our own advert drawn as a page of the scrapbook's kraft journal (styles/scrapbook.css, the
 * scrapbook page's own parts; 31 Dec 2026, the user's wishes: each set of adverts its own look, "i
 * cant have every set the same", and every advert fitting "any size the advert will appear in"),
 * filling its box exactly. The page to its edges, kraft card with its fibres, the ring binder's
 * holes down its left; "From My Planet View" typed on a note label, the hook in the scrapbook's
 * handwriting with its pen swoosh, the landmarks' models stuck on as stickers (`models`, the
 * middle one first), the scrapbook's note card clipped on ("Good to know": what you get, `info`,
 * its `points` each after a tick, its `facts` typed in rows, `{ label, value }`), the site's button
 * (btn-atlas, the plane after its words), a pen doodle in the top corner (`doodle`, one of the
 * scrapbook's). The box decides the layout (utils/plans/houseFit.js `fillFrame`): a column, a row
 * (the models on the right), a strip (one model, the words, the button) or one list item (slim);
 * its lettering scales with the box (--fill-s). Measured as it's laid out: while the words don't
 * fit, it leaves parts out, least needed first (SCRAP_DROPS); the models go when they'd be smaller
 * than a stamp. Nothing scrolls, nothing spills. One link, telling analytics only which card.
 */
function HouseScrapFill({ cardKey, to, label, hook, info, models = [], points = [], facts = [], cta, doodle = 'plane', onOpen = null }) {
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

  // Fitted again once the fonts are in: the handwriting and the typing load only when drawn, and
  // the fallbacks' words are a different length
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
  const fresh = { key: sizeKey, level: 0, picture: true, tight: false, wrap: false };
  const [fit, setFit] = useState(fresh);
  const current = fit.key === sizeKey ? fit : fresh;
  const { level, picture: pictureOn, tight, wrap } = current;
  const shows = (part) => scrapShows(layout, level, part);
  const faceRef = useRef(null);
  const pictureRef = useRef(null);
  const withArt = models.length > 0 && pictureOn;
  const one = layout === 'strip' || layout === 'slim';
  const artAspect = withArt ? modelPlaces(one ? models.slice(0, 1) : models).aspect : 1;

  // After each layout: the tight fit if the button is wider than its room (its words on two lines
  // if it still is), then leave a part out while the words don't fit, then the models if they're
  // smaller than a stamp
  useLayoutEffect(() => {
    if (!scale) return;
    const now = { key: sizeKey, level, picture: pictureOn, tight, wrap };
    const face = faceRef.current;
    const button = face?.querySelector('[data-fill-cta]');
    if (button && !wrap) {
      const pad = getComputedStyle(face);
      const room = face.clientWidth - (parseFloat(pad.paddingLeft) || 0) - (parseFloat(pad.paddingRight) || 0);
      if (button.getBoundingClientRect().width > room + 1) {
        setFit(tight ? { ...now, wrap: true } : { ...now, tight: true });
        return;
      }
    }
    const overflowing = face && spills(face);
    if (overflowing && level < SCRAP_DROPS[layout].length) {
      setFit({ ...now, level: level + 1 });
      return;
    }
    // Every part it can spare left out and the words still too long: the models' room is theirs
    if (overflowing && pictureOn) {
      setFit({ ...now, picture: false });
      return;
    }
    const room = pictureRef.current?.getBoundingClientRect();
    if (pictureOn && room && Math.min(room.height, room.width / artAspect) < scrapPictureMin(scale, layout)) {
      setFit(level < PICTURE_OVER[layout] ? { ...now, level: level + 1 } : { ...now, picture: false });
    }
  }, [sizeKey, level, pictureOn, tight, wrap, layout, scale, artAspect]);

  const kicker = shows('kicker') ? (
    <span data-house-kicker='' data-fill-kicker='' className='scrap-fill-label'>
      From My Planet View
    </span>
  ) : null;
  const heading = (
    <span className='grid justify-items-start gap-[calc(var(--fill-s)*0.45rem)]' data-fill-heading='' data-fill-part=''>
      {kicker}
      <span data-house-hook='' data-fill-hook=''>
        {hook}
      </span>
      {layout === 'slim' ? null : <Doodle name='swoosh' className='scrap-fill-swoosh' pen={2.2} />}
    </span>
  );
  const pointList =
    points.length && shows('points') && layout !== 'strip' && layout !== 'slim' ? (
      <span data-house-points='' data-fill-points='' className='grid gap-[calc(var(--fill-s)*0.35rem)] leading-snug'>
        {points.map((point) => (
          <span key={point} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-2'>
            <FiCheck className='scrap-fill-tick translate-y-[0.2em]' />
            <span>{point}</span>
          </span>
        ))}
      </span>
    ) : null;
  const factRows =
    facts.length && shows('facts') && layout !== 'slim' ? (
      <span data-house-facts='' data-fill-facts='' className='scrap-fill-facts'>
        {facts.map((fact) => (
          <span key={fact.label} className='grid'>
            <span className='scrap-fill-dt'>{fact.label}</span>
            <span className='scrap-fill-dd'>{fact.value}</span>
          </span>
        ))}
      </span>
    ) : null;
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' data-fill-part='' className='text-pretty'>
      {info}
    </span>
  ) : null;
  // The scrapbook's note card, clipped on: what it is, its points, its facts
  const note =
    infoLine || pointList || factRows ? (
      <span className='scrap-fill-note' data-fill-note='' data-fill-part=''>
        <Doodle name='clip' className='scrap-clip' />
        <span className='scrap-fill-note-heading'>Good to know</span>
        {infoLine}
        {pointList}
        {factRows}
      </span>
    ) : null;
  const button = (
    <span data-house-cta='' data-fill-cta='' data-fill-part='' className='btn-atlas w-max grid-flow-col gap-2 whitespace-nowrap'>
      <span>{cta}</span>
      <PlaneArrow />
    </span>
  );
  const picture = (style = null) =>
    withArt ? (
      <span ref={pictureRef} data-fill-picture='' className='grid size-full min-h-0 min-w-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)]' style={style}>
        <ScrapModels models={models} one={one} />
      </span>
    ) : null;
  // The models' part: never bigger than this, the room past it shared out between the parts
  const pictureCap = Math.round(300 * (scale || 1));

  let face;
  if (layout === 'slim') {
    // One list item: the middle model, the hook over what it is, the button
    const slimPicture = size ? Math.round(Math.min((size.height - 2 * 0.4 * 16 * scale) * artAspect, size.width / 4)) : 0;
    face = (
      <span className='grid min-h-0 grid-cols-[auto_minmax(0,1fr)_auto] items-stretch'>
        {picture({ width: slimPicture }) ?? <span />}
        <span ref={faceRef} data-fill-face='' className='scrap-fill-pad grid min-h-0 content-center-safe gap-[calc(var(--fill-s)*0.15rem)] overflow-hidden'>
          {heading}
          {infoLine}
        </span>
        <span className='scrap-fill-pad grid min-h-0 content-center'>{button}</span>
      </span>
    );
  } else if (layout === 'strip') {
    // A phone on its side: the middle model, the hook over the button, the note card beside them
    const stripPicture = size ? Math.round(Math.min((size.height - 2 * 20 * scale) * artAspect, size.width * 0.22)) : 0;
    face = (
      <span
        ref={faceRef}
        data-fill-face=''
        className={`scrap-fill-pad grid min-h-0 items-center gap-[calc(var(--fill-s)*1.5rem)] overflow-hidden ${note ? 'grid-cols-[auto_minmax(auto,1fr)_minmax(0,1fr)]' : 'grid-cols-[auto_minmax(auto,1fr)]'}`}
      >
        {picture({ width: stripPicture }) ?? <span />}
        <span className='grid min-h-0 content-center justify-items-start gap-[calc(var(--fill-s)*0.9rem)]'>
          {heading}
          {button}
        </span>
        {note}
      </span>
    );
  } else if (layout === 'row') {
    face = (
      <span
        ref={faceRef}
        data-fill-face=''
        className={`scrap-fill-pad grid min-h-0 grid-rows-[minmax(0,1fr)] gap-[calc(var(--fill-s)*1.75rem)] overflow-hidden ${withArt ? 'grid-cols-[minmax(auto,1fr)_minmax(0,1fr)]' : 'grid-cols-[minmax(0,1fr)]'}`}
      >
        <span className='grid min-h-0 content-center justify-items-start gap-[calc(var(--fill-s)*0.9rem)]'>
          {heading}
          {note}
          {button}
        </span>
        {picture({ maxHeight: pictureCap * 1.3, alignSelf: 'center' })}
      </span>
    );
  } else {
    const rows = ['auto', withArt ? `minmax(0,${pictureCap}px)` : null, note ? 'auto' : null, 'auto'].filter(Boolean);
    face = (
      <span
        ref={faceRef}
        data-fill-face=''
        className='scrap-fill-pad grid min-h-0 grid-cols-[minmax(0,1fr)] content-evenly justify-items-start gap-[calc(var(--fill-s)*1rem)] overflow-hidden'
        style={{ gridTemplateRows: rows.join(' ') }}
      >
        {heading}
        {picture()}
        {note}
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
      data-house-look='scrap'
      data-scrap-design='journal'
      data-fill-layout={frame ? layout : undefined}
      data-fill-level={level}
      data-fill-tight={tight ? '' : undefined}
      data-fill-wrap={wrap ? '' : undefined}
      className={`house-scrap relative isolate grid size-full overflow-hidden text-left ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': scale || 1, '--fill-w': size?.width ?? 560 }}
    >
      {layout === 'slim' ? null : (
        <>
          <BinderRings />
          <Doodle name={doodle} className='scrap-fill-doodle' pen={1.5} />
        </>
      )}
      <span aria-hidden='true' className='grid min-h-0 min-w-0'>
        {face}
      </span>
    </Link>
  );
}

export default HouseScrapFill;
