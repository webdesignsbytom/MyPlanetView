import React, { useCallback, useEffect, useId, useLayoutEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons: Feather's, as the shop's
import { FiCheck } from 'react-icons/fi';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';
import HousePhotos from './HousePhotos';
import { HouseShopFill } from './HouseShopArt';
import { NOTCH, TICKET_THEMES } from './houseTicketLooks';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { FILL_DROPS, fillFrame, fillPictureMin, fillShows } from '@/utils/plans/houseFit';
// Styles
import '@/styles/stubTicket.css';
import '@/styles/houseTicket.css';

/**
 * The picture filling its part of the ticket, kept whole (each SVG fits its box). A turned one
 * (a postmark, the passport office's stamp) is clipped to its box: its corners, empty round the
 * circle, poked past the face when turned and counted as words not fitting (29 Dec 2026: the
 * computer's viewer left its points out). A shop advert's product (`product`) drawn as the shop
 * draws it, as big as its room. `tight`: in a slim one's stub, the stamps closer and three photos.
 */
function FillArt({ art, look, tight = false }) {
  const id = useId();
  if (art.product) return <HouseShopFill product={art.product} />;
  if (art.stamps)
    return (
      <span className={`grid size-full grid-cols-3 items-center ${tight ? 'gap-1' : 'gap-[calc(var(--fill-s)*1.5rem)]'}`} data-house-art='stamps'>
        {art.stamps.map((stamp) => (
          <CountryStamp key={stamp.code} id={`fill-stamp-${stamp.code}${id}`} code={stamp.code} ink={stamp.ink} rotate={stamp.rotate} className='block max-h-full w-full' />
        ))}
      </span>
    );
  if (art.photos) return tight ? <HousePhotos photos={art.photos.slice(0, 3)} className='grid-cols-3 gap-1.5 self-center' /> : <HousePhotos photos={art.photos} className='grid-cols-4 gap-3 self-center' />;
  if (art.postmark)
    return (
      <span className='grid size-full min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] overflow-hidden'>
        <Postmark
          id={`fill-postmark${id}`}
          worn={false}
          top={art.postmark.top}
          bottom={art.postmark.bottom}
          middle={art.postmark.middle}
          data-house-art='postmark'
          className={`block size-full -rotate-6 ${look.ink}`}
        />
      </span>
    );
  return (
    <span className='grid size-full min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] overflow-hidden'>
      {/* The stamp sizes itself to its width (h-auto): made to fit its box both ways, or a short one cut off its top and foot */}
      <span className='grid size-full -rotate-6 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center [&>svg]:size-full!' data-house-art='office'>
        <PassportOfficeStamp ink={look.ink} />
      </span>
    </span>
  );
}

/** The stub's numbers (`{ value, label }`), gold rules between; `stack`ed, one under another, each name beside its number. */
function Stub({ stats, look, refFn, stack = false, className = '' }) {
  return (
    <span ref={refFn} data-house-stats='' data-fill-stack={stack ? '' : undefined} className={`relative grid overflow-hidden border-t border-dashed ${stack ? 'justify-center gap-[calc(var(--fill-s)*0.45rem)]' : 'grid-cols-3'} ${look.line} ${className}`}>
      {stats.map((stat, at) => (
        <span
          key={stat.label}
          className={
            stack
              ? 'grid grid-cols-[auto_auto] items-baseline justify-start gap-2'
              : `grid content-start justify-items-center gap-[calc(var(--fill-s)*0.4rem)] px-1 ${at ? 'border-l border-atlas-gold-muted' : ''}`
          }
        >
          <span data-fill-figure='' className={`whitespace-nowrap font-bold leading-none ${look.figure}`}>
            {stat.value}
          </span>
          <span data-fill-label='' className={`whitespace-nowrap font-bold uppercase tracking-wide ${look.label}`}>
            {stat.label}
          </span>
        </span>
      ))}
    </span>
  );
}

/**
 * Whether the stub's numbers don't fit: wider than the stub, or a number or its name wider than its
 * own column (a middle one would run into its neighbours without the stub itself overflowing)
 */
function cramped(numbers) {
  if (numbers.scrollWidth > numbers.clientWidth + 1) return true;
  return [...numbers.children].some((cell) => {
    if (!cell.clientWidth) return false;
    const style = getComputedStyle(cell);
    const room = cell.clientWidth - (parseFloat(style.paddingLeft) || 0) - (parseFloat(style.paddingRight) || 0);
    return [...cell.children].some((part) => part.getBoundingClientRect().width > room + 1);
  });
}

/**
 * Our own advert drawn as a share card's ticket (HouseCardTicket's words and looks), filling its box
 * exactly, whatever its size (docs/adverts/PLACEMENTS.md sections 3 and 4; 29 Dec 2026, the user's
 * wish: every advert fits "every container size"). The box decides the layout (utils/plans/houseFit.js
 * `fillFrame`): a column (the words, the picture taking the room left, the button, the stub's
 * numbers), a row (the words and button left, the picture right, the numbers along the foot) or a
 * strip (picture, words and a stub with the button, for a phone on its side); its lettering scales
 * with the box (--fill-s). Measured as it's laid out: while the words don't fit, it leaves parts out,
 * least needed first (FILL_DROPS), and the picture goes when it would be smaller than a stamp. Nothing
 * scrolls, nothing spills. One link, as the ticket's, telling analytics only which card.
 */
function HouseTicketFill({ cardKey, to, label, theme = 'cream', corner, hook, info, art = null, points = [], cta, amount = null, note = '', stats = [], onOpen = null }) {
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
  const look = TICKET_THEMES[theme] ?? TICKET_THEMES.cream;
  const layout = frame?.layout ?? 'column';

  // What's left out so far for this size: `level` parts (FILL_DROPS), and the picture
  // Fitted again once the fonts are in (the fallback's words are a different length), and once a
  // price is (a shop advert's comes from the catalogue, its room beside the button the words')
  const [fonts, setFonts] = useState(0);
  useEffect(() => {
    let live = true;
    document.fonts?.ready.then(() => live && setFonts(1));
    return () => {
      live = false;
    };
  }, []);
  const sizeKey = size ? `${size.width}x${size.height}:${fonts}:${amount ?? ''}` : '';
  const fresh = { key: sizeKey, level: 0, picture: true, stack: false, noStats: false, priceUnder: false, tight: false };
  const [fit, setFit] = useState(fresh);
  const current = fit.key === sizeKey ? fit : fresh;
  const shows = (part) => fillShows(layout, current.level, part);
  const faceRef = useRef(null);
  const statsRef = useRef(null);
  const pictureRef = useRef(null);

  // After each layout: the price under the button if beside it's too wide, then leave a part out while the words don't fit, then the picture if it's smaller than a stamp
  const { level, picture: pictureOn, stack, noStats, priceUnder, tight } = current;
  const scale = frame?.scale ?? 0;
  useLayoutEffect(() => {
    if (!scale) return;
    const now = { key: sizeKey, level, picture: pictureOn, stack, noStats, priceUnder, tight };
    // The numbers too wide side by side: one under another, then none
    const numbers = statsRef.current;
    if (numbers && cramped(numbers)) {
      setFit(stack ? { ...now, noStats: true } : { ...now, stack: true });
      return;
    }
    const face = faceRef.current;
    // The button and the price beside it wider than the box (a shop advert in a narrow one): the price under it
    if (face && face.scrollWidth > face.clientWidth + 1 && face.querySelector('[data-fill-price="beside"]')) {
      setFit({ ...now, priceUnder: true });
      return;
    }
    // The button wider than the words' room (a narrow box, 180 wide: squeezed, it lost its arrow):
    // the tight fit, less room round the words and a smaller button
    const button = face?.querySelector('[data-fill-cta]');
    if (button && !tight) {
      const pad = getComputedStyle(face);
      const room = face.clientWidth - (parseFloat(pad.paddingLeft) || 0) - (parseFloat(pad.paddingRight) || 0);
      if (button.getBoundingClientRect().width > room + 1) {
        setFit({ ...now, tight: true });
        return;
      }
    }
    const overflowing = face && (face.scrollHeight > face.clientHeight + 1 || face.scrollWidth > face.clientWidth + 1);
    if (overflowing && level < FILL_DROPS[layout].length) {
      setFit({ ...now, level: level + 1 });
      return;
    }
    // Every part it can spare left out and the words still too long: the picture's room is theirs
    if (overflowing && pictureOn) {
      setFit({ ...now, picture: false });
      return;
    }
    const picture = pictureRef.current?.getBoundingClientRect();
    if (pictureOn && picture && Math.min(picture.width, picture.height) < fillPictureMin(scale, layout)) setFit({ ...now, picture: false });
  }, [sizeKey, level, pictureOn, stack, noStats, priceUnder, tight, layout, scale]);

  const withArt = Boolean(art) && current.picture;
  const withStats = stats.length > 0 && shows('stats') && !noStats;
  // The stub's numbers along the ticket's foot (a strip's and a slim one's are in its row)
  const statsBelow = withStats && (layout === 'row' || layout === 'column');
  const wideStats = stats.some((stat) => stat.value.length > 4);
  const twoColumnPoints = size && (layout === 'row' ? size.width >= 820 : size.width >= 560);
  const align = layout === 'column' ? 'text-center justify-items-center' : 'text-left justify-items-start';

  const cornerRow = shows('corner') ? (
    <span className='grid w-full grid-cols-[auto_minmax(0,1fr)] items-center gap-4' data-fill-corner-row=''>
      <span data-barcode='' className={`atlas-barcode h-[calc(var(--fill-s)*2rem)] w-[calc(var(--fill-s)*8rem)] ${look.barcode}`} />
      <span data-fill-corner='' className={`justify-self-end font-bold uppercase tracking-wide ${look.corner}`}>
        {corner}
      </span>
    </span>
  ) : null;
  const heading = (
    <span className={`grid gap-[calc(var(--fill-s)*0.5rem)] ${align}`} data-fill-heading=''>
      {look.admit && shows('kicker') ? (
        <span data-house-admit='' data-fill-kicker='' className='font-bold uppercase tracking-xl text-atlas-gold'>
          Admit one
        </span>
      ) : null}
      {shows('kicker') ? (
        <span data-house-kicker='' data-fill-kicker='' className={`font-bold uppercase tracking-xl ${look.kicker}`}>
          From My Planet View
        </span>
      ) : null}
      <span data-house-hook='' data-fill-hook='' className={`text-balance font-bold ${look.title}`}>
        {hook}
      </span>
    </span>
  );
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' className={`max-w-prose text-pretty ${layout === 'column' ? 'justify-self-center' : ''}`}>
      {info}
    </span>
  ) : null;
  const pointList =
    points.length && shows('points') ? (
      <span data-house-points='' data-fill-points='' className={`grid gap-x-6 gap-y-[calc(var(--fill-s)*0.4rem)] text-left leading-snug ${twoColumnPoints ? 'grid-cols-2' : ''} ${layout === 'column' ? 'justify-self-center' : ''}`}>
        {points.map((point) => (
          <span key={point} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-2'>
            <FiCheck className={`translate-y-[0.2em] ${look.tick}`} />
            <span>{point}</span>
          </span>
        ))}
      </span>
    ) : null;
  // The price beside the button, or under it in a strip's narrow stub (beside, it would squeeze the
  // words) and where beside it they'd be wider than the box
  const under = layout === 'strip' || priceUnder;
  const button = (
    <span
      data-fill-price={amount ? (under ? 'under' : 'beside') : undefined}
      className={`grid items-center ${under ? `gap-[calc(var(--fill-s)*0.6rem)] ${layout === 'column' || layout === 'strip' ? 'justify-items-center' : 'justify-items-start'}` : `grid-flow-col gap-5 ${layout === 'column' ? 'justify-center' : 'justify-start'}`}`}
    >
      <span data-house-cta='' data-fill-cta='' className='btn-atlas w-max grid-flow-col gap-2 whitespace-nowrap'>
        <span>{cta}</span>
        <PlaneArrow />
      </span>
      {amount ? (
        <span className={`grid ${under && layout !== 'row' ? 'text-center' : 'text-left'}`} data-house-price=''>
          <span className={`text-2xs font-bold uppercase tracking-xl ${look.from}`}>From</span>
          <span className={`text-xl font-bold leading-tight ${look.price}`}>{amount}</span>
          {note ? <span className={`text-xs ${look.note}`}>{note}</span> : null}
        </span>
      ) : null}
    </span>
  );
  // A strip's picture as wide as the ticket is tall (the ground's padding off both edges), at most
  // over a quarter of its width
  const stripPicture = size && frame ? Math.round(Math.min(size.height - 2 * 12 * frame.scale, size.width * 0.28)) : 0;
  // A slim one's picture as wide as the ticket is tall (its thin edge off both), a product half as
  // wide again (a poster, a postcard on its side), a row of stamps or photos about twice that (at
  // most a quarter of its width)
  const slimWidth = art?.photos || art?.stamps ? 2.2 : art?.product ? 1.5 : 1;
  const slimPicture = size && frame ? Math.round(Math.min((size.height - 2 * 0.3 * 16 * frame.scale) * slimWidth, size.width / 4)) : 0;
  // The picture's part: never bigger than this, the room past it shared out between the parts
  const pictureCap = frame ? Math.round(340 * frame.scale) : 0;
  const notches = (
    <>
      <span className={`${NOTCH} -left-2.5 ${look.notch}`} />
      <span className={`${NOTCH} -right-2.5 ${look.notch}`} />
    </>
  );

  let face;
  if (layout === 'slim') {
    // One list item, drawn like the list's rows (their slim ticket, its dashed line nearer the edge,
    // clear of the words): the picture in a stub behind a dashed line, the
    // words, the numbers, the button in a stub punched top and bottom. Every part's room its own
    // row's (min-h-0), so words too long for the row are the face's to show (and leave parts out)
    face = (
      <span className='grid min-h-0 grid-cols-[auto_minmax(0,1fr)_auto_auto] items-stretch' data-fill-slim=''>
        {withArt ? (
          <span
            ref={pictureRef}
            data-fill-picture=''
            className={`grid min-h-0 place-items-center overflow-hidden border-r-2 border-dashed p-[calc(var(--fill-s)*0.4rem)] ${look.line}`}
            style={{ width: slimPicture }}
          >
            <FillArt art={art} look={look} tight />
          </span>
        ) : (
          <span />
        )}
        {/* Centred, but words too long run off its foot, where they're measured (centred, half would hide over the top) */}
        <span ref={faceRef} className={`fill-pad grid min-h-0 content-center-safe gap-[calc(var(--fill-s)*0.2rem)] overflow-hidden ${align}`}>
          {heading}
          {infoLine}
        </span>
        {withStats ? <Stub stats={stats} look={look} refFn={statsRef} className='min-h-0 content-center self-center border-t-0 px-[calc(var(--fill-s)*0.75rem)]' /> : <span />}
        <span className={`relative grid min-h-0 content-center border-l border-dashed fill-pad ${look.line}`} data-fill-stub=''>
          <span className={`${NOTCH} -left-2.5 -top-2.5 ${look.notch}`} />
          <span className={`${NOTCH} -bottom-2.5 -left-2.5 top-auto ${look.notch}`} />
          {button}
        </span>
      </span>
    );
  } else if (layout === 'strip') {
    face = (
      <span className='grid min-h-0 grid-cols-[auto_minmax(0,1fr)_auto] items-stretch'>
        {withArt ? (
          <span ref={pictureRef} data-fill-picture='' className='grid place-items-center p-[calc(var(--fill-s)*1.1rem)]' style={{ width: stripPicture }}>
            <FillArt art={art} look={look} />
          </span>
        ) : null}
        <span ref={faceRef} className={`fill-pad grid min-h-0 content-center gap-[calc(var(--fill-s)*0.6rem)] overflow-hidden ${align}`}>
          {heading}
          {infoLine}
        </span>
        <span className={`relative grid content-center justify-items-center gap-[calc(var(--fill-s)*0.8rem)] border-l border-dashed fill-pad ${look.line}`} data-fill-stub=''>
          <span className={`${NOTCH} -left-2.5 -top-2.5 ${look.notch}`} />
          <span className={`${NOTCH} -bottom-2.5 -left-2.5 top-auto ${look.notch}`} />
          {withStats ? <Stub stats={stats} look={look} refFn={statsRef} stack className='border-t-0' /> : null}
          {button}
        </span>
      </span>
    );
  } else if (layout === 'row') {
    face = (
      <span ref={faceRef} className='fill-pad grid min-h-0 grid-rows-[auto_minmax(0,1fr)] gap-[calc(var(--fill-s)*0.75rem)] overflow-hidden'>
        {cornerRow ?? <span />}
        <span className={`grid min-h-0 grid-rows-[minmax(0,1fr)] gap-[calc(var(--fill-s)*1.5rem)] ${withArt ? 'grid-cols-[minmax(0,1fr)_minmax(0,0.62fr)]' : ''}`} data-fill-row=''>
          <span className={`grid min-h-0 content-center gap-[calc(var(--fill-s)*1rem)] ${align}`}>
            {heading}
            {infoLine}
            {pointList}
            {button}
          </span>
          {withArt ? (
            // Its one cell the room left, never its own width tall (a big box's postmark pushed the words out)
            <span ref={pictureRef} data-fill-picture='' className='grid min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center' style={{ maxHeight: pictureCap * 1.2 }}>
              <FillArt art={art} look={look} />
            </span>
          ) : null}
        </span>
      </span>
    );
  } else {
    const rows = ['auto', 'auto', infoLine ? 'auto' : null, withArt ? `minmax(0,${pictureCap}px)` : null, pointList ? 'auto' : null, 'auto'].filter(Boolean);
    face = (
      <span
        ref={faceRef}
        className={`fill-pad grid min-h-0 content-evenly gap-[calc(var(--fill-s)*0.9rem)] overflow-hidden ${align}`}
        style={{ gridTemplateRows: rows.join(' ') }}
      >
        {cornerRow ?? <span />}
        {heading}
        {infoLine}
        {withArt ? (
          // Its one cell its row, so the picture scales into it (as tall as it's wide, a stamp ran past its row, under the button)
          <span ref={pictureRef} data-fill-picture='' className='grid size-full min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center overflow-hidden'>
            <FillArt art={art} look={look} />
          </span>
        ) : null}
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
      data-house-look={theme}
      data-fill-layout={frame ? layout : undefined}
      data-fill-level={current.level}
      data-fill-tight={tight ? '' : undefined}
      className={`house-fill relative isolate grid size-full overflow-hidden ${layout === 'slim' ? 'p-[calc(var(--fill-s)*0.3rem)]' : 'p-[calc(var(--fill-s)*0.75rem)]'} ${look.ground} ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': frame?.scale ?? 1 }}
    >
      <span aria-hidden='true' className={`house-world inset-0 -z-[1] ${look.groundWorld}`} />
      <span aria-hidden='true' className={`${look.ticket} ${layout === 'slim' ? 'stub-ticket-slim' : ''} relative isolate grid min-h-0 overflow-hidden ${statsBelow ? 'grid-rows-[minmax(0,1fr)_auto]' : ''}`}>
        <span className={`house-world -inset-3 -z-[1] ${look.faceWorld}`} />
        {face}
        {statsBelow ? (
          <span className='relative grid'>
            {notches}
            <Stub stats={stats} look={look} refFn={statsRef} stack={stack} className={`fill-stub ${wideStats ? 'fill-prices' : ''}`} />
          </span>
        ) : null}
        <span data-ticket-line='' className='stub-ticket-line' />
      </span>
    </Link>
  );
}

export default HouseTicketFill;
