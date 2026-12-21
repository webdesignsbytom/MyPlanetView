import React, { useId } from 'react';
// Components
import SwitchInput from '@/components/ui/SwitchInput';
import InviteLink from '@/components/plans/InviteLink';
// Hooks
import useReferral from '@/hooks/useReferral';
// Utils
import { PAID_PLAN_IDS, planOf } from '@/utils/constants/plans';
import { FRIEND_TRIAL_DAYS, firstFreeWords } from '@/utils/plans/promoCodes';
import { SETTINGS_HEADING, SETTINGS_NOTE, SETTINGS_SUBHEADING } from '@/components/map/settings/settingsLook';

// "Business or First Class"
const PLAN_NAMES = PAID_PLAN_IDS.map((id) => planOf(id).name).join(' or ');

/**
 * Settings' free month from the owner (docs/API.md "Where sign-ups come from"; 10 Dec 2026,
 * job 3, the user's decision: on by default): someone signed out who opens a link to one of
 * the owner's maps or trips is offered their first month free through the owner's own invite
 * code, and the owner gets a month once they pay ("Give a month, get a month"). The map
 * setting `offerFreeMonth` is the owner's own, so it covers every map they own.
 * Then the owner's invite link itself, to give out wherever they like (21 Dec 2026, the user's
 * wish: "should we not have a sign up share link with a code or something users can just give
 * out?"): the same code and the same free month, whether or not the switch is on, and the
 * account page's "Invite a friend" shows the same link (components/plans/InviteLink, useReferral,
 * which the map's loading screen fetches for its owner).
 */
function FreeMonthSection({ checked, onChange }) {
  const noteId = useId();
  const inviteId = useId();
  const invite = useReferral();
  return (
    // On a wrapper, so a dashed rule above it (Settings' columns draw them) never runs through
    // the fieldset's legend, which sits on its top border
    <div data-free-month-section='' className='grid gap-4'>
      <fieldset data-free-month-settings className='grid gap-3'>
        {/* A legend sits outside the fieldset's grid: its bottom padding gives the gap */}
        <legend className={`pb-3 ${SETTINGS_HEADING}`}>A free month from you</legend>
        <p id={noteId} className={SETTINGS_NOTE}>
          When someone who isn’t signed in opens a link to one of your maps or trips, we invite them to make their own, with their{' '}
          {firstFreeWords(FRIEND_TRIAL_DAYS)} of {PLAN_NAMES} free from you. Once they pay, you get a month free too. It covers every map you own.
        </p>
        {/* Its words on the left, the switch on the right, as Settings' other switches (18 Dec 2026) */}
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 py-1'>
          <label htmlFor='setting-offerFreeMonth' className='cursor-pointer'>
            Offer people who see my map a free month from me
          </label>
          <SwitchInput
            id='setting-offerFreeMonth'
            name='offerFreeMonth'
            checked={checked}
            onChange={(e) => onChange(e.target.checked)}
            ariaDescribedBy={noteId}
          />
        </div>
      </fieldset>

      {/* The invite link to give out, under a thin dashed line as Settings' rows */}
      <section aria-labelledby={inviteId} data-free-month-invite='' className='grid gap-3 border-t border-dashed border-poster-brown/50 pt-4'>
        <div className='grid gap-1'>
          <h4 id={inviteId} className={SETTINGS_SUBHEADING}>
            Your invite link
          </h4>
          <p className={SETTINGS_NOTE}>
            Give it to anyone: whoever signs up with it gets the same free month, and you get a month once they pay.
          </p>
        </div>
        <InviteLink invite={invite} />
      </section>
    </div>
  );
}

export default FreeMonthSection;
