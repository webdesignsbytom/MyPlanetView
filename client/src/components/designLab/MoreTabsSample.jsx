import React, { useId, useRef, useState } from 'react';
// Icons
import { FaMap, FaMountain, FaPalette, FaPaw, FaPlane, FaRoute } from 'react-icons/fa';
// Utils
import { TAB_SAMPLE_SETS } from '@/utils/designLab/tabOptions';
import { nextTabIndex } from '@/utils/layout/panelTabs';
// Styles
import '@/styles/tabLab.css';

const ICONS = { palette: FaPalette, map: FaMap, paw: FaPaw, mountain: FaMountain, route: FaRoute };

// The words on every tab: the name in the book serif's capitals, a count under it
function Words({ tab, icon = null, className = '' }) {
  const Icon = icon;
  return (
    <span className={`relative grid justify-items-center gap-0.5 text-center ${className}`}>
      <span className='grid grid-flow-col items-center gap-1.5 font-travel text-sm uppercase leading-tight tracking-wide'>
        {Icon ? <Icon aria-hidden='true' /> : null}
        <span>{tab.label}</span>
      </span>
      {tab.count ? <span className='text-2xs'>{tab.count}</span> : null}
    </span>
  );
}

// A gold line along the row's foot; `layer` puts it over the tabs not chosen (cards with a gold top)
const Rule = ({ layer = '' }) => <span aria-hidden='true' className={`absolute inset-x-0 bottom-0 h-px bg-atlas-gold-muted ${layer}`} data-more-rule='' />;

// Two clip-path layers (an edge and its paper inside), as the panel tabs' (rounded tabs, luggage tags)
function Layers({ edge, paper, edgeShape, paperShape, reach = 'bottom-0' }) {
  return (
    <>
      <span aria-hidden='true' className={`absolute inset-x-0 top-0 ${reach} ${edge}`} style={{ clipPath: edgeShape }} data-tab-edge='' />
      <span aria-hidden='true' className={`absolute inset-x-0 top-0 ${reach} ${paper}`} style={{ clipPath: paperShape }} data-tab-paper='' />
    </>
  );
}

// Round-topped tabs whose sides curve out into the line at their foot
const ROUNDED_EDGE =
  'shape(from 0 100%, curve to 10px calc(100% - 10px) with 10px 100%, line to 10px 10px, curve to 20px 0 with 10px 0, line to calc(100% - 20px) 0, curve to calc(100% - 10px) 10px with calc(100% - 10px) 0, line to calc(100% - 10px) calc(100% - 10px), curve to 100% 100% with calc(100% - 10px) 100%, close)';
const ROUNDED_PAPER =
  'shape(from 1.5px 100%, curve to 11.5px calc(100% - 10px) with 11.5px 100%, line to 11.5px 11px, curve to 20px 1.5px with 11.5px 1.5px, line to calc(100% - 20px) 1.5px, curve to calc(100% - 11.5px) 11px with calc(100% - 11.5px) 1.5px, line to calc(100% - 11.5px) calc(100% - 10px), curve to calc(100% - 1.5px) 100% with calc(100% - 11.5px) 100%, close)';
// A luggage tag pointing left, and its paper 1px inside
const TAG_EDGE = 'polygon(16px 0, 100% 0, 100% 100%, 16px 100%, 0 50%)';
const TAG_PAPER = 'polygon(16.4px 1px, calc(100% - 1px) 1px, calc(100% - 1px) calc(100% - 1px), 16.4px calc(100% - 1px), 1.2px 50%)';
// The map banner's ribbon, its ends cut in a V
const RIBBON = 'polygon(0 0, 100% 0, calc(100% - 10px) 50%, 100% 100%, 0 100%, 10px 50%)';

// Sharing the width (never narrower than its words), or each as wide as its words
const SHARED = 'w-full min-w-max auto-cols-fr';
const NATURAL = 'min-w-max auto-cols-max justify-start';

/**
 * Each design: the row's classes (`row`), anything drawn behind the tabs (`behind(count)`), each tab's
 * classes (`tab`, then `on` or `off`) and what goes in it (`draw(tab, on)`). Every tab in a row is
 * one height (a grid row stretches them).
 */
const DESIGNS = {
  underline: {
    row: SHARED,
    behind: () => <Rule />,
    tab: 'grid place-items-center px-4 pb-3 pt-2 transition-colors',
    on: 'text-atlas-gold-bright',
    off: 'text-atlas-muted hover:text-atlas-cream',
    draw: (tab, on) => (
      <>
        <Words tab={tab} />
        <span aria-hidden='true' className={`absolute inset-x-3 bottom-0 h-[3px] rounded-full ${on ? 'bg-atlas-gold-bright' : ''}`} data-more-mark='' />
      </>
    ),
  },
  segmented: {
    row: `${SHARED} gap-1 rounded-full border border-atlas-gold-muted bg-atlas-deep p-1 shadow-[inset_0_2px_5px_var(--atlas-shadow)]`,
    tab: 'grid place-items-center rounded-full px-4 py-2 transition',
    on: 'bg-linear-to-b from-atlas-gold-bright to-atlas-gold text-atlas-deep shadow-[0_2px_5px_var(--atlas-shadow)]',
    off: 'text-atlas-cream hover:bg-atlas-raised',
    draw: (tab) => <Words tab={tab} />,
  },
  tickets: {
    row: `${NATURAL} gap-2`,
    tab: 'lab-ticket-tab grid place-items-center border border-atlas-gold-muted py-2 pl-9 pr-6 transition-colors',
    on: 'bg-(--atlas-red-top) text-atlas-cream',
    off: 'bg-atlas-raised text-atlas-muted hover:text-atlas-cream',
    draw: (tab) => (
      <>
        <span aria-hidden='true' className='absolute inset-y-2 left-5 border-l border-dashed border-current opacity-50' />
        <Words tab={tab} />
      </>
    ),
  },
  tags: {
    row: `${NATURAL} gap-3`,
    tab: 'grid place-items-center py-2 pl-10 pr-5',
    on: 'text-atlas-deep',
    off: 'text-atlas-muted hover:text-atlas-cream',
    draw: (tab, on) => (
      <>
        <Layers
          edge={on ? 'bg-atlas-gold-bright' : 'bg-atlas-gold-muted'}
          paper={on ? 'bg-atlas-paper' : 'bg-atlas-raised'}
          edgeShape={TAG_EDGE}
          paperShape={TAG_PAPER}
        />
        {/* The punched hole, the card showing through */}
        <span aria-hidden='true' className='absolute left-[1.15rem] top-1/2 size-2.5 -translate-y-1/2 rounded-full border border-atlas-gold-muted bg-atlas-deep' />
        <Words tab={tab} />
      </>
    ),
  },
  stamps: {
    row: `${NATURAL} gap-3 px-1`,
    tab: 'grid place-items-center rounded-md border-4 border-double px-4 py-1.5 font-bold transition',
    on: '-rotate-2 border-atlas-gold-bright bg-atlas-raised text-atlas-gold-bright',
    off: 'border-atlas-gold-muted/60 text-atlas-muted hover:text-atlas-cream',
    draw: (tab) => <Words tab={tab} className='tracking-widest' />,
  },
  ribbon: {
    row: `${SHARED} gap-1 pb-2`,
    behind: () => <Rule />,
    tab: 'grid place-items-center px-6 py-2 transition-colors',
    on: 'text-atlas-cream',
    off: 'text-atlas-muted hover:text-atlas-cream',
    draw: (tab, on) => (
      <>
        {on ? (
          <span aria-hidden='true' className='absolute inset-0 bg-(--atlas-red-top)' style={{ clipPath: RIBBON }} data-tab-paper=''>
            <span className='absolute inset-x-4 inset-y-1 border-y border-dashed border-atlas-gold/70' />
          </span>
        ) : null}
        <Words tab={tab} />
      </>
    ),
  },
  rounded: {
    row: NATURAL,
    behind: () => <Rule />,
    tab: 'grid place-items-center px-7 pb-2 pt-2.5',
    on: 'z-10 text-atlas-gold-bright',
    off: 'text-atlas-muted hover:text-atlas-cream',
    draw: (tab, on) => (
      <>
        <Layers
          edge='bg-atlas-gold-muted'
          paper={on ? 'bg-atlas-field' : 'bg-atlas-deep'}
          edgeShape={ROUNDED_EDGE}
          paperShape={ROUNDED_PAPER}
          reach={on ? 'bottom-0' : 'bottom-px'}
        />
        <Words tab={tab} />
      </>
    ),
  },
  tiles: {
    row: `${SHARED} gap-2`,
    tab: 'grid content-center justify-items-center gap-1.5 rounded-xl border px-4 py-3 transition',
    on: 'border-atlas-gold bg-atlas-raised text-atlas-gold-bright shadow-[0_3px_8px_var(--atlas-shadow)]',
    off: 'border-atlas-gold-muted/40 text-atlas-muted hover:border-atlas-gold-muted hover:text-atlas-cream',
    draw: (tab, on) => {
      const Icon = ICONS[tab.icon];
      return (
        <>
          <span aria-hidden='true' className={`grid size-9 place-items-center rounded-full border ${on ? 'border-atlas-gold-bright bg-atlas-deep' : 'border-atlas-gold-muted/60'}`}>
            <Icon />
          </span>
          <Words tab={tab} />
        </>
      );
    },
  },
  flight: {
    row: SHARED,
    // The dotted path, from the first stop to the last (each in the middle of its tab), through
    // the middle of each stop
    behind: (count) => (
      <span
        aria-hidden='true'
        className='absolute bottom-[11px] border-t-2 border-dotted border-atlas-gold-muted'
        style={{ left: `${50 / count}%`, right: `${50 / count}%` }}
        data-more-rule=''
      />
    ),
    tab: 'grid grid-rows-[1fr_auto] justify-items-center gap-2 px-4 pt-1',
    on: 'text-atlas-gold-bright',
    off: 'text-atlas-muted hover:text-atlas-cream',
    draw: (tab, on) => (
      <>
        <Words tab={tab} className='self-end' />
        <span aria-hidden='true' className='relative grid size-6 place-items-center' data-more-mark=''>
          {on ? (
            <span className='grid size-6 place-items-center rounded-full bg-atlas-deep text-sm text-atlas-gold-bright'>
              <FaPlane />
            </span>
          ) : (
            <span className='size-2.5 rounded-full border-2 border-atlas-gold-muted bg-atlas-deep' />
          )}
        </span>
      </>
    ),
  },
  brass: {
    row: `${SHARED} gap-2`,
    tab: 'grid place-items-center rounded-sm border px-6 py-2 transition',
    on: 'border-atlas-gold-bright bg-linear-to-b from-atlas-gold-bright via-atlas-gold to-atlas-gold-muted text-atlas-deep shadow-[inset_0_1px_0_var(--atlas-focus),0_2px_5px_var(--atlas-shadow)] [text-shadow:0_1px_0_var(--atlas-focus)]',
    off: 'border-atlas-gold-muted/60 bg-atlas-deep text-atlas-muted hover:text-atlas-cream',
    draw: (tab, on) => (
      <>
        {['left-1 top-1', 'right-1 top-1', 'left-1 bottom-1', 'right-1 bottom-1'].map((at) => (
          <span key={at} aria-hidden='true' className={`absolute size-1 rounded-full ${at} ${on ? 'bg-atlas-gold-muted' : 'bg-atlas-gold-muted/60'}`} />
        ))}
        <Words tab={tab} className='font-bold' />
      </>
    ),
  },
  topEdge: {
    row: `${SHARED} gap-1`,
    // Over the tabs not chosen, under the chosen one, which covers it
    behind: () => <Rule layer='z-[5]' />,
    tab: 'grid place-items-center rounded-t-lg border border-b-0 border-t-4 px-4 pb-2.5 pt-2 transition-colors',
    on: 'z-10 border-atlas-gold-muted border-t-atlas-gold-bright bg-atlas-raised text-atlas-gold-bright',
    off: 'border-transparent border-t-atlas-gold-muted/40 bg-atlas-deep/60 text-atlas-muted hover:text-atlas-cream',
    draw: (tab) => <Words tab={tab} />,
  },
  postage: {
    row: `${NATURAL} gap-3`,
    tab: 'lab-postage-tab grid transition-colors',
    on: 'bg-atlas-paper text-atlas-deep',
    off: 'bg-atlas-raised text-atlas-muted hover:text-atlas-cream',
    draw: (tab) => (
      <span className='relative grid place-items-center px-4 py-2'>
        <span aria-hidden='true' className='absolute inset-1 border border-current opacity-40' />
        <Words tab={tab} />
      </span>
    ),
  },
};

/**
 * One of the design lab's more tab designs (17 Dec 2026, the user's wish: "design some more
 * options"), drawn with one of TAB_SAMPLE_SETS (`set`: Settings' two tabs or Life's One Shots'
 * three): a real row of tabs (a press or the arrow keys choose one), all one height, and under
 * them, straight on the panel, what the chosen one shows. Too wide for the card (a phone), the row
 * scrolls sideways. `design` is one of MORE_TAB_DESIGNS' ids.
 */
function MoreTabsSample({ design, set }) {
  const { name, tabs } = TAB_SAMPLE_SETS[set];
  const look = DESIGNS[design];
  const uid = useId();
  const rowRef = useRef(null);
  const [at, setAt] = useState(0);

  const onKeyDown = (e) => {
    const next = nextTabIndex(e.key, at, tabs.length);
    if (next === undefined) return;
    e.preventDefault();
    setAt(next);
    rowRef.current?.querySelectorAll('[role="tab"]')[next]?.focus();
  };

  return (
    <div className='grid gap-2' data-more-set={set}>
      <p className='text-xs font-semibold uppercase tracking-wide text-atlas-muted'>{name}</p>
      <div className='grid min-w-0'>
        {/* Room round the row for the keyboard's focus ring and a tilted stamp */}
        <div className='overflow-x-auto px-0.5 py-1.5'>
          <div ref={rowRef} role='tablist' aria-label={name} onKeyDown={onKeyDown} className={`relative grid grid-flow-col ${look.row}`} data-more-row=''>
            {look.behind ? look.behind(tabs.length) : null}
            {tabs.map((tab, i) => {
              const on = i === at;
              return (
                <button
                  key={tab.label}
                  id={`${uid}-tab-${i}`}
                  type='button'
                  role='tab'
                  aria-selected={on}
                  aria-controls={`${uid}-panel`}
                  tabIndex={on ? 0 : -1}
                  onClick={() => setAt(i)}
                  className={`relative ${look.tab} ${on ? look.on : look.off}`}
                  data-more-tab={on ? 'chosen' : ''}
                >
                  {look.draw(tab, on)}
                </button>
              );
            })}
          </div>
        </div>
      </div>
      <p id={`${uid}-panel`} role='tabpanel' aria-labelledby={`${uid}-tab-${at}`} className='text-sm' data-lab-showing=''>
        Here: what “{tabs[at].label}” shows.
      </p>
    </div>
  );
}

export default MoreTabsSample;
