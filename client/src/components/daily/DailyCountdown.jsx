import React from 'react';
// Hooks
import { useTimeToNextDaily } from '@/hooks/useDailyNumber';
// Utils
import { countdownClock, countdownWords } from '@/utils/daily/dailyWords';

/**
 * The time to the next landmark, ticking each second (UTC midnight), between two gold lines
 * (19 Dec 2026, the user's drawing). Nothing in the first render, which has no clock.
 */
function DailyCountdown() {
  const ms = useTimeToNextDaily();
  if (ms === null) return null;
  return (
    <div className='grid grid-cols-[minmax(1rem,1fr)_auto_minmax(1rem,1fr)] items-center gap-3'>
      <span aria-hidden='true' className='h-px bg-atlas-gold-muted' />
      <p className='text-center text-sm' data-daily-countdown=''>
        Next landmark in <span aria-hidden='true' className='font-mono font-semibold tabular-nums'>{countdownClock(ms)}</span>
        <span className='sr-only'>{countdownWords(ms)}</span>
      </p>
      <span aria-hidden='true' className='h-px bg-atlas-gold-muted' />
    </div>
  );
}

export default DailyCountdown;
