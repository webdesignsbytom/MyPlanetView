import React, { useId } from 'react';
// Components
import SwitchInput from '@/components/ui/SwitchInput';
import SupporterBadge from '@/components/plans/SupporterBadge';
// Utils
import { supporterClass } from '@/utils/plans/supporterBadge';

/**
 * Settings' supporter badge (docs/API.md "The supporter badge"; 24 Nov 2026, the user's wish):
 * for the owner of a Business or First Class account, the badge as it looks and the switch for
 * it (the map setting `showSupporterBadge`, on unless turned off). It's theirs, so it's on
 * every map they own; the banner follows the switch at once. A dashed rule under it, as the
 * design sections above it have (14 Dec 2026, the user's wish).
 */
function SupporterBadgeSection({ supporter, checked, onChange }) {
  const noteId = useId();
  // "Business Class", "First Class", as the badge says it
  const name = supporterClass(supporter);

  return (
    <fieldset data-supporter-settings className='grid gap-3 border-b-2 border-dashed border-poster-brown/50 pb-5'>
      {/* A legend sits outside the fieldset's grid: its bottom padding gives the gap */}
      {/* "Travel Class" (14 Dec 2026, the user's wish: "supporter" was wrong, they pay, and no "badge") */}
      <legend className='pb-3 font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>Travel Class</legend>
      <div className='grid justify-items-start'>
        <SupporterBadge supporter={supporter} asLink={false} />
      </div>
      <p id={noteId} className='text-sm'>
        Thank you for being a {name} member. Your badge is on the banner of every map you own, for everyone who opens them, people you
        share them with too.
      </p>
      <SwitchInput
        id='setting-showSupporterBadge'
        name='showSupporterBadge'
        label={`Show my ${name} badge`}
        checked={checked}
        onChange={(e) => onChange(e.target.checked)}
        ariaDescribedBy={noteId}
      />
    </fieldset>
  );
}

export default SupporterBadgeSection;
