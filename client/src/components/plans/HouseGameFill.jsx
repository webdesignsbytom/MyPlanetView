import React, { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
import useHydrated from '@/hooks/useHydrated';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import DailyGuessList from '@/components/daily/DailyGuessList';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { fillFrame } from '@/utils/plans/houseFit';
import { DAILY_HINT_AFTER } from '@/utils/daily/dailyRules';
import { GAME_DROPS, GAME_SAMPLE, GAME_SAMPLE_GUESSES, gamePictureMin, gameShows } from '@/utils/plans/houseGame';
import { DAILY_HERO_WORDS } from '@/utils/daily/dailyHeroPictures';
import { distanceUnitFor, languageCountry } from '@/utils/map/distanceUnits';
// Pictures
import sampleModelPicture from '@/assets/map/landmarkModels/hungarian-parliament-320.webp';
// Styles
import '@/styles/houseGame.css';

// The gold line between the game card's two sides, fading out at both ends (DailyGame's SIDE_LINE)
const SIDE_LINE =
  'before:absolute before:inset-y-[calc(var(--fill-s)*1rem)] before:left-0 before:w-px before:bg-linear-to-b before:from-transparent before:via-atlas-gold-muted before:to-transparent';

/** The unit the guesses' distances are in: the browser's language's country's, as the game's while its map setting is 'auto'. */
function useSampleUnit() {
  const hydrated = useHydrated();
  if (!hydrated || typeof navigator === 'undefined') return 'km';
  return distanceUnitFor('auto', languageCountry(navigator.languages?.length ? navigator.languages : [navigator.language]));
}

/**
 * Our advert for the daily landmark game, drawn as the game itself (the game page's card,
 * components/daily/DailyLandmark.jsx; 31 Dec 2026, the user's wish: each set of adverts in its own
 * look), filling its box exactly whatever its size, as the ticket adverts do (HouseTicketFill; docs/
 * adverts/PLACEMENTS.md): a cream ground (the site's cream paper) to the box's edges, on it the game's
 * navy card, its lighter title strip ("From My Planet View", the game's name) over the gold rule,
 * the hook large in the card's gold-cream, what it is, a landmark's little 3D model as the game shows
 * it with its hint line, two guesses' rows as the game draws them (how far, and the plane pointing
 * the way), the rules (`points`) and the button. The box decides the layout (utils/plans/houseFit.js
 * `fillFrame`): a column; a row (the words and button left, the landmark and the guesses right, the
 * game's gold line between them); a strip (the landmark, the words, the button); or a slim one, one
 * list item. Measured as it's laid out: while the words don't fit, or the landmark would be smaller
 * than a stamp, it leaves parts out (GAME_DROPS). Nothing scrolls, nothing spills. One link, telling
 * analytics only which card.
 */
function HouseGameFill({ cardKey, to, label, hook, info, cta, points = [], onOpen = null }) {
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
  const unit = useSampleUnit();

  // Fitted again once the fonts are in (the fallback's words are a different length)
  const [fonts, setFonts] = useState(0);
  useEffect(() => {
    let live = true;
    document.fonts?.ready.then(() => live && setFonts(1));
    return () => {
      live = false;
    };
  }, []);
  const sizeKey = size ? `${size.width}x${size.height}:${fonts}:${unit}` : '';
  const fresh = { key: sizeKey, level: 0, tight: false };
  const [fit, setFit] = useState(fresh);
  const { level, tight } = fit.key === sizeKey ? fit : fresh;
  const shows = (part) => gameShows(layout, level, part);
  const faceRef = useRef(null);
  const pictureRef = useRef(null);

  // After each layout: the tight fit if the button is wider than its room, then leave a part out
  // while the words don't fit, or while the landmark is smaller than a stamp
  useLayoutEffect(() => {
    if (!scale) return;
    const now = { key: sizeKey, level, tight };
    const face = faceRef.current;
    // The button wider than the words' room (a narrow box, 180 wide: squeezed, it lost its arrow)
    const button = face?.querySelector('[data-fill-cta]');
    const column = button?.closest('[data-game-col]');
    if (button && column && !tight) {
      const pad = getComputedStyle(column);
      const room = column.clientWidth - (parseFloat(pad.paddingLeft) || 0) - (parseFloat(pad.paddingRight) || 0);
      if (button.getBoundingClientRect().width > room + 1) {
        setFit({ ...now, tight: true });
        return;
      }
    }
    const drops = GAME_DROPS[layout].length;
    const overflowing = face && (face.scrollHeight > face.clientHeight + 1 || face.scrollWidth > face.clientWidth + 1);
    if (overflowing) {
      if (level < drops) setFit({ ...now, level: level + 1 });
      return;
    }
    // The landmark as drawn in its room (kept whole, at its own shape)
    const room = pictureRef.current?.getBoundingClientRect();
    if (room && level < drops && Math.min(room.height, room.width / GAME_SAMPLE.model.aspect) < gamePictureMin(scale, layout)) setFit({ ...now, level: level + 1 });
  }, [sizeKey, level, tight, layout, scale]);

  const withPicture = shows('picture');
  const centred = layout === 'column';
  const picture = (
    <span ref={pictureRef} data-fill-picture='' className='grid size-full min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] overflow-hidden'>
      <img
        src={sampleModelPicture}
        alt=''
        width={Math.round(320 * GAME_SAMPLE.model.aspect)}
        height={320}
        decoding='async'
        draggable='false'
        className='block size-full select-none object-contain'
        data-game-model={GAME_SAMPLE.model.id}
      />
    </span>
  );
  // The model and, under it, the game's own line under a day's model before its hint shows
  const landmark = withPicture ? (
    <span className='grid size-full min-h-0 grid-rows-[minmax(0,1fr)_auto] justify-items-center gap-[calc(var(--fill-s)*0.4rem)]' data-game-landmark=''>
      {picture}
      {shows('caption') ? (
        <span data-game-caption='' className='text-center opacity-80'>
          Its name shows as a hint after {DAILY_HINT_AFTER} misses.
        </span>
      ) : null}
    </span>
  ) : null;
  const kicker = (
    <span data-game-kicker='' className='font-bold uppercase tracking-xl text-atlas-gold'>
      {DAILY_HERO_WORDS.title}
    </span>
  );
  const heading = (
    <span className={`grid gap-[calc(var(--fill-s)*0.35rem)] ${centred ? 'justify-items-center text-center' : 'justify-items-start text-left'}`} data-fill-heading=''>
      {(layout === 'strip' || layout === 'slim') && shows('kicker') ? kicker : null}
      <span data-house-hook='' data-fill-hook='' className='text-balance font-semibold text-atlas-title'>
        {hook}
      </span>
    </span>
  );
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' className={`max-w-prose text-pretty ${centred ? 'text-center' : 'text-left'}`}>
      {info}
    </span>
  ) : null;
  const guesses = shows('guesses') ? (
    <span data-game-guesses='' className='grid w-full max-w-[calc(var(--fill-s)*26rem)] text-left'>
      <DailyGuessList guesses={GAME_SAMPLE_GUESSES} unit={unit} />
    </span>
  ) : null;
  // The rules, as How to play lists them: gold dots
  const pointList =
    points.length && shows('points') ? (
      <ul data-house-points='' data-game-points='' className='grid list-disc gap-y-[calc(var(--fill-s)*0.35rem)] pl-[1.25em] text-left leading-snug marker:text-atlas-gold'>
        {points.map((point) => (
          <li key={point}>{point}</li>
        ))}
      </ul>
    ) : null;
  const button = (
    <span data-house-cta='' data-fill-cta='' className='btn-atlas w-max grid-flow-col gap-2 whitespace-nowrap'>
      <span>{cta}</span>
      <PlaneArrow />
    </span>
  );
  // The card's title strip, as the game's (DailyGameHeader): one over the other in a narrow box
  const stacked = size ? size.width < 640 : false;
  // The landmark's room never taller than the model drawn across its width, so its hint line and
  // the guesses stay under it: the card's width inside the ground and its edge, less the words' room
  // either side (a row's landmark side 0.85 of the 1.85 parts)
  const inner = size ? size.width - 2 * 12 * scale - 2 : 0;
  const sidePad = tight ? Math.max(8, 12 * scale) : 28 * scale;
  const modelHeight = (width) => Math.max(0, Math.round((width - 2 * sidePad) / GAME_SAMPLE.model.aspect));
  const header =
    (layout === 'column' || layout === 'row') && shows('header') ? (
      <span className='grid' data-game-header=''>
        <span className={`paper-aged game-strip grid items-center justify-items-center text-center ${stacked ? 'gap-1' : 'grid-cols-[auto_auto_auto] justify-center gap-4'}`}>
          <span data-game-kicker='' className='uppercase tracking-xl text-atlas-gold'>
            From My Planet View
          </span>
          {stacked ? null : <span className='game-strip-line w-px bg-atlas-gold' />}
          <span data-game-title='' className='text-balance uppercase leading-tight tracking-wide text-atlas-title'>
            {DAILY_HERO_WORDS.title}
          </span>
        </span>
        <span className='atlas-rule h-px' />
      </span>
    ) : null;

  let face;
  if (layout === 'slim' || layout === 'strip') {
    // One row: the landmark, the words, the button behind the game's gold line. A slim one's
    // landmark as wide as about twice the row is tall (at most a quarter of its width); a strip's
    // a little wider than the card is tall (at most over a quarter of its width)
    const slim = layout === 'slim';
    const pad = (slim ? 0.3 : 0.75) * 16 * scale;
    const width = size ? Math.round(Math.min((size.height - 2 * pad) * (slim ? 1.9 : 1.5), size.width * (slim ? 0.25 : 0.3))) : 0;
    face = (
      <span className='grid min-h-0 grid-cols-[auto_minmax(0,1fr)_auto] items-stretch' data-game-row=''>
        {withPicture ? (
          <span className={`grid min-h-0 ${slim ? 'p-[calc(var(--fill-s)*0.3rem)]' : 'p-[calc(var(--fill-s)*0.9rem)]'}`} style={{ width }}>
            {picture}
          </span>
        ) : (
          <span />
        )}
        {/* Centred, but words too long run off its foot, where they're measured */}
        <span ref={faceRef} className={`game-pad grid min-h-0 content-center-safe overflow-hidden ${slim ? 'gap-[calc(var(--fill-s)*0.2rem)]' : 'gap-[calc(var(--fill-s)*0.6rem)]'}`}>
          {heading}
          {infoLine}
        </span>
        <span className={`game-pad relative grid content-center justify-items-center ${SIDE_LINE}`} data-fill-stub=''>
          {button}
        </span>
      </span>
    );
  } else if (layout === 'row') {
    face = (
      <span ref={faceRef} className={`grid min-h-0 overflow-hidden ${withPicture || guesses ? 'grid-cols-[minmax(0,1fr)_minmax(0,0.85fr)]' : ''}`} data-fill-row=''>
        <span data-game-col='' className='game-pad grid min-h-0 content-center-safe justify-items-start gap-[calc(var(--fill-s)*1rem)]'>
          {heading}
          {infoLine}
          {pointList}
          {button}
        </span>
        {withPicture || guesses ? (
          <span
            className={`game-pad relative grid min-h-0 content-center-safe justify-items-center gap-[calc(var(--fill-s)*0.75rem)] ${SIDE_LINE}`}
            style={withPicture ? { gridTemplateRows: `minmax(0,${modelHeight((inner * 0.85) / 1.85) + (shows('caption') ? Math.round(40 * scale) : 0)}px)${guesses ? ' auto' : ''}` } : undefined}
            data-game-side='landmark'
          >
            {landmark}
            {guesses}
          </span>
        ) : null}
      </span>
    );
  } else {
    // The landmark (and its hint line) takes the room the words leave, up to its own size
    const cap = Math.min(Math.round(300 * scale), modelHeight(inner)) + (shows('caption') ? Math.round(40 * scale) : 0);
    const rows = ['auto', infoLine ? 'auto' : null, landmark ? `minmax(0,${cap}px)` : null, guesses ? 'auto' : null, pointList ? 'auto' : null, 'auto'].filter(Boolean);
    face = (
      <span
        ref={faceRef}
        data-game-col=''
        className='game-pad grid min-h-0 content-evenly justify-items-center gap-[calc(var(--fill-s)*0.8rem)] overflow-hidden'
        style={{ gridTemplateRows: rows.join(' ') }}
      >
        {heading}
        {infoLine}
        {landmark}
        {guesses}
        {pointList}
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
      data-house-look='game'
      data-fill-layout={frame ? layout : undefined}
      data-fill-level={level}
      data-fill-tight={tight ? '' : undefined}
      className={`game-fill relative isolate grid size-full overflow-hidden bg-(--atlas-paper) font-atlas ${layout === 'slim' ? 'p-[calc(var(--fill-s)*0.3rem)]' : 'p-[calc(var(--fill-s)*0.75rem)]'} ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': frame?.scale ?? 1 }}
    >
      <span
        aria-hidden='true'
        className={`atlas-tokens-navy atlas-card relative grid min-h-0 overflow-hidden ${layout === 'slim' ? 'game-card-slim' : ''} ${header ? 'grid-rows-[auto_minmax(0,1fr)]' : ''}`}
      >
        {header}
        {face}
      </span>
    </Link>
  );
}

export default HouseGameFill;
