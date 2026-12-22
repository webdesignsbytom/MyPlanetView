import React from 'react';
// Components
import Medal from '@/components/common/Medal';
import VsMedal from './VsMedal';
// Utils
import { placeWords } from '@/utils/vs/vsWords';

const PODIUM = { 1: 'gold', 2: 'silver', 3: 'bronze' };
const HEAD = 'py-2 pr-2 text-2xs font-bold uppercase tracking-xl text-atlas-gold';

/**
 * The medal table (26 Nov 2026, the user's wish: "gold silver bronze ratings for top people"):
 * everyone by their place, most golds first, then silvers, then bronzes, with how many of each;
 * someone with no map counting last, with no place. "You" marks the viewer. Drawn on its ticket
 * (VsDetail; 21 Dec 2026, the user's wish: "now this page need style updates"): its heads in gold
 * spaced capitals, the first three's places with their medal, as a challenge's leaderboard has
 * them, your row in bold on a gold tint, a nought fainter than a medal won. Still a table, read
 * row by row.
 */
function VsMedalTable({ members }) {
  const rows = [...members].sort((a, b) => (a.place ?? 99) - (b.place ?? 99) || a.name.localeCompare(b.name));
  return (
    <table className='w-full border-collapse text-sm' data-vs-medal-table=''>
      <caption className='sr-only'>The medal table</caption>
      <thead>
        <tr className='border-b border-atlas-gold-muted text-left'>
          <th scope='col' className={`${HEAD} w-20 sm:w-24`}>
            Place
          </th>
          <th scope='col' className={HEAD}>
            Who
          </th>
          {['gold', 'silver', 'bronze'].map((medal) => (
            <th key={medal} scope='col' className='w-11 py-2 text-center sm:w-16'>
              <VsMedal medal={medal} className='h-7 w-7 sm:h-8 sm:w-8' />
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((member, i) => (
          <tr
            key={member.key ?? `${member.name}-${i}`}
            className={`border-b border-dashed border-atlas-gold-muted/60 last:border-b-0 ${member.isYou ? 'bg-atlas-gold/10 font-bold' : ''}`}
            data-vs-member={member.name}
            {...(member.isYou ? { 'data-you': '' } : {})}
          >
            <td className='py-3 pr-2'>
              <span className='grid grid-cols-[1.75rem_auto] items-center justify-start gap-2 ps-2' data-vs-place={member.place ?? ''}>
                {PODIUM[member.place] ? <Medal tier={PODIUM[member.place]} className='h-7 w-7' /> : <span aria-hidden='true' />}
                <span className='text-base font-bold'>{member.place ? placeWords(member.place) : '–'}</span>
              </span>
            </td>
            <td className='break-words py-3 pr-2'>
              <span className='font-semibold'>
                {member.name}
                {member.isYou ? ' (you)' : ''}
              </span>
              {member.counting ? null : <span className='block text-xs font-normal opacity-80'>No map counting</span>}
            </td>
            {['gold', 'silver', 'bronze'].map((medal) => (
              <td key={medal} className={`py-3 text-center text-lg font-bold tabular-nums ${member[medal] ? '' : 'opacity-40'}`}>
                {member[medal]}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export default VsMedalTable;
