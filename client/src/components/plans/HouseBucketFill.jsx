import React, { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons: Feather's, as the bucket list's rows
import { FiCheck, FiMapPin } from 'react-icons/fi';
// Assets: the user's own "Travel bucket list" postmark, the page's hero's
import postmarkPicture from '@/assets/bucketList/travel-postmark-640.png';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import GoldSwash from '@/components/common/GoldSwash';
import PlaneArrow from '@/components/common/PlaneArrow';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { fillFrame } from '@/utils/plans/houseFit';
import { BUCKET_DROPS, bucketListMinWidth, bucketListRows, bucketListShrink, bucketPostmarkWidth, bucketShows } from '@/utils/plans/houseBucket';
// Styles
import '@/styles/houseBucket.css';

/** Whether `el`'s content is taller or wider than it is. */
const overflows = (el) => Boolean(el) && (el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1);

/** `el`'s width less its padding. */
function roomIn(el) {
  const style = getComputedStyle(el);
  return el.clientWidth - (parseFloat(style.paddingLeft) || 0) - (parseFloat(style.paddingRight) || 0);
}

/**
 * The tick on its stub (BucketRow's TickStub): an empty gold ring, or once done a gold disc with a
 * navy tick, behind a dashed perforation punched top and bottom.
 */
function Stub({ done }) {
  return (
    <span className='hb-stub relative grid place-items-center self-stretch'>
      <span className='hb-tick grid place-items-center'>{done ? <FiCheck strokeWidth={3} /> : null}</span>
      <span className='hb-perforation' />
      <span className='hb-notch hb-notch-top' />
      <span className='hb-notch hb-notch-bottom' />
    </span>
  );
}

/**
 * One thing on the sample list, drawn as the page's rows (BucketRow): the tick on its stub, the
 * thing, a gold pin and its place, and once done the gold Done stamp (`stamp`, when there's room).
 */
function SampleRow({ item, stamp }) {
  return (
    <span className='hb-row grid grid-cols-[auto_minmax(0,1fr)_auto] items-center' data-hb-row='' data-hb-done={item.done ? 'true' : 'false'}>
      <Stub done={item.done} />
      <span className='grid min-w-0 gap-[calc(var(--fill-s)*0.2rem)]'>
        <span className='hb-row-title' data-hb-title=''>
          {item.title}
        </span>
        {item.place ? (
          <span className='hb-row-meta grid grid-cols-[auto_minmax(0,1fr)] items-center gap-1.5'>
            <FiMapPin className='hb-row-icon' />
            <span>{item.place}</span>
          </span>
        ) : null}
      </span>
      {item.done && stamp ? (
        <span className='grid px-1 py-1.5' data-hb-stamp=''>
          <span className='hb-stamp grid grid-flow-col items-center gap-1'>
            <FiCheck strokeWidth={3} />
            <span>Done</span>
          </span>
        </span>
      ) : (
        <span />
      )}
    </span>
  );
}

/**
 * Our own advert for the bucket list drawn in the bucket list page's own look (pages/bucketList/,
 * styles/houseBucket.css; 31 Dec 2026, the user's wishes: each set of adverts its own look, "i cant
 * have every set the same", and every advert fitting "any size the advert will appear in"), filling
 * its box exactly. The page's cream paper to its edges; "From My Planet View" between gold lines as
 * the page's "One day, someday", the hook in its title's navy with the gold swash, what it is
 * (`info`), a sample of its list (`items`, `{ title, place, done }`: the page's own sample's, drawn
 * as its rows, a done one with its gold tick and Done stamp), the `points` each after the list's
 * gold tick, the site's button (btn-atlas, the plane after its words) and the user's "Travel bucket
 * list" postmark in the corner. The box decides the layout (utils/plans/houseFit.js `fillFrame`): a
 * column, a row (the list on the right), a strip (the words beside the list) or one list item (slim:
 * the page's empty ticket, its "Someday" stamp and the button). Its lettering scales with the box
 * (--fill-s). Measured as it's laid out: while the words don't fit, it leaves parts out, least
 * needed first (BUCKET_DROPS); the list shows as many rows as fit, and goes when even the fewest
 * don't (BUCKET_LIST_OVER: some parts are left out for it first) or it'd be too narrow. Nothing
 * scrolls, nothing spills. One link, telling analytics only which card.
 */
function HouseBucketFill({ cardKey, to, label, hook, info, cta, items = [], points = [], onOpen = null }) {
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

  // Fitted again once the fonts are in (the Done stamp's lettering loads only when drawn; the
  // fallbacks' words are a different length)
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
  const fresh = { key: sizeKey, level: 0, list: true, rows: bucketListRows(layout), tight: false, noKicker: false, noStamp: false };
  const [fit, setFit] = useState(fresh);
  const current = fit.key === sizeKey ? fit : fresh;
  const { level, list: listOn, rows, tight, noKicker, noStamp } = current;
  const shows = (part) => bucketShows(layout, level, part);
  const faceRef = useRef(null);
  const listRef = useRef(null);

  const slim = layout === 'slim';
  const withList = !slim && listOn && items.length > 0;
  const postmark = size && withList && shows('postmark') ? bucketPostmarkWidth(layout, size.width, scale) : 0;

  // After each layout: the tight fit if the button is wider than its room; the kicker out if its
  // words are wider than the advert; a part left out while the words don't fit; then the list's
  // rows, one fewer while they don't fit, and the list itself when it's too narrow or even its
  // fewest rows don't fit (some parts left out for it first); the Done stamp when the done thing's
  // words run past two lines beside it
  useLayoutEffect(() => {
    if (!scale) return;
    const now = { key: sizeKey, level, list: listOn, rows, tight, noKicker, noStamp };
    const face = faceRef.current;
    if (!face) return;
    const button = face.parentElement?.querySelector('[data-fill-cta]');
    if (button && !tight && button.getBoundingClientRect().width > roomIn(button.parentElement) + 1) {
      setFit({ ...now, tight: true });
      return;
    }
    const kicker = face.querySelector('[data-fill-kicker]');
    if (kicker && !noKicker && kicker.scrollWidth > kicker.clientWidth + 1) {
      setFit({ ...now, noKicker: true });
      return;
    }
    const drops = BUCKET_DROPS[layout].length;
    if (overflows(face)) {
      if (level < drops) setFit({ ...now, level: level + 1 });
      // The list out instead, the parts left out for it back in to be fitted again
      else if (listOn && !slim) setFit({ ...now, list: false, level: 0 });
      return;
    }
    const sample = listRef.current;
    if (sample) {
      if (sample.clientWidth < bucketListMinWidth(scale)) {
        setFit({ ...now, list: false, level: 0 });
        return;
      }
      if (overflows(sample)) {
        const shrink = bucketListShrink(layout, rows, level);
        setFit(shrink === 'row' ? { ...now, rows: rows - 1 } : shrink === 'part' ? { ...now, level: level + 1 } : { ...now, list: false, level: 0 });
        return;
      }
      const title = sample.querySelector('[data-hb-row][data-hb-done="true"] [data-hb-title]');
      if (title && !noStamp && title.parentElement.parentElement.querySelector('[data-hb-stamp]')) {
        const line = parseFloat(getComputedStyle(title).lineHeight) || 0;
        if (line && title.getBoundingClientRect().height > line * 2.5) setFit({ ...now, noStamp: true });
      }
    }
  }, [sizeKey, level, listOn, rows, tight, noKicker, noStamp, layout, scale, slim]);

  const kicker =
    shows('kicker') && !noKicker ? (
      slim ? (
        <span data-house-kicker='' data-fill-kicker='' className='overflow-hidden whitespace-nowrap'>
          From My Planet View
        </span>
      ) : (
        <span data-house-kicker='' data-fill-kicker='' className='grid w-full grid-cols-[minmax(0,calc(var(--fill-s)*2.5rem))_max-content_minmax(0,calc(var(--fill-s)*2.5rem))] items-center gap-[calc(var(--fill-s)*0.75rem)] overflow-hidden'>
          <span className='hb-rule' />
          <span className='whitespace-nowrap'>From My Planet View</span>
          <span className='hb-rule' />
        </span>
      )
    ) : null;
  const heading = (
    <span className={`grid w-full justify-items-start ${slim ? 'gap-[calc(var(--fill-s)*0.15rem)]' : 'gap-[calc(var(--fill-s)*0.6rem)]'}`} data-fill-heading='' style={layout === 'column' && postmark ? { paddingRight: Math.round(postmark * 0.72) } : undefined}>
      {kicker}
      <span data-house-hook='' data-fill-hook='' className='text-balance'>
        {hook}
      </span>
      {slim ? null : <GoldSwash className='hb-swash' />}
    </span>
  );
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' className='max-w-prose text-pretty'>
      {info}
    </span>
  ) : null;
  const pointList =
    points.length && shows('points') && (layout === 'column' || layout === 'row') ? (
      <span data-house-points='' data-fill-points='' className='grid gap-[calc(var(--fill-s)*0.45rem)]'>
        {points.map((point) => (
          <span key={point} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-[calc(var(--fill-s)*0.6rem)]'>
            <span className='hb-point-tick mt-[0.1em] grid place-items-center rounded-full'>
              <FiCheck strokeWidth={3} />
            </span>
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
  // The sample list: as many rows as fit, each its own height (a list too short for them clips
  // them, measured, never squashes them); room round them for their shadows
  const sampleList = (className = '', style = undefined) =>
    withList ? (
      <span
        ref={listRef}
        data-fill-picture=''
        data-hb-list={rows}
        className={`grid min-h-0 min-w-0 auto-rows-max content-center-safe gap-[calc(var(--fill-s)*0.6rem)] overflow-hidden px-1 pb-2 pt-1 ${className}`}
        style={style}
      >
        {items.slice(0, rows).map((item) => (
          <SampleRow key={item.title} item={item} stamp={!noStamp} />
        ))}
      </span>
    ) : null;

  let face;
  if (slim) {
    // One list item: the page's empty ticket, its tick's empty ring on its punched stub, the words,
    // its faded "Someday" stamp and the button
    face = (
      <span className='hb-row grid min-h-0 grid-cols-[auto_minmax(0,1fr)_auto_auto] items-center' data-hb-row='' data-hb-done='false'>
        <Stub done={false} />
        <span ref={faceRef} className='grid min-h-0 content-center-safe gap-[calc(var(--fill-s)*0.15rem)] self-stretch overflow-hidden'>
          {heading}
          {infoLine}
        </span>
        {shows('stamp') ? (
          <span className='grid px-1 py-1.5' data-hb-stamp=''>
            <span className='hb-stamp hb-stamp-someday'>Someday</span>
          </span>
        ) : (
          <span />
        )}
        <span className='grid'>{button}</span>
      </span>
    );
  } else if (layout === 'strip' || layout === 'row') {
    // The words and button on the left, the list on the right (a row's under the postmark)
    face = (
      <span className={`hb-pad grid min-h-0 grid-rows-[minmax(0,1fr)] gap-[calc(var(--fill-s)*2rem)] ${withList ? 'grid-cols-[minmax(0,1fr)_minmax(0,1.3fr)]' : 'grid-cols-[minmax(0,1fr)]'}`}>
        {/* Room at its foot for the button's shadow */}
        <span ref={faceRef} className={`grid min-h-0 content-center-safe justify-items-start overflow-hidden pb-[calc(var(--fill-s)*0.6rem)] ${layout === 'row' ? 'gap-[calc(var(--fill-s)*1.1rem)]' : 'gap-[calc(var(--fill-s)*0.75rem)]'}`}>
          {heading}
          {infoLine}
          {pointList}
          {button}
        </span>
        {sampleList('', postmark ? { paddingTop: Math.round((postmark / 1.5) * 0.7) } : undefined)}
      </span>
    );
  } else {
    // A column: the words, the list taking the room it needs of what's left, the points, the button
    const rowsTemplate = ['auto', infoLine ? 'auto' : null, withList ? 'minmax(0,max-content)' : null, pointList ? 'auto' : null, 'auto'].filter(Boolean);
    face = (
      <span
        ref={faceRef}
        className='hb-pad grid min-h-0 grid-cols-[minmax(0,1fr)] content-evenly justify-items-start gap-[calc(var(--fill-s)*0.9rem)] overflow-hidden'
        style={{ gridTemplateRows: rowsTemplate.join(' ') }}
      >
        {heading}
        {infoLine}
        {sampleList('w-full self-stretch')}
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
      data-house-look='bucket'
      data-fill-layout={frame ? layout : undefined}
      data-fill-level={level}
      data-fill-tight={tight ? '' : undefined}
      className={`house-bucket relative isolate grid size-full overflow-hidden text-left ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': scale || 1 }}
    >
      {postmark ? (
        <img
          src={postmarkPicture}
          alt=''
          width={640}
          height={426}
          decoding='async'
          draggable={false}
          className='pointer-events-none absolute right-[calc(var(--fill-s)*-0.5rem)] top-[calc(var(--fill-s)*0.5rem)] z-[1] block h-auto'
          style={{ width: postmark }}
          data-hb-postmark=''
        />
      ) : null}
      <span aria-hidden='true' className='grid min-h-0 min-w-0'>
        {face}
      </span>
    </Link>
  );
}

export default HouseBucketFill;
