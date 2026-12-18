import React from 'react';
import { Link } from 'react-router-dom';
import { FaCheck } from 'react-icons/fa';
// Constants
import { mapPath } from '@/utils/constants/routes';
// Components
import WorldMapIcon from './WorldMapIcon';
// Utils
import { ROLE_LABELS } from '@/utils/sharing/shareRoles';
import { plural } from '@/utils/functions/plural';
// Styles
import '@/styles/mapTicket.css';

// One map in the switcher: its name, whose it is (if not yours), and what's on it. Each map is a
// ticket (19 Dec 2026, the user's design): corners bitten out and a fine gold edge
// (styles/mapTicket.css), a gold world map, a thin line, then the name in bold over the
// details. The open map is burgundy in a gold edge with a gold tick, "Open now" to screen
// readers (14 Dec 2026, the user's report: an edge alone didn't show which was open); the
// others are navy, their edge turning gold when pointed at.
function MapSwitcherItem({ map, current, onPick }) {
  const details = [
    map.role === 'OWNER' ? null : `${ROLE_LABELS[map.role]}${map.ownerName ? `, ${map.ownerName}’s map` : ''}`,
    plural(map.counts?.countries ?? 0, 'country', 'countries'),
    plural(map.counts?.photos ?? 0, 'photo'),
  ].filter(Boolean);

  return (
    <li>
      <Link
        to={mapPath(map.id)}
        onClick={onPick}
        aria-current={current ? 'page' : undefined}
        data-map-item={current ? 'open' : ''}
        className='map-ticket grid grid-cols-[auto_auto_minmax(0,1fr)_auto] items-center gap-x-4 py-3 pl-5 pr-4 phone:gap-x-3 phone:pl-4'
      >
        <WorldMapIcon className='w-[4.5rem] text-atlas-gold phone:w-14' />
        <span aria-hidden='true' className='w-px self-stretch bg-atlas-gold-muted/60' data-ticket-divider='' />
        <span className='grid gap-0.5'>
          <span className='break-words text-lg font-bold leading-tight'>{map.name}</span>
          <span className='text-sm text-atlas-cream/85'>{details.join(' · ')}</span>
        </span>
        {current ? (
          <span data-open-now='' className='grid size-7 place-items-center rounded-full bg-atlas-gold text-atlas-deep shadow-lift-sm'>
            <FaCheck aria-hidden='true' className='size-3.5' />
            <span className='sr-only'>Open now</span>
          </span>
        ) : (
          <span />
        )}
      </Link>
    </li>
  );
}

export default MapSwitcherItem;
