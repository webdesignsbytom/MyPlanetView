import React, { useState } from 'react';
// Components
import Button from '@/components/common/Button';
// Utils
import { badgeWords } from '@/utils/achievements/badges';
import { vsBadgeIcon } from '@/utils/vs/vsIcons';
import { plural } from '@/utils/functions/plural';

const SHOWN = 12;

/**
 * Badges compared (26 Nov 2026): the badges some of the people counted have and others don't,
 * each with who has it, the rarest first; the ones everyone has are counted, not listed. On a
 * ticket (21 Dec 2026, the user's wish: "now this page need style updates"), each badge with its
 * sticker's icon in a gold ring.
 */
function VsBadges({ members }) {
  const [all, setAll] = useState(false);
  const counted = members.filter((m) => m.counting);
  const holders = new Map();
  for (const member of counted) {
    for (const key of member.badges) {
      if (!holders.has(key)) holders.set(key, []);
      holders.get(key).push(member);
    }
  }
  const shared = [...holders.values()].filter((list) => list.length === counted.length).length;
  const some = [...holders.entries()]
    .filter(([, list]) => list.length < counted.length)
    .sort((a, b) => a[1].length - b[1].length || badgeWords(a[0]).name.localeCompare(badgeWords(b[0]).name));
  const shown = all ? some : some.slice(0, SHOWN);
  const who = (list) => list.map((m) => (m.isYou ? 'you' : m.name)).join(', ');

  return (
    <div className='stub-ticket grid gap-4 px-5 py-6 sm:px-8' data-vs-badges=''>
      <p className='text-sm leading-relaxed'>
        {counted.length < 2
          ? 'Once a friend joins, the badges one of you has and the other doesn’t show here.'
          : !some.length
            ? shared
              ? `You all have the same ${shared === 1 ? 'badge' : `${shared} badges`}.`
              : 'No badges yet.'
            : shared
              ? `${plural(shared, 'badge')} you all have. These are the ones only some of you have:`
              : 'No badge yet that you all have. These are the ones only some of you have:'}
      </p>
      {counted.length >= 2 && some.length ? (
        <ul className='grid gap-x-6 border-t border-dashed border-atlas-gold-muted text-sm sm:grid-cols-2 xl:grid-cols-3'>
          {shown.map(([key, list]) => {
            const Icon = vsBadgeIcon(key);
            return (
              <li key={key} className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 border-b border-dashed border-atlas-gold-muted/50 py-2.5' data-vs-badge={key}>
                <span aria-hidden='true' className='grid size-9 place-items-center rounded-full border border-atlas-gold-muted text-sm text-atlas-gold'>
                  <Icon />
                </span>
                <span className='grid'>
                  <span className='font-semibold'>{badgeWords(key).name}</span>
                  <span className='text-xs opacity-80'>Only {who(list)}</span>
                </span>
              </li>
            );
          })}
        </ul>
      ) : null}
      {!all && some.length > SHOWN ? (
        <Button small quiet className='justify-self-start' onClick={() => setAll(true)}>
          Show all {some.length}
        </Button>
      ) : null}
    </div>
  );
}

export default VsBadges;
