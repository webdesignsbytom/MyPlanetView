import React, { useId } from 'react';
// Components
import SwitchInput from '@/components/ui/SwitchInput';
// Utils
import { PAID_PLAN_IDS, planOf } from '@/utils/constants/plans';
import { FRIEND_TRIAL_DAYS, firstFreeWords } from '@/utils/plans/promoCodes';

// "Business or First Class"
const PLAN_NAMES = PAID_PLAN_IDS.map((id) => planOf(id).name).join(' or ');

/**
 * Settings' free month from the owner (docs/API.md "Where sign-ups come from"; 10 Dec 2026,
 * job 3, the user's decision: on by default): someone signed out who opens a link to one of
 * the owner's maps or trips is offered their first month free through the owner's own invite
 * code, and the owner gets a month once they pay ("Give a month, get a month"). The map
 * setting `offerFreeMonth` is the owner's own, so it covers every map they own.
 */
function FreeMonthSection({ checked, onChange }) {
  const noteId = useId();
  return (
    // A dashed rule above it, as the sections round it have (15 Dec 2026, the user's wish: a line
    // between all of Settings' sections), on a wrapper: a fieldset's legend sits on its top border
    <div data-free-month-section='' className='grid border-t-2 border-dashed border-poster-brown/50 pt-4'>
      <fieldset data-free-month-settings className='grid gap-3'>
        {/* A legend sits outside the fieldset's grid: its bottom padding gives the gap */}
        <legend className='pb-3 font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>A free month from you</legend>
        <p id={noteId} className='text-sm'>
          When someone who isn’t signed in opens a link to one of your maps or trips, we invite them to make their own, with their{' '}
          {firstFreeWords(FRIEND_TRIAL_DAYS)} of {PLAN_NAMES} free from you. Once they pay, you get a month free too. It covers every map you own.
        </p>
        <SwitchInput
          id='setting-offerFreeMonth'
          name='offerFreeMonth'
          label='Offer people who see my map a free month from me'
          checked={checked}
          onChange={(e) => onChange(e.target.checked)}
          ariaDescribedBy={noteId}
        />
      </fieldset>
    </div>
  );
}

export default FreeMonthSection;
