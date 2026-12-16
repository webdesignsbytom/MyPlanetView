import React, { useState } from 'react';
// Icons
import { FaChevronDown, FaChevronRight, FaDownload, FaFilm, FaPlane, FaStamp } from 'react-icons/fa';
// Utils
import { SAMPLE_ACTIONS } from '@/utils/designLab/buttonOptions';
import { mapActionClass } from '@/utils/map/mapActionClass';

const ICONS = { download: FaDownload, slideshow: FaFilm, postcard: FaStamp, desk: FaPlane };

/**
 * The country ticket's row of buttons (Print or download, Make a slideshow, Send a postcard,
 * Travel Desk) in one of the design lab's designs (`design`, an id of ACTION_DESIGNS). They do
 * nothing here. Dev server only.
 */
function TicketActionSample({ design }) {
  const [open, setOpen] = useState(false);

  if (design === 'pills') {
    return (
      <div className='grid gap-2 lg:auto-cols-fr lg:grid-flow-col'>
        {SAMPLE_ACTIONS.map(({ key, label }) => {
          const Icon = ICONS[key];
          return (
            <button key={key} type='button' className={mapActionClass({ quiet: true })}>
              <Icon aria-hidden='true' />
              <span>{label}</span>
            </button>
          );
        })}
      </div>
    );
  }

  if (design === 'round') {
    return (
      <div className='grid grid-cols-4 items-start gap-2'>
        {SAMPLE_ACTIONS.map(({ key, label }) => {
          const Icon = ICONS[key];
          return (
            <button key={key} type='button' className='group grid justify-items-center gap-1.5 text-center text-xs font-semibold leading-tight'>
              <span className='btn-paper size-11 rounded-full [--btn-pad-x:0] [--btn-pad-y:0] [--btn-size:1.125rem]'>
                <Icon aria-hidden='true' />
              </span>
              <span className='text-atlas-cream group-hover:text-atlas-gold'>{label}</span>
            </button>
          );
        })}
      </div>
    );
  }

  if (design === 'tiles') {
    return (
      <div className='grid grid-cols-2 gap-2 sm:grid-cols-4'>
        {SAMPLE_ACTIONS.map(({ key, short }) => {
          const Icon = ICONS[key];
          return (
            <button
              key={key}
              type='button'
              className='grid justify-items-center gap-2 rounded-lg border border-atlas-gold-muted/60 bg-atlas-field/60 px-2 py-3 text-xs font-semibold text-atlas-cream transition hover:border-atlas-gold'
            >
              <Icon aria-hidden='true' className='text-xl text-atlas-gold' />
              {short}
            </button>
          );
        })}
      </div>
    );
  }

  if (design === 'strip') {
    // The gaps show the bar's own colour through: a thin line between each, in any layout
    return (
      <div className='grid grid-cols-2 gap-px overflow-hidden rounded-lg border border-atlas-gold-muted/50 bg-atlas-gold-muted/40 sm:grid-cols-4'>
        {SAMPLE_ACTIONS.map(({ key, short }) => {
          const Icon = ICONS[key];
          return (
            <button key={key} type='button' className='grid justify-items-center gap-1 bg-atlas-deep px-2 py-2.5 text-xs font-semibold text-atlas-cream transition hover:bg-atlas-field'>
              <Icon aria-hidden='true' className='text-base text-atlas-gold' />
              {short}
            </button>
          );
        })}
      </div>
    );
  }

  if (design === 'small') {
    return (
      <div className='grid grid-row-wrap gap-2'>
        {SAMPLE_ACTIONS.map(({ key, label }) => {
          const Icon = ICONS[key];
          return (
            <button
              key={key}
              type='button'
              className='grid grid-flow-col items-center gap-1.5 rounded-full border border-atlas-gold-muted/70 bg-atlas-field/40 px-3 py-1 text-xs font-semibold text-atlas-cream transition hover:border-atlas-gold'
            >
              <Icon aria-hidden='true' className='text-atlas-gold' />
              {label}
            </button>
          );
        })}
      </div>
    );
  }

  if (design === 'links') {
    return (
      <div className='grid grid-cols-2 gap-x-4 gap-y-2'>
        {SAMPLE_ACTIONS.map(({ key, label }) => {
          const Icon = ICONS[key];
          return (
            <button key={key} type='button' className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 text-start text-sm text-atlas-cream'>
              <Icon aria-hidden='true' className='text-atlas-gold' />
              <span className='underline decoration-atlas-gold-muted underline-offset-4 hover:decoration-atlas-gold'>{label}</span>
            </button>
          );
        })}
      </div>
    );
  }

  const rows = (
    <ul className='grid'>
      {SAMPLE_ACTIONS.map(({ key, label, line }) => {
        const Icon = ICONS[key];
        return (
          <li key={key} className='border-b border-atlas-gold-muted/30 last:border-b-0'>
            <button type='button' className='grid w-full grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 px-1 py-2 text-start hover:bg-atlas-field/40'>
              <span aria-hidden='true' className='grid size-8 place-items-center rounded-full bg-atlas-field text-atlas-gold'>
                <Icon />
              </span>
              <span className='grid'>
                <span className='text-sm font-semibold text-atlas-cream'>{label}</span>
                <span className='text-xs text-atlas-muted'>{line}</span>
              </span>
              <FaChevronRight aria-hidden='true' className='text-xs text-atlas-muted' />
            </button>
          </li>
        );
      })}
    </ul>
  );

  if (design === 'rows') return rows;

  // 'more'
  return (
    <div className='grid justify-items-start gap-2'>
      <button
        type='button'
        aria-expanded={open}
        onClick={() => setOpen((on) => !on)}
        className={`${mapActionClass({ quiet: true })} [--btn-size:0.9375rem]`}
      >
        <span>More for Vietnam</span>
        <FaChevronDown aria-hidden='true' className={`text-xs transition ${open ? 'rotate-180' : ''}`} />
      </button>
      {open ? <div className='w-full rounded-lg border border-atlas-gold-muted/50 px-2'>{rows}</div> : null}
    </div>
  );
}

export default TicketActionSample;
