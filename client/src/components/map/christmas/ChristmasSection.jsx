import React, { useId } from 'react';
// Components
import CheckboxInput from '@/components/ui/CheckboxInput';
// Utils
import { christmasWrap } from '@/utils/map/seasonStyles';
import { SETTINGS_HEADING } from '@/components/map/settings/settingsLook';
import { formatDay } from '@/utils/functions/dates';

// "31 January" from the season's last day ("2027-01-31"), for Americans "January 31"
const dayWords = (day) => (day ? formatDay(day, { month: 'long', year: false }) : null);

/**
 * Settings' "Visited places", while the map is in its Christmas style (docs/API.md "Seasonal map
 * styles"; 3 Dec 2026, the user's wish), for the owner and co-owners, in place of the places
 * been to's look and the style's design: until when, that the map's own colours and finish are
 * kept and come back after, and the switch round (the places not been to wrapped in the paper
 * instead, the places been to left as snow). `onSwap(on)` saves it (useTravelMap
 * setChristmasSwapped, shown at once).
 */
function ChristmasSection({ map, onSwap = null }) {
  const uid = useId();
  const until = dayWords(map.seasonStyleUntil);
  return (
    <section aria-labelledby={`${uid}-heading`} className='grid gap-3' data-christmas-settings>
      <div className='grid gap-1'>
        <h3 id={`${uid}-heading`} className={SETTINGS_HEADING}>
          Christmas
        </h3>
        <p className='text-sm text-atlas-muted'>
          {until ? `Until ${until}, then` : 'After the season'} “{map.name}” goes back to its own style, with your colours and finish for
          the places you’ve been. Choose another style in Map style to end it sooner.
        </p>
      </div>
      {onSwap ? (
        <CheckboxInput
          id={`${uid}-swap`}
          name='christmasSwapped'
          checked={christmasWrap(map) === 'unvisited'}
          onChange={(e) => onSwap(e.target.checked)}
          label='Switch it round: wrap the places I haven’t been, and leave the ones I have in snow'
        />
      ) : null}
    </section>
  );
}

export default ChristmasSection;
