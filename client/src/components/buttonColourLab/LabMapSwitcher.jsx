import React from 'react';
// Icons
import { FaCheck, FaPlus } from 'react-icons/fa';
// Components
import PaperStripHeader from '@/components/common/PaperStripHeader';
import WorldMapIcon from '@/components/map/WorldMapIcon';
// Styles
import '@/styles/mapTicket.css';

// Dev server only: a copy of the map page's "Your maps" panel (components/map/MapPanel.jsx,
// MapSwitcher.jsx and MapSwitcherItem.jsx, 21 Dec 2026), for the button colour lab. Two sample
// maps; nothing opens.

const MAPS = [
  { id: 'world', name: 'Maya’s world', details: '52 countries · 828 photos', current: true },
  { id: 'other', name: 'Weekends away', details: '0 countries · 0 photos', current: false },
];

const NOTHING = () => {};

function LabMapSwitcher() {
  return (
    <section aria-labelledby='lab-switcher-heading' className='atlas-card atlas-fields grid w-full max-w-[28.5rem] grid-rows-a1a overflow-hidden text-colour4'>
      <PaperStripHeader titleId='lab-switcher-heading' title='Your maps' onClose={NOTHING} closeLabel='Close Your maps' plainTitle />
      <div className='grid content-start gap-4 px-5 py-4'>
        <ul className='grid gap-3'>
          {MAPS.map((map) => (
            <li key={map.id}>
              <a
                href='#lab-switcher-heading'
                onClick={(e) => e.preventDefault()}
                aria-current={map.current ? 'page' : undefined}
                data-map-item={map.current ? 'open' : ''}
                className='map-ticket grid grid-cols-[auto_auto_minmax(0,1fr)_auto] items-center gap-x-4 py-3 pl-5 pr-4 phone:gap-x-3 phone:pl-4'
              >
                <WorldMapIcon className='w-[4.5rem] text-atlas-gold phone:w-14' />
                <span aria-hidden='true' className='w-px self-stretch bg-atlas-gold-muted/60' />
                <span className='grid gap-0.5'>
                  <span className='break-words text-lg font-bold leading-tight'>{map.name}</span>
                  <span className='text-sm text-atlas-cream/85'>{map.details}</span>
                </span>
                {map.current ? (
                  <span className='grid size-7 place-items-center rounded-full bg-atlas-gold text-atlas-deep shadow-lift-sm'>
                    <FaCheck aria-hidden='true' className='size-3.5' />
                    <span className='sr-only'>Open now</span>
                  </span>
                ) : (
                  <span />
                )}
              </a>
            </li>
          ))}
        </ul>
        <button type='button' className='btn-poster grid-flow-col items-center justify-center gap-2.5'>
          <FaPlus aria-hidden='true' className='size-4' />
          New map
        </button>
      </div>
      <span />
    </section>
  );
}

export default LabMapSwitcher;
