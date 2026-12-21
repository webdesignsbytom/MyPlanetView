import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaMedal } from 'react-icons/fa';
import { FiChevronRight } from 'react-icons/fi';
// Api
import { getMyVsGroups } from '@/api/vsApi';
// Constants
import { vsPath } from '@/utils/constants/routes';
// Utils
import { VS_LIMITS } from '@/utils/vs/vsRules';
// Components
import ListLoading from '@/components/common/ListLoading';
import StubTicket from '@/components/common/StubTicket';
import VsEmptyTicket from './VsEmptyTicket';

// Who's in it, who started it and the map that counts for you, as a boarding pass's fields: a small
// gold label over each value
function VsFields({ group }) {
  const fields = [
    { key: 'people', label: 'People', value: `${group.memberCount} of ${VS_LIMITS.members}` },
    { key: 'started', label: 'Started by', value: group.youStartedIt ? 'You' : 'A friend' },
    { key: 'map', label: 'Your map', value: group.hasMap ? 'Counting' : 'None counting' },
  ];
  return (
    <dl className='grid grid-cols-3 gap-x-6 gap-y-3 sm:grid-flow-col sm:auto-cols-max sm:grid-cols-none sm:gap-x-10'>
      {fields.map(({ key, label, value }) => (
        <div key={key} data-vs-field={key} className='grid content-start gap-0.5'>
          <dt className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{label}</dt>
          <dd className='text-sm font-semibold'>{value}</dd>
        </div>
      ))}
    </dl>
  );
}

/**
 * The comparisons you're in, newest joined first (26 Nov 2026). As the challenges list since 21 Dec
 * 2026 (the user's wish: "this page needs its containers updated as well to match the style"): the
 * heading on the page's ground, then each a ticket (common/StubTicket: its stub the medal stamped,
 * its number and a barcode), its title a link to its medal table that the whole ticket presses (a
 * shade lighter when pointed at), who's in it, who started it and your map as a boarding pass's
 * fields, then where it goes under a dashed line. The loading stamp while it loads, never a plain
 * spinner; in none, a blank ticket (VsEmptyTicket), whose button (`onStart`) goes to the start form.
 */
function VsListCard({ onStart = null }) {
  const [state, setState] = useState({ groups: null, error: null });

  useEffect(() => {
    let cancelled = false;
    getMyVsGroups()
      .then(({ groups }) => {
        if (!cancelled) setState({ groups: groups || [], error: null });
      })
      .catch((err) => {
        if (!cancelled) setState({ groups: [], error: err.friendlyMessage || 'Your comparisons couldn’t be loaded.' });
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const { groups, error } = state;
  return (
    <section aria-labelledby='your-vs-heading' data-vs-list='' className='grid content-start gap-4 text-ground-ink'>
      <h2 id='your-vs-heading' className='ground-inset text-3xl font-bold leading-tight text-ground-title sm:text-4xl'>
        Your comparisons
      </h2>
      {groups === null ? (
        <ListLoading icon={<FaMedal />} words='Loading your comparisons…' data-list-loading='vs' />
      ) : error ? (
        <p role='alert' className='atlas-card px-6 py-5 text-sm'>
          {error}
        </p>
      ) : groups.length === 0 ? (
        <VsEmptyTicket onStart={onStart} />
      ) : (
        <ul className='grid gap-4'>
          {groups.map((group, index) => (
            <StubTicket key={group.id} icon={FaMedal} number={index + 1} data-vs-group={group.id} className='stub-ticket-link'>
              <div className='grid gap-4'>
                <h3 className='break-words text-xl font-bold leading-tight sm:text-2xl'>
                  {/* The whole ticket opens it: the link's press area stretched over the ticket */}
                  <Link to={vsPath(group.id)} className='text-atlas-title underline-offset-4 after:absolute after:inset-0 after:rounded-[16px] hover:underline'>
                    {group.title}
                  </Link>
                </h3>
                <VsFields group={group} />
                <p aria-hidden='true' className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 border-t border-dashed border-atlas-gold-muted pt-3 text-xs font-bold uppercase tracking-xl text-atlas-gold'>
                  <span>Open the medal table</span>
                  <FiChevronRight className='size-5' />
                </p>
              </div>
            </StubTicket>
          ))}
        </ul>
      )}
    </section>
  );
}

export default VsListCard;
