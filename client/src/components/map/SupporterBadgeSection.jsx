import React, { useId } from 'react';
// Components
import SwitchInput from '@/components/ui/SwitchInput';
import SupporterBadge from '@/components/plans/SupporterBadge';
// Utils
import { supporterClass } from '@/utils/plans/supporterBadge';
import { SETTINGS_HEADING } from '@/components/map/settings/settingsLook';

/**
 * Settings' supporter badge (docs/API.md "The supporter badge"; 24 Nov 2026, the user's wish):
 * for the owner of a Business or First Class account, the badge as it looks and the switch for
 * it (the map setting `showSupporterBadge`, on unless turned off). It's theirs, so it's on
 * every map they own; the banner follows the switch at once. As the user drew it (18 Dec 2026):
 * "Travel class", the badge in the middle, then the switch's row, its words on the left. What
 * the badge does is the switch's description, for screen readers.
 */
function SupporterBadgeSection({ supporter, checked, onChange }) {
  const noteId = useId();
  // "Business Class", "First Class", as the badge says it
  const name = supporterClass(supporter);

  return (
    <fieldset data-supporter-settings className='grid gap-3'>
      {/* A legend sits outside the fieldset's grid: its bottom padding gives the gap */}
      <legend className={`pb-3 ${SETTINGS_HEADING}`}>Travel class</legend>
      <div className='grid justify-items-center'>
        <SupporterBadge supporter={supporter} asLink={false} />
      </div>
      <p id={noteId} className='sr-only'>
        Thank you for being a {name} member. Your badge is on the banner of every map you own, for everyone who opens them, people you
        share them with too.
      </p>
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 py-1'>
        <label htmlFor='setting-showSupporterBadge' className='cursor-pointer'>
          Show my {name} badge
        </label>
        <SwitchInput
          id='setting-showSupporterBadge'
          name='showSupporterBadge'
          checked={checked}
          onChange={(e) => onChange(e.target.checked)}
          ariaDescribedBy={noteId}
        />
      </div>
    </fieldset>
  );
}

export default SupporterBadgeSection;
