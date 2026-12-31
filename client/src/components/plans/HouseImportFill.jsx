import React, { useCallback, useEffect, useLayoutEffect, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons: Feather's, as the shop's
import { FiCheck } from 'react-icons/fi';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useBoxSize from '@/hooks/useBoxSize';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import GoldSwash from '@/components/common/GoldSwash';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { fillFrame } from '@/utils/plans/houseFit';
import { IMPORT_DROPS, IMPORT_HOOK_STEPS, importHookScale, importShows, importStepsShown } from '@/utils/plans/houseImport';
// Styles
import '@/styles/houseImport.css';

/** Whether `el`'s contents are taller or wider than its room. */
const spills = (el) => el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1;

/** What comes over, each after a ticked box, as the page's own ticked boxes on its cream card (the cream on the darker gold). */
function Ticks({ ticks }) {
  return (
    <span data-import-ticks='' className='grid gap-[calc(var(--fill-s)*0.35rem)]'>
      {ticks.map((tick) => (
        <span key={tick} className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-[calc(var(--fill-s)*0.55rem)]'>
          <span data-import-tick='' className='grid place-items-center rounded-[4px] bg-atlas-gold text-atlas-paper'>
            <FiCheck />
          </span>
          <span className='whitespace-nowrap'>{tick}</span>
        </span>
      ))}
    </span>
  );
}

/**
 * One of the page's step cards (PaperCard's `strip` in dark mode: cream paper, a gold edge with a
 * fine line inside it): "Step 1" in small gold capitals over its title in capitals, on the warmer
 * strip, a gold rule under them, then what it says (`words`) or what comes over (`ticks`).
 */
function StepCard({ step }) {
  return (
    <span data-import-card={step.number ?? 'alone'} className='atlas-card atlas-tokens-cream grid min-w-0 overflow-hidden text-left'>
      <span data-import-strip='' className='paper-aged grid gap-[calc(var(--fill-s)*0.2rem)]'>
        {step.number ? (
          <span data-import-step='' className='uppercase leading-none tracking-xl text-atlas-gold'>
            Step {step.number}
          </span>
        ) : null}
        <span data-import-title='' className='uppercase leading-tight tracking-wide text-atlas-title'>
          {step.heading}
        </span>
      </span>
      <span className='atlas-rule h-px' />
      <span data-import-body='' className='grid'>
        {step.ticks ? <Ticks ticks={step.ticks} /> : step.words}
      </span>
    </span>
  );
}

/**
 * Our advert for bringing Polarsteps trips over, drawn as the import page itself (pages/import/
 * ImportPage.jsx in dark mode: its title, PageTitleCard's, and its step cards, PaperCard's; 31 Dec
 * 2026, the user's wish: each set of adverts in its own look), filling its box exactly whatever its
 * size, as the ticket adverts do (HouseTicketFill; docs/adverts/PLACEMENTS.md): the page's royal navy
 * to the box's edges in both modes; on it the page's name between gold lines, the hook in the title's
 * gold capitals over the gold swash, what it is in the subtitle's italics; the three steps as the
 * page's cream cards (`steps`: the download, what to bring with what comes over ticked, the map), what
 * it promises (`note`), and the button (btn-atlas, the plane after its words). The box decides the
 * layout (utils/plans/houseFit.js `fillFrame`): a column (the title, the cards, the button), a row (the
 * title and button left, the cards stacked beside them), a strip (the words, what comes over, the
 * button) or a slim one, one list item (what comes over ticked, the words, the button). Measured as
 * it's laid out: the tight fit when the button's wider than its room, the hook a size smaller while its
 * longest word is wider than its room, and while the words don't fit, parts left out, least needed
 * first (IMPORT_DROPS). Nothing scrolls, nothing spills. One link, telling analytics only which card.
 */
function HouseImportFill({ cardKey, to, label, hook, info, cta, steps = [], note = '', onOpen = null }) {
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
  const oneRow = layout === 'strip' || layout === 'slim';

  // Fitted again once the fonts are in (the fallback's words are a different length)
  const [fonts, setFonts] = useState(0);
  useEffect(() => {
    let live = true;
    document.fonts?.ready.then(() => live && setFonts(1));
    return () => {
      live = false;
    };
  }, []);
  // What's left out so far for this size: `level` parts (IMPORT_DROPS), the tight fit, the hook's
  // steps down, the page's name without its gold lines (`plainKicker`, as a phone's page title has it),
  // and (a strip's or a slim one's) the card if it's too big for its room
  const sizeKey = size ? `${size.width}x${size.height}:${fonts}` : '';
  const fresh = { key: sizeKey, level: 0, tight: 0, hookStep: 0, plainKicker: false, cardOff: false };
  const [fit, setFit] = useState(fresh);
  const { level, tight, hookStep, plainKicker, cardOff } = fit.key === sizeKey ? fit : fresh;
  const shows = (part) => importShows(layout, level, part);
  const drops = IMPORT_DROPS[layout].length;

  // After each layout: the tight fit if the button is wider than its room (tighter still if it still
  // is: a visitor's "Make your free map" in a box 180 wide); the page's name without
  // its lines if it takes two; the hook a size smaller if its longest word is wider than its room (in
  // a strip or a slim one only once the card's gone, which gives the words its room); a strip's or
  // slim one's card gone if it's too big for its own room; then a part left out while the words
  // don't fit, and the hook smaller if they still don't
  useLayoutEffect(() => {
    if (!scale || !node) return;
    const now = { key: sizeKey, level, tight, hookStep, plainKicker, cardOff };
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
    const kickerWords = plainKicker ? null : node.querySelector('[data-kicker-words]');
    const kickerLine = kickerWords ? parseFloat(getComputedStyle(kickerWords).lineHeight) : 0;
    if (kickerLine && kickerWords.getBoundingClientRect().height > kickerLine * 1.5) {
      setFit({ ...now, plainKicker: true });
      return;
    }
    const hookNode = node.querySelector('[data-fill-hook]');
    const cardGone = cardOff || !importShows(layout, level, 'card');
    const hookWide = hookNode && hookNode.scrollWidth > hookNode.clientWidth + 1;
    if (hookWide && hookStep < IMPORT_HOOK_STEPS && (!oneRow || cardGone)) {
      setFit({ ...now, hookStep: hookStep + 1 });
      return;
    }
    const card = oneRow ? node.querySelector('[data-fill-picture]') : null;
    if (card && spills(card)) {
      setFit({ ...now, cardOff: true });
      return;
    }
    const spilling = [...node.querySelectorAll('[data-fill-face]')].some(spills);
    if (spilling && level < drops) {
      setFit({ ...now, level: level + 1 });
      return;
    }
    if (spilling && hookStep < IMPORT_HOOK_STEPS) setFit({ ...now, hookStep: hookStep + 1 });
  }, [node, sizeKey, level, tight, hookStep, plainKicker, cardOff, layout, oneRow, scale, drops]);

  const centred = layout === 'column';
  const withCard = shows('card') && !cardOff;
  const cards = withCard ? importStepsShown(steps, { alone: oneRow || !shows('others') }) : [];

  // The page's name between gold lines, as the page's title has it (after it in a row, a strip and a
  // slim one, the words at the left), or alone, less spaced, where with them it would take two lines
  const kickerLines = plainKicker ? 'grid-cols-[auto] tracking-wider' : centred ? 'grid-cols-[2.5rem_auto_2.5rem] tracking-xl' : 'grid-cols-[auto_2.5rem] tracking-xl';
  const kicker = shows('kicker') ? (
    <span
      data-house-kicker=''
      data-fill-kicker=''
      data-kicker-plain={plainKicker ? '' : undefined}
      className={`grid items-center gap-[calc(var(--fill-s)*0.75rem)] uppercase text-ground-ink ${centred ? 'justify-center' : 'justify-start'} ${kickerLines}`}
    >
      {centred && !plainKicker ? <span className='h-px bg-ground-gold' /> : null}
      <span data-kicker-words=''>
        {CompanyName} · Import
      </span>
      {plainKicker ? null : <span className='h-px bg-ground-gold' />}
    </span>
  ) : null;
  const hookLine = (
    <span
      data-house-hook=''
      data-fill-hook=''
      data-hook-step={hookStep || undefined}
      className='max-w-full text-balance font-bold uppercase tracking-wider text-ground-title [text-shadow:var(--ground-title-shadow)]'
      style={{ '--hook-k': importHookScale(hookStep) }}
    >
      {hook}
    </span>
  );
  const swash = shows('swash') && layout !== 'slim' ? <GoldSwash className='import-swash text-ground-gold' /> : null;
  const heading = (
    <span data-fill-heading='' className={`grid w-full min-w-0 grid-cols-[minmax(0,1fr)] gap-[calc(var(--fill-s)*0.6rem)] ${centred ? 'justify-items-center' : 'justify-items-start'}`}>
      {kicker}
      {hookLine}
      {swash}
    </span>
  );
  const infoLine = shows('info') ? (
    <span data-house-info='' data-fill-info='' className='max-w-prose text-pretty italic text-ground-ink'>
      {info}
    </span>
  ) : null;
  const noteLine =
    note && shows('note') && !oneRow ? (
      <span data-import-note='' className='max-w-prose text-pretty text-ground-muted'>
        {note}
      </span>
    ) : null;
  const button = (
    <span data-house-cta='' data-fill-cta='' className='btn-atlas w-max grid-flow-col gap-2 whitespace-nowrap'>
      <span>{cta}</span>
      <PlaneArrow />
    </span>
  );
  const gap = 'gap-[calc(var(--fill-s)*1rem)]';
  const cardStack = cards.length ? (
    <span data-fill-picture='' data-import-cards={cards.length} className='grid w-full min-w-0 content-center gap-[calc(var(--fill-s)*0.7rem)]'>
      {cards.map((step) => (
        <StepCard key={step.title} step={step} />
      ))}
    </span>
  ) : null;

  let face;
  if (layout === 'slim') {
    // One list item: what comes over ticked on a small cream card, the words, the button
    const what = cards[0];
    face = (
      <span className='grid min-h-0 grid-cols-[auto_minmax(0,1fr)_auto] grid-rows-[minmax(0,1fr)] items-stretch' data-import-one-row=''>
        {what ? (
          <span data-fill-picture='' className='grid min-h-0 place-items-center overflow-hidden p-[calc(var(--fill-s)*0.35rem)]' style={{ maxWidth: Math.round(size.width / 4) }}>
            <span data-import-card='ticks' className='atlas-card atlas-tokens-cream grid content-center overflow-hidden'>
              <Ticks ticks={what.ticks} />
            </span>
          </span>
        ) : (
          <span />
        )}
        {/* Centred, but words too long run off its foot, where they're measured */}
        <span data-fill-face='words' className='import-pad grid min-h-0 grid-cols-[minmax(0,1fr)] content-center-safe gap-[calc(var(--fill-s)*0.2rem)] overflow-hidden'>
          {kicker}
          {hookLine}
          {infoLine}
        </span>
        <span data-fill-face='stub' className='import-pad grid min-h-0 content-center-safe justify-items-center overflow-hidden'>
          {button}
        </span>
      </span>
    );
  } else if (layout === 'strip') {
    // One row: the words, what comes over on its card, the button
    face = (
      <span className='grid min-h-0 grid-cols-[minmax(0,1fr)_auto_auto] grid-rows-[minmax(0,1fr)] items-stretch' data-import-one-row=''>
        <span data-fill-face='words' className='import-pad grid min-h-0 grid-cols-[minmax(0,1fr)] content-center-safe gap-[calc(var(--fill-s)*0.6rem)] overflow-hidden'>
          {heading}
          {infoLine}
        </span>
        {cards.length ? (
          <span data-fill-picture='' className='import-strip-card grid min-h-0 content-center overflow-hidden'>
            <StepCard step={cards[0]} />
          </span>
        ) : null}
        <span data-fill-face='stub' className='import-pad grid min-h-0 content-center-safe justify-items-center overflow-hidden'>
          {button}
        </span>
      </span>
    );
  } else if (layout === 'row') {
    face = (
      <span
        className={`import-pad grid min-h-0 grid-rows-[minmax(0,1fr)] gap-[calc(var(--fill-s)*2rem)] ${cardStack ? 'grid-cols-[minmax(0,1fr)_minmax(0,0.85fr)]' : 'grid-cols-[minmax(0,1fr)]'}`}
        data-fill-row=''
      >
        <span data-fill-face='words' className={`grid min-h-0 grid-cols-[minmax(0,1fr)] content-center-safe justify-items-start overflow-hidden text-left ${gap}`}>
          {heading}
          {infoLine}
          {noteLine}
          {button}
        </span>
        {cardStack ? (
          <span data-fill-face='cards' className='grid min-h-0 grid-cols-[minmax(0,1fr)] content-center-safe overflow-hidden'>
            {cardStack}
          </span>
        ) : null}
      </span>
    );
  } else {
    face = (
      <span data-fill-face='words' className={`import-pad grid min-h-0 grid-cols-[minmax(0,1fr)] content-evenly justify-items-center overflow-hidden text-center ${gap}`}>
        {heading}
        {infoLine}
        {cardStack ? <span className='grid w-full max-w-[calc(var(--fill-s)*30rem)] justify-self-center'>{cardStack}</span> : null}
        {noteLine}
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
      data-house-look='import'
      data-fill-layout={frame ? layout : undefined}
      data-fill-level={level}
      data-fill-tight={tight || undefined}
      className={`import-fill atlas-band atlas-tokens-navy relative isolate grid size-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] overflow-hidden text-left font-atlas ${layout === 'slim' ? 'p-[calc(var(--fill-s)*0.3rem)]' : 'p-[calc(var(--fill-s)*0.75rem)]'} ${frame ? '' : 'invisible'}`}
      style={{ '--fill-s': scale || 1 }}
    >
      <span aria-hidden='true' className='grid min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)]'>
        {face}
      </span>
    </Link>
  );
}

export default HouseImportFill;
