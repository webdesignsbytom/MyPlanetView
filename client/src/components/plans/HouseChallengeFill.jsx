import React, { useCallback, useEffect, useLayoutEffect, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaFlagCheckered } from 'react-icons/fa';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import Medal from '@/components/common/Medal';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { fillFrame } from '@/utils/plans/houseFit';
import { CHALLENGE_DROPS, CHALLENGE_STATUS, CHALLENGE_STATUS_LOOK, challengeBoard, challengeFields, challengePodium, challengeShows } from '@/utils/plans/houseChallenge';
// Styles
import '@/styles/stubTicket.css';
import '@/styles/houseChallenge.css';

// A punched notch where a perforation meets the ticket's edge, showing the advert's cream ground
const NOTCH = 'absolute z-[2] size-5 rounded-full border border-atlas-gold-muted bg-atlas-paper';
// A leaderboard row's notches, showing the ticket's own navy (ChallengeLeaderboard's)
const ROW_NOTCH = 'stub-ticket-notch absolute -right-2.5 size-5 rounded-full';

/** Whether `el`'s contents are taller or wider than its room. */
const spills = (el) => el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1;

/**
 * The ticket's tear-off stub, as the challenges list's (common/StubTicket): the chequered flag as a
 * round rubber stamp, the ticket's number and a barcode, behind a dashed perforation punched at both
 * ends. Along the top in a column (as a phone's), down the left otherwise; a slim one's the flag alone.
 */
function FlagStub({ across = false, flagOnly = false }) {
  return (
    <span
      data-challenge-stub={across ? 'top' : 'side'}
      className={`stub-ticket-stub relative grid items-center ${
        across
          ? 'grid-cols-[auto_auto_minmax(0,1fr)_auto] gap-[calc(var(--fill-s)*1rem)] border-b-2 border-dashed'
          : 'content-center justify-items-center gap-[calc(var(--fill-s)*0.7rem)] border-r-2 border-dashed'
      }`}
    >
      <span data-challenge-flag='' className='grid -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-atlas-gold'>
        <FaFlagCheckered />
      </span>
      {flagOnly ? null : (
        <>
          <span data-challenge-number='' className='whitespace-nowrap font-bold uppercase tracking-xl text-atlas-gold'>
            No. 01
          </span>
          {across ? <span /> : null}
          <span data-barcode='' className='atlas-barcode' />
        </>
      )}
      {across ? (
        <>
          <span className={`${NOTCH} -bottom-2.5 -left-2.5`} />
          <span className={`${NOTCH} -bottom-2.5 -right-2.5`} />
        </>
      ) : (
        <>
          <span className={`${NOTCH} -right-2.5 -top-2.5`} />
          <span className={`${NOTCH} -bottom-2.5 -right-2.5`} />
        </>
      )}
    </span>
  );
}

/**
 * The sample race's leaderboard, as a challenge's page draws it (ChallengeLeaderboard): each one a
 * slim ticket, its stub the medal with the place under it (a place past the podium as a round rubber
 * stamp), the name, and the score as a boarding pass's field, the number over its words; your own
 * row's edge the brighter gold, someone's gain since you last looked ("+2") beside their score.
 * `compact`: the score under the name, where beside it they'd be squeezed (a narrow box).
 */
function Board({ rows, compact = false, withGain = true }) {
  return (
    <span data-challenge-board={compact ? 'compact' : 'wide'} className='grid gap-[calc(var(--fill-s)*0.6rem)]'>
      <span data-challenge-label='' className='font-bold uppercase tracking-xl text-atlas-gold'>
        Leaderboard
      </span>
      {rows.map((row) => (
        <span
          key={row.name}
          data-challenge-row={row.medal ?? 'rest'}
          data-you={row.isYou ? '' : undefined}
          className={`stub-ticket stub-ticket-slim challenge-navy relative grid overflow-hidden ${row.isYou ? 'stub-ticket-you' : ''}`}
        >
          <span className='stub-ticket-stub relative grid content-center justify-items-center gap-[calc(var(--fill-s)*0.3rem)] border-r-2 border-dashed py-[calc(var(--fill-s)*0.5rem)]'>
            {row.medal ? (
              <>
                <Medal tier={row.medal} className='challenge-row-medal block' />
                <span data-challenge-place='' className='font-bold uppercase leading-none tracking-xl text-atlas-gold'>
                  {row.place}
                </span>
              </>
            ) : (
              <span data-challenge-place='' className='challenge-row-medal grid -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold-muted font-bold uppercase tracking-wider text-atlas-gold'>
                {row.place}
              </span>
            )}
            <span className={`${ROW_NOTCH} -top-2.5`} />
            <span className={`${ROW_NOTCH} -bottom-2.5`} />
          </span>
          <span
            data-board-fit=''
            className={`grid min-w-0 items-center overflow-hidden px-[calc(var(--fill-s)*1rem)] py-[calc(var(--fill-s)*0.45rem)] ${compact ? 'content-center gap-[calc(var(--fill-s)*0.2rem)]' : 'grid-cols-[minmax(0,1fr)_auto] gap-3'}`}
          >
            <span data-board-fit='' data-challenge-name='' className={`overflow-hidden font-semibold ${compact ? '' : 'whitespace-nowrap'}`}>
              {row.name}
            </span>
            {compact ? (
              <span data-board-fit='' data-challenge-count-line='' className='overflow-hidden whitespace-nowrap font-bold uppercase tracking-wider text-atlas-gold'>
                {row.number} {row.words}
              </span>
            ) : (
              <span className='grid grid-flow-col items-center gap-2'>
                {withGain && row.gain ? (
                  <span data-challenge-gain='' className='rounded-full bg-atlas-gold/20 px-2 py-0.5 font-bold text-atlas-gold'>
                    +{row.gain}
                  </span>
                ) : null}
                <span className='grid justify-items-end text-right'>
                  <span data-challenge-score='' className='font-bold leading-none'>
                    {row.number}
                  </span>
                  <span data-challenge-words='' className='uppercase leading-tight tracking-wider text-atlas-gold'>
                    {row.words}
                  </span>
                </span>
              </span>
            )}
          </span>
        </span>
      ))}
    </span>
  );
}

/** The podium in a strip or a slim one: the leaderboard's medals over their places, the winner's in the middle, bigger. */
function Podium({ rows, size }) {
  const medalled = rows.filter((row) => row.medal).slice(0, 3);
  const order = [medalled[1], medalled[0], medalled[2]].filter(Boolean);
  return (
    <span data-challenge-podium='' className='grid grid-flow-col items-end justify-center gap-[calc(var(--fill-s)*0.75rem)]'>
      {order.map((row) => {
        const side = row.rank === 1 ? size.gold : size.other;
        return (
          <span key={row.name} data-podium-place={row.rank} className='grid justify-items-center gap-[3px]'>
            <span className='grid [&>img]:size-full' style={{ width: side, height: side }}>
              <Medal tier={row.medal} className='block' />
            </span>
            <span data-challenge-place='' className='font-bold uppercase leading-none tracking-xl text-atlas-gold'>
              {row.place}
            </span>
          </span>
        );
      })}
    </span>
  );
}

/**
 * Our advert for friends challenges, drawn as a challenge's own ticket (the challenges page's,
 * components/challenges/ChallengeListCard.jsx and ChallengeLeaderboard.jsx; 31 Dec 2026, the user's
 * wish: each set of adverts in its own look), filling its box exactly whatever its size, as the
 * ticket adverts do (HouseTicketFill; docs/adverts/PLACEMENTS.md): the page's cream paper to the
 * box's edges, on it the navy ticket in both modes, its stub the chequered flag stamped with its
 * number and barcode; "From My Planet View" with the "On now" status stamped beside it, the hook as a
 * challenge's title, what it is, its fields as a boarding pass's (what it counts, when, how many can
 * be in it), a sample race's leaderboard (`board`: "You" and two clearly made-up friends, their
 * medals and scores) and the button (btn-atlas, the plane after its words). The box decides the
 * layout (utils/plans/houseFit.js `fillFrame`): a column (the stub along the top); a row (the stub
 * down the left, the words and button, the leaderboard beside them); a strip (the stub, the words,
 * the podium's three medals, the button in a stub punched top and bottom); or a slim one, one list
 * item. Measured as it's laid out: the tight fit when the button's wider than its room, the scores
 * under the names (then no leaderboard) when they'd be squeezed, and while the words don't fit, parts
 * left out, least needed first (CHALLENGE_DROPS). Nothing scrolls, nothing spills. One link, telling
 * analytics only which card.
 */
function HouseChallengeFill({ cardKey, to, label, hook, info, cta, measure = 'COUNTRIES', when = 'This year', board = [], onOpen = null }) {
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

  // Fitted again once the fonts are in (the fallback's words are a different length)
  const [fonts, setFonts] = useState(0);
  useEffect(() => {
    let live = true;
    document.fonts?.ready.then(() => live && setFonts(1));
    return () => {
      live = false;
    };
  }, []);
  // What's left out so far for this size: `level` parts (CHALLENGE_DROPS), the tight fit (1, then 2), and the
  // leaderboard's `form` ('wide', 'compact' with the scores under the names, or 'off')
  const sizeKey = size ? `${size.width}x${size.height}:${fonts}` : '';
  const fresh = { key: sizeKey, level: 0, tight: 0, form: 'wide' };
  const [fit, setFit] = useState(fresh);
  const { level, tight, form } = fit.key === sizeKey ? fit : fresh;
  const shows = (part) => challengeShows(layout, level, part);

  // After each layout: the tight fit if the button is wider than its room (tighter still if it
  // still is), then the leaderboard's
  // scores under the names (then none) if they're squeezed, then a part left out while a face's
  // words don't fit
  useLayoutEffect(() => {
    if (!scale || !node) return;
    const now = { key: sizeKey, level, tight, form };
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
    const boardNode = node.querySelector('[data-challenge-board]');
    if (boardNode && [...boardNode.querySelectorAll('[data-board-fit]')].some(spills)) {
      setFit({ ...now, form: form === 'wide' ? 'compact' : 'off' });
      return;
    }
    if ([...node.querySelectorAll('[data-fill-face]')].some(spills) && level < CHALLENGE_DROPS[layout].length) setFit({ ...now, level: level + 1 });
  }, [node, sizeKey, level, tight, form, layout, scale]);

  const rows = challengeBoard({ measure, board });
  const withBoard = (layout === 'column' || layout === 'row') && rows.length > 1 && shows('board') && form !== 'off';
  const boardRows = withBoard ? rows.slice(0, shows('third') ? 3 : 2) : [];
  const podium = shows('podium') && rows.some((row) => row.medal) && size ? challengePodium(layout, size.height, scale) : null;

  const kicker = shows('kicker') ? (
    <span data-house-kicker='' data-fill-kicker='' className='font-bold uppercase tracking-xl text-atlas-gold'>
      From My Planet View
    </span>
  ) : null;
  const stamp =
    shows('stamp') && layout !== 'slim' ? (
      <span data-challenge-status='RUNNING' className={`w-max -rotate-6 rounded-md border-2 border-double font-bold uppercase tracking-xl ${CHALLENGE_STATUS_LOOK}`}>
        {CHALLENGE_STATUS}
      </span>
    ) : null;
  // The small title and, at its right, the status stamp, as a challenge's ticket has it by its title
  const topLine =
    kicker || stamp ? (
      <span data-challenge-top='' className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-[calc(var(--fill-s)*1rem)]'>
        {kicker ?? <span />}
        {stamp}
      </span>
    ) : null;
  const hookLine = (
    <span data-house-hook='' data-fill-hook='' className='text-balance font-bold text-atlas-title'>
      {hook}
    </span>
  );
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' className='max-w-prose text-pretty'>
      {info}
    </span>
  ) : null;
  const fields = shows('fields') ? (
    <span data-challenge-fields='' className='grid grid-cols-[repeat(auto-fit,minmax(max(6.75rem,calc(var(--fill-s)*8.5rem)),1fr))] gap-x-[calc(var(--fill-s)*1.5rem)] gap-y-[calc(var(--fill-s)*0.6rem)]'>
      {challengeFields({ measure, when }).map((field) => (
        <span key={field.key} data-challenge-field={field.key} className='grid content-start gap-0.5'>
          <span data-challenge-label='' className='font-bold uppercase tracking-xl text-atlas-gold'>
            {field.label}
          </span>
          <span data-challenge-value='' className='text-balance font-semibold'>
            {field.value}
          </span>
        </span>
      ))}
    </span>
  ) : null;
  const leaderboard = withBoard ? <Board rows={boardRows} compact={form === 'compact'} withGain={shows('gain')} /> : null;
  const button = (
    <span data-house-cta='' data-fill-cta='' className='btn-atlas w-max grid-flow-col gap-2 whitespace-nowrap'>
      <span>{cta}</span>
      <PlaneArrow />
    </span>
  );
  const gap = 'gap-[calc(var(--fill-s)*0.9rem)]';

  let face;
  if (layout === 'slim' || layout === 'strip') {
    // One row: the stub, the words, the podium, and the button in a stub punched top and bottom
    const slim = layout === 'slim';
    face = (
      <span className='grid min-h-0 grid-cols-[auto_minmax(0,1fr)_auto_auto] grid-rows-[minmax(0,1fr)] items-stretch' data-challenge-one-row=''>
        <FlagStub flagOnly={slim} />
        {/* Centred, but words too long run off its foot, where they're measured */}
        <span data-fill-face='words' className={`challenge-pad grid min-h-0 content-center-safe overflow-hidden ${slim ? 'gap-[calc(var(--fill-s)*0.2rem)]' : 'gap-[calc(var(--fill-s)*0.6rem)]'}`}>
          {kicker}
          {hookLine}
          {infoLine}
        </span>
        {podium ? (
          <span data-fill-picture='' className={`grid min-h-0 place-items-center ${slim ? 'px-[calc(var(--fill-s)*0.75rem)]' : 'px-[calc(var(--fill-s)*1rem)]'}`}>
            <Podium rows={rows} size={podium} />
          </span>
        ) : (
          <span />
        )}
        <span className='relative grid min-h-0 border-l-2 border-dashed border-atlas-gold-muted' data-fill-stub=''>
          <span className={`${NOTCH} -left-2.5 -top-2.5`} />
          <span className={`${NOTCH} -bottom-2.5 -left-2.5`} />
          <span data-fill-face='stub' className={`challenge-pad grid min-h-0 content-center-safe justify-items-center overflow-hidden ${gap}`}>
            {stamp}
            {button}
          </span>
        </span>
      </span>
    );
  } else if (layout === 'row') {
    face = (
      <span className='grid min-h-0 grid-cols-[auto_minmax(0,1fr)] grid-rows-[minmax(0,1fr)]'>
        <FlagStub />
        <span className={`grid min-h-0 grid-rows-[minmax(0,1fr)] ${withBoard ? 'grid-cols-[minmax(0,1fr)_minmax(0,0.9fr)]' : 'grid-cols-[minmax(0,1fr)]'}`} data-fill-row=''>
          <span data-fill-face='words' className={`challenge-pad grid min-h-0 content-center-safe overflow-hidden ${gap}`}>
            {topLine}
            {hookLine}
            {infoLine}
            {fields}
            {button}
          </span>
          {withBoard ? (
            <span data-fill-face='board' className='challenge-pad grid min-h-0 content-center-safe overflow-hidden'>
              {leaderboard}
            </span>
          ) : null}
        </span>
      </span>
    );
  } else {
    const withStub = shows('stub');
    face = (
      <span className={`grid min-h-0 ${withStub ? 'grid-rows-[auto_minmax(0,1fr)]' : 'grid-rows-[minmax(0,1fr)]'}`}>
        {withStub ? <FlagStub across /> : null}
        <span data-fill-face='words' className={`challenge-pad grid min-h-0 content-evenly overflow-hidden ${gap}`}>
          {topLine}
          {hookLine}
          {infoLine}
          {fields}
          {leaderboard}
          {button}
        </span>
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
      data-house-look='challenge'
      data-fill-layout={frame ? layout : undefined}
      data-fill-level={level}
      data-fill-board={withBoard ? form : undefined}
      data-fill-tight={tight || undefined}
      className={`challenge-fill relative isolate grid size-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] overflow-hidden bg-atlas-paper text-left font-atlas ${layout === 'slim' ? 'p-[calc(var(--fill-s)*0.3rem)]' : 'p-[calc(var(--fill-s)*0.75rem)]'} ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': scale || 1 }}
    >
      <span
        aria-hidden='true'
        className={`stub-ticket challenge-navy atlas-tokens-navy relative isolate grid min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] overflow-hidden ${layout === 'slim' ? 'stub-ticket-slim' : ''}`}
      >
        {face}
        <span data-ticket-line='' className='stub-ticket-line' />
      </span>
    </Link>
  );
}

export default HouseChallengeFill;
