import React, { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import VsMedal from '@/components/vs/VsMedal';
import VsModeStamp from '@/components/vs/VsModeStamp';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { fillFrame } from '@/utils/plans/houseFit';
import { SHOWDOWN_DROPS, SHOWDOWN_ROW_PARTS, showdownBarMin, showdownRows, showdownShows } from '@/utils/plans/houseShowdown';
import { VS_GROUP_WORDS, VS_START, categoryLabel, valueWords } from '@/utils/vs/vsWords';
import { vsCategoryIcon } from '@/utils/vs/vsIcons';
// Styles
import '@/styles/stubTicket.css';
import '@/styles/houseShowdown.css';

// Each side's colour, as the showdown's head to head (components/vs/VsCategories.jsx): the site's burgundy and its gold
const SIDES = ['bg-(--atlas-red-top)', 'bg-(--atlas-gold)'];
// The showdown's "Vs" stamp between the two names: a gold double ring, turned a little
const VERSUS = 'grid shrink-0 -rotate-6 place-items-center rounded-full border-4 border-double border-atlas-gold font-bold uppercase tracking-wider text-atlas-gold';

/** The two of you facing each other over the "Vs" stamp, each with their side's colour (the head to head's top line). */
function Names({ rivals }) {
  const [left, right] = rivals;
  return (
    <span data-showdown-names='' className='grid grid-cols-[minmax(min-content,1fr)_auto_minmax(min-content,1fr)] items-center gap-[calc(var(--fill-s)*0.75rem)] font-bold leading-tight'>
      <span className='grid grid-cols-[auto_auto] items-center justify-start gap-[calc(var(--fill-s)*0.5rem)] text-left'>
        <span data-showdown-dot='' className={`rounded-full ${SIDES[0]}`} />
        <span data-showdown-rival='' className='whitespace-nowrap'>
          {left}
        </span>
      </span>
      <span data-showdown-versus='' className={VERSUS}>
        Vs
      </span>
      <span className='grid grid-cols-[auto_auto] items-center justify-end gap-[calc(var(--fill-s)*0.5rem)] text-right'>
        <span data-showdown-rival='' className='whitespace-nowrap'>
          {right}
        </span>
        <span data-showdown-dot='' className={`rounded-full ${SIDES[1]}`} />
      </span>
    </span>
  );
}

/**
 * One category head to head, as the showdown draws it: its name on a small gold stamp, each side's
 * number and medal, a bar each for their share. Its columns the head to head's (a subgrid), so every
 * category's bar starts and ends in line.
 */
function CategoryRow({ row }) {
  const Icon = vsCategoryIcon(row.category);
  const [yours, theirs] = row.values;
  return (
    <span data-showdown-category={row.category} className='col-span-3 grid grid-cols-subgrid gap-y-[calc(var(--fill-s)*0.45rem)] border-b border-dashed border-atlas-gold-muted/60 py-[calc(var(--fill-s)*0.65rem)] last:border-b-0'>
      <span data-showdown-label='' className='col-span-3 grid grid-cols-[auto_auto] items-center justify-center gap-[calc(var(--fill-s)*0.6rem)] font-bold uppercase tracking-xl'>
        <span data-showdown-icon='' className='grid -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-atlas-gold'>
          <Icon />
        </span>
        <span>{categoryLabel(row.category)}</span>
      </span>
      <span className='col-span-3 grid grid-cols-subgrid items-center'>
        <span data-showdown-value='' className='grid grid-flow-col items-center justify-self-start gap-[calc(var(--fill-s)*0.4rem)] font-bold tabular-nums'>
          <VsMedal medal={row.medals[0]} className='showdown-medal' />
          {valueWords(row.category, yours)}
        </span>
        <span data-showdown-bar='' className='grid overflow-hidden rounded-full border border-atlas-gold-muted' style={{ gridTemplateColumns: `${row.share}fr ${100 - row.share}fr` }}>
          <span className={SIDES[0]} />
          <span className={SIDES[1]} />
        </span>
        <span data-showdown-value='' className='grid grid-flow-col items-center justify-self-end gap-[calc(var(--fill-s)*0.4rem)] font-bold tabular-nums'>
          {valueWords(row.category, theirs)}
          <VsMedal medal={row.medals[1]} className='showdown-medal' />
        </span>
      </span>
    </span>
  );
}

/** One list item's score: the first category's name over the two of you and your numbers either side of the "Vs" stamp. */
function Scoreline({ rivals, row }) {
  const [yours, theirs] = row.values;
  return (
    <span data-showdown-scoreline='' className='grid content-center justify-items-center gap-[calc(var(--fill-s)*0.2rem)]'>
      <span data-showdown-label='' className='whitespace-nowrap font-bold uppercase tracking-xl text-atlas-gold'>
        {categoryLabel(row.category)}
      </span>
      <span className='grid grid-flow-col items-center gap-[calc(var(--fill-s)*0.5rem)] whitespace-nowrap font-bold'>
        <span data-showdown-rival=''>{rivals[0]}</span>
        <span data-showdown-value='' className='grid grid-flow-col items-center gap-[calc(var(--fill-s)*0.3rem)] tabular-nums'>
          <VsMedal medal={row.medals[0]} className='showdown-medal' />
          {valueWords(row.category, yours)}
        </span>
        <span data-showdown-versus='' className={VERSUS}>
          Vs
        </span>
        <span data-showdown-value='' className='grid grid-flow-col items-center gap-[calc(var(--fill-s)*0.3rem)] tabular-nums'>
          {valueWords(row.category, theirs)}
          <VsMedal medal={row.medals[1]} className='showdown-medal' />
        </span>
        <span data-showdown-rival=''>{rivals[1]}</span>
      </span>
    </span>
  );
}

/**
 * Whether the head to head is too cramped to read: wider than its room, a name past its side (each
 * keeps to one line, its side at least as wide), or a bar squeezed narrower than it reads at `scale`.
 */
function cramped(board, scale) {
  if (board.scrollWidth > board.clientWidth + 1) return true;
  const inside = (part, room) => part.left >= room.left - 1 && part.right <= room.right + 1;
  if ([...board.querySelectorAll('[data-showdown-names] [data-showdown-rival]')].some((name) => !inside(name.getBoundingClientRect(), name.parentElement.getBoundingClientRect()))) return true;
  return [...board.querySelectorAll('[data-showdown-bar]')].some((bar) => bar.getBoundingClientRect().width < showdownBarMin(scale));
}

const overflows = (el) => Boolean(el) && (el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1);

/**
 * Our advert for the travel showdown (Vs mode, /travel-showdown), drawn as the showdown itself
 * (31 Dec 2026, the user's wish: each set of adverts in its own look), filling its box exactly
 * whatever its size, as the ticket adverts do (HouseTicketFill; docs/adverts/PLACEMENTS.md): the
 * site's cream paper to the box's edges, on it the showdown's navy card (styles/stubTicket.css, its
 * dashed gold line inside the edge, navy in both modes), Vs mode's kicker between gold lines, the
 * hook large in the card's gold-cream, what it is, then a head to head as the showdown's page draws
 * one (components/vs/VsCategories.jsx): "You" and "A friend" facing each other over the gold "Vs"
 * stamp, each with their colour, and each category (`scores`, an example) on its small gold stamp
 * with both numbers, their medals and a bar each; what it is as a boarding pass's fields
 * (`fields`, as the showdown's list has them) and the button. The box decides the layout
 * (utils/plans/houseFit.js `fillFrame`): a column; a row (the words and button left, the head to
 * head right, a dashed line between); a strip (the same, with less); or a slim one, one list item
 * (Vs mode's round stamp, the words, the first category's score, the button). Measured as it's laid
 * out: while a side doesn't fit it leaves parts out (SHOWDOWN_DROPS), and the head to head goes when
 * it's too cramped to read. Nothing scrolls, nothing spills. One link, telling analytics only which card.
 */
function HouseShowdownFill({ cardKey, to, label, hook, info, cta, rivals = ['You', 'A friend'], scores = [], fields = [], onOpen = null }) {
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
  const drops = SHOWDOWN_DROPS[layout];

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
  const fresh = { key: sizeKey, words: 0, board: 0, noBoard: false, tight: false };
  const [fit, setFit] = useState(fresh);
  const { words, board, noBoard, tight } = fit.key === sizeKey ? fit : fresh;
  const shows = (part) => showdownShows(layout, words, board, part);
  const faceRef = useRef(null);
  const sideRef = useRef(null);
  const boardRef = useRef(null);

  // After each layout: the tight fit if the button is wider than its room; the head to head left
  // out if it's too cramped to read; then a part left out while the words' side, then the head to
  // head's side, doesn't fit
  useLayoutEffect(() => {
    if (!scale) return;
    const now = { key: sizeKey, words, board, noBoard, tight };
    const face = faceRef.current;
    // The button wider than the words' room (a narrow box, 180 wide: squeezed, it lost its arrow)
    const button = face?.querySelector('[data-fill-cta]');
    if (button && !tight) {
      const pad = getComputedStyle(face);
      const room = face.clientWidth - (parseFloat(pad.paddingLeft) || 0) - (parseFloat(pad.paddingRight) || 0);
      if (button.getBoundingClientRect().width > room + 1) {
        setFit({ ...now, tight: true });
        return;
      }
    }
    const shown = boardRef.current;
    if (shown && !noBoard && cramped(shown, scale)) {
      setFit({ ...now, noBoard: true });
      return;
    }
    if (overflows(face) && words < drops.words.length) {
      setFit({ ...now, words: words + 1 });
      return;
    }
    if (overflows(sideRef.current) && board < drops.board.length) setFit({ ...now, board: board + 1 });
  }, [sizeKey, words, board, noBoard, tight, scale, drops]);

  const centred = layout === 'column';
  const rows = showdownRows(scores);
  const withBoard = shows('board') && !noBoard && rivals.length === 2;
  const shownRows = rows.filter((_, at) => SHOWDOWN_ROW_PARTS[at] && shows(SHOWDOWN_ROW_PARTS[at]));

  // Vs mode's kicker, as a comparison's page has it; in a narrow box its name alone, so it keeps to a line
  const kickerWords = size && size.width < 320 ? VS_START.kicker : VS_GROUP_WORDS.kicker;
  const kicker = shows('kicker') ? (
    <span
      data-showdown-kicker=''
      className={`grid items-center gap-[calc(var(--fill-s)*0.6rem)] uppercase tracking-xl text-atlas-gold ${centred ? 'grid-cols-[minmax(0.75rem,2.5rem)_auto_minmax(0.75rem,2.5rem)]' : 'grid-cols-[auto_minmax(1rem,3rem)]'}`}
    >
      {centred ? <span aria-hidden='true' className='h-0.5 bg-atlas-gold-muted' /> : null}
      <span>{kickerWords}</span>
      <span aria-hidden='true' className='h-0.5 bg-atlas-gold-muted' />
    </span>
  ) : null;
  const heading = (
    <span className={`grid gap-[calc(var(--fill-s)*0.45rem)] ${centred ? 'justify-items-center text-center' : 'justify-items-start text-left'}`} data-fill-heading=''>
      {kicker}
      <span data-house-hook='' data-fill-hook='' className='text-balance font-bold text-atlas-title'>
        {hook}
      </span>
    </span>
  );
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' className={`max-w-prose text-pretty ${centred ? 'text-center' : 'text-left'}`}>
      {info}
    </span>
  ) : null;
  // What it is as a boarding pass's fields (the showdown's list's): side by side where they fit,
  // else one under another, each name beside its words
  const across = size ? (layout === 'row' ? size.width * 0.5 : size.width) >= 420 : true;
  const fieldList =
    fields.length && shows('fields') && (layout === 'column' || layout === 'row') ? (
      <span
        data-showdown-fields=''
        data-showdown-across={across ? '' : undefined}
        className={`grid gap-x-[calc(var(--fill-s)*1.75rem)] gap-y-[calc(var(--fill-s)*0.35rem)] ${across ? 'grid-flow-col' : ''} ${centred ? 'justify-center' : 'justify-start'}`}
      >
        {fields.map((field) => (
          <span
            key={field.label}
            data-showdown-field=''
            className={
              across
                ? `grid content-start gap-[calc(var(--fill-s)*0.15rem)] ${centred ? 'justify-items-center' : 'justify-items-start'}`
                : 'grid grid-cols-[auto_auto] items-baseline justify-start gap-2 text-left'
            }
          >
            <span data-showdown-field-label='' className='font-bold uppercase tracking-xl text-atlas-gold'>
              {field.label}
            </span>
            <span data-showdown-field-value='' className='font-semibold'>
              {field.value}
            </span>
          </span>
        ))}
      </span>
    ) : null;
  const headToHead = withBoard ? (
    <span ref={boardRef} data-showdown-board='' data-fill-picture='' className={`grid w-full content-start gap-[calc(var(--fill-s)*0.5rem)] ${centred ? 'max-w-[calc(var(--fill-s)*30rem)]' : ''}`}>
      <Names rivals={rivals} />
      {shownRows.length ? (
        <span className='grid grid-cols-[auto_minmax(0,1fr)_auto] gap-x-[calc(var(--fill-s)*0.75rem)] border-t border-dashed border-atlas-gold-muted'>
          {shownRows.map((row) => (
            <CategoryRow key={row.category} row={row} />
          ))}
        </span>
      ) : null}
    </span>
  ) : null;
  const button = (
    <span data-house-cta='' data-fill-cta='' className='btn-atlas w-max grid-flow-col gap-2 whitespace-nowrap'>
      <span>{cta}</span>
      <PlaneArrow />
    </span>
  );

  let face;
  if (layout === 'slim') {
    // One list item: Vs mode's round stamp, the words, the first category's score, and the button,
    // dashed lines between, as a slim ticket's parts. Every part's room its own row's (min-h-0), so
    // words too long for the row are the words' part's to show (and leave parts out)
    const pad = 0.3 * 16 * scale;
    const stampWidth = size ? Math.round(Math.min(size.height - 2 * pad, size.width / 6)) : 0;
    const score = withBoard && rows.length ? rows[0] : null;
    face = (
      <span className='grid min-h-0 grid-cols-[auto_minmax(0,1fr)_auto_auto] items-stretch' data-showdown-row=''>
        {shows('stamp') ? (
          <span data-fill-picture='' data-showdown-stamp='' className='grid min-h-0 place-items-center p-[12%]' style={{ width: stampWidth }}>
            <VsModeStamp className='max-h-full' />
          </span>
        ) : (
          <span />
        )}
        {/* Centred, but words too long run off its foot, where they're measured */}
        <span ref={faceRef} className='showdown-pad grid min-h-0 content-center-safe gap-[calc(var(--fill-s)*0.2rem)] overflow-hidden'>
          {heading}
          {infoLine}
        </span>
        {score ? (
          <span ref={boardRef} className='showdown-pad grid min-h-0 content-center border-l border-dashed border-atlas-gold-muted' data-showdown-board=''>
            <Scoreline rivals={rivals} row={score} />
          </span>
        ) : (
          <span />
        )}
        <span className='showdown-pad grid min-h-0 content-center border-l border-dashed border-atlas-gold-muted' data-fill-stub=''>
          {button}
        </span>
      </span>
    );
  } else if (layout === 'column') {
    face = (
      <span ref={faceRef} data-showdown-col='' className='showdown-pad grid min-h-0 grid-cols-[minmax(0,1fr)] content-evenly justify-items-center gap-[calc(var(--fill-s)*0.85rem)] overflow-hidden'>
        {heading}
        {infoLine}
        {headToHead}
        {fieldList}
        {button}
      </span>
    );
  } else {
    // A row or a strip: the words and the button left, the head to head right, a dashed line between
    face = (
      <span className={`grid min-h-0 ${withBoard ? (layout === 'row' ? 'grid-cols-[minmax(0,1fr)_minmax(0,0.9fr)]' : 'grid-cols-[minmax(0,1fr)_minmax(0,0.8fr)]') : ''}`} data-fill-row=''>
        <span ref={faceRef} data-showdown-col='' className='showdown-pad grid min-h-0 grid-cols-[minmax(0,1fr)] content-center-safe justify-items-start gap-[calc(var(--fill-s)*0.9rem)] overflow-hidden'>
          {heading}
          {infoLine}
          {fieldList}
          {button}
        </span>
        {withBoard ? (
          <span ref={sideRef} data-showdown-side='' className='showdown-pad grid min-h-0 grid-cols-[minmax(0,1fr)] content-center-safe overflow-hidden border-l border-dashed border-atlas-gold-muted'>
            {headToHead}
          </span>
        ) : null}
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
      data-house-look='showdown'
      data-fill-layout={frame ? layout : undefined}
      data-fill-level={words + board}
      data-fill-tight={tight ? '' : undefined}
      className={`showdown-fill relative isolate grid size-full overflow-hidden bg-atlas-paper font-atlas ${layout === 'slim' ? 'p-[calc(var(--fill-s)*0.3rem)]' : 'p-[calc(var(--fill-s)*0.75rem)]'} ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': frame?.scale ?? 1 }}
    >
      <span aria-hidden='true' className={`stub-ticket relative isolate grid min-h-0 overflow-hidden ${layout === 'slim' ? 'stub-ticket-slim' : ''}`}>
        {face}
        <span data-ticket-line='' className='stub-ticket-line' />
      </span>
    </Link>
  );
}

export default HouseShowdownFill;
