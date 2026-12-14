import React from 'react';
import { Link } from 'react-router-dom';
import { FaCheck } from 'react-icons/fa';
// Constants
import { mapPath } from '@/utils/constants/routes';
// Utils
import { ROLE_LABELS } from '@/utils/sharing/shareRoles';
import { plural } from '@/utils/functions/plural';

// One map in the switcher: its name, whose it is (if not yours), and what's on it. The
// open map is filled gold with an "Open now" tag (14 Dec 2026, the user's report: a solid
// edge against the others' dashed one didn't show which was open); the others have a
// thin edge that turns gold when pointed at.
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
        className={`grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 rounded-md border px-3 py-2 transition ${
          current
            ? 'border-atlas-gold bg-atlas-gold text-atlas-deep shadow-lift-sm'
            : 'border-atlas-gold-muted/60 hover:border-atlas-gold hover:bg-atlas-raised'
        }`}
      >
        <span className='grid gap-0.5'>
          <span className='font-travel text-lg uppercase leading-tight tracking-wide'>{map.name}</span>
          <span className='text-xs opacity-80'>{details.join(' · ')}</span>
        </span>
        {current ? (
          <span
            data-open-now=''
            className='grid grid-cols-[auto_auto] items-center gap-1 whitespace-nowrap rounded-full bg-atlas-deep px-2 py-0.5 text-xs font-semibold text-atlas-gold-bright'
          >
            <FaCheck aria-hidden='true' className='size-2.5' />
            Open now
          </span>
        ) : null}
      </Link>
    </li>
  );
}

export default MapSwitcherItem;
