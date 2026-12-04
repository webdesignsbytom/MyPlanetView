import React, { useCallback, useEffect, useState } from 'react';
// Api
import { createPlanGrant, endPlanGrant, getPlanGrants } from '@/api/plansApi';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import CheckboxInput from '@/components/ui/CheckboxInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
// Utils
import { GRANT_MONTHS, MAX_EXTRA_MAPS, PAID_PLAN_IDS, planOf } from '@/utils/constants/plans';
import { isForLife } from '@/utils/plans/promoCodes';
import { formatDay } from '@/utils/functions/dates';
import { plural } from '@/utils/functions/plural';

const PLAN_OPTIONS = PAID_PLAN_IDS.map((id) => ({ value: id, label: planOf(id).name }));
const SOURCE_WORDS = { STRIPE: 'paid', COMPLIMENTARY: 'complimentary', FREE: 'free' };
const REASON_MAX = 200;
// Memberships are mostly for creators, who get two years (the user's decision, 16 Nov 2026)
const CREATOR_MONTHS = '24';

const withExtraMaps = (count) => (count ? `, with ${plural(count, 'extra map')}` : '');

// Complimentary memberships for one account (docs/API.md, "Plans and billing"): the plan
// they have now, their memberships (newest first; a running one can be ended now), and a
// new one: a paid plan for whole months or for life, with extra maps on it besides their
// main map (3 Dec 2026, the user's wish: Business for life on one map for some, First Class
// on all three for others), and a reason (e.g. "Influencer, spring 2027").
function UserPlanDialog({ user, onClose }) {
  const [state, setState] = useState(null); // { grants, plan, source }
  const [plan, setPlan] = useState('PREMIUM');
  const [months, setMonths] = useState(CREATOR_MONTHS);
  const [forLife, setForLife] = useState(false);
  const [extraMaps, setExtraMaps] = useState('0');
  const [reason, setReason] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const [notice, setNotice] = useState(null);
  const name = user.name || user.email;

  const load = useCallback(async () => {
    try {
      setState(await getPlanGrants(user.id));
    } catch (err) {
      setError(err.friendlyMessage || 'Their memberships could not be loaded.');
    }
  }, [user.id]);

  useEffect(() => {
    load();
  }, [load]);

  const run = async (request, doneText) => {
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      await request();
      await load();
      setNotice(doneText);
    } catch (err) {
      setError(err.friendlyMessage || 'That didn’t work.');
    } finally {
      setBusy(false);
    }
  };

  const give = (e) => {
    e.preventDefault();
    const count = Number(months);
    if (!forLife && (!Number.isInteger(count) || count < GRANT_MONTHS.min || count > GRANT_MONTHS.max)) {
      setError(`Give a whole number of months from ${GRANT_MONTHS.min} to ${GRANT_MONTHS.max}.`);
      return;
    }
    const extra = extraMaps.trim() === '' ? NaN : Number(extraMaps);
    if (!Number.isInteger(extra) || extra < 0 || extra > MAX_EXTRA_MAPS) {
      setError(`Give a whole number of extra maps from 0 to ${MAX_EXTRA_MAPS}.`);
      return;
    }
    const length = forLife ? { forLife: true } : { months: count };
    const howLong = forLife ? 'for life' : `for ${plural(count, 'month')}`;
    run(
      () => createPlanGrant(user.id, { plan, ...length, extraMaps: extra, reason: reason.trim() }),
      `${name} has complimentary ${planOf(plan).name} ${howLong}${withExtraMaps(extra)}.`,
    );
    setReason('');
  };

  return (
    <Modal title={`Membership: ${name}`} onClose={onClose}>
      <InlineAlert>{error}</InlineAlert>
      {notice ? <InlineAlert tone='good'>{notice}</InlineAlert> : null}

      {!state && !error ? (
        <div className='grid place-items-center py-4' role='status'>
          <LoadingSpinner md />
          <span className='sr-only'>Loading their memberships…</span>
        </div>
      ) : null}

      {state ? (
        <>
          <p>
            Plan now: <strong>{planOf(state.plan).name}</strong> ({SOURCE_WORDS[state.source] || state.source})
          </p>
          <section className='grid gap-2' aria-labelledby='user-grants-heading'>
            <h3 id='user-grants-heading' className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
              Complimentary memberships
            </h3>
            {state.grants.length ? (
              <ul className='grid gap-2'>
                {state.grants.map((grant) => (
                  <li key={grant.id} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 border-2 border-dashed border-poster-brown/60 px-3 py-2 text-sm'>
                    <span className='grid min-w-0'>
                      <span className='font-semibold'>
                        {planOf(grant.plan).name}, {formatDay(grant.startsAt)} – {isForLife(grant.endsAt) ? 'for life' : formatDay(grant.endsAt)}
                        {withExtraMaps(grant.extraMaps)}
                        {grant.active ? ' (running)' : ''}
                      </span>
                      {grant.reason ? <span className='break-words opacity-80'>{grant.reason}</span> : null}
                    </span>
                    {grant.active ? (
                      <Button
                        small
                        danger
                        busy={busy}
                        ariaLabel={`End ${planOf(grant.plan).name} membership now`}
                        onClick={() => run(() => endPlanGrant(grant.id), 'Membership ended. Nothing of theirs is deleted.')}
                      >
                        End now
                      </Button>
                    ) : null}
                  </li>
                ))}
              </ul>
            ) : (
              <p className='text-sm opacity-80'>None yet.</p>
            )}
          </section>

          <form className='grid gap-3 border-t-2 border-dashed border-poster-brown/50 pt-4' onSubmit={give} noValidate>
            <h3 className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>Give a membership</h3>
            <div className='grid gap-3 sm:grid-cols-2'>
              <FormField id='grant-plan' label='Plan'>
                <PlainOptionSelect value={plan} onChange={(e) => setPlan(e.target.value)} options={PLAN_OPTIONS} />
              </FormField>
              <FormField
                id='grant-months'
                label={`Months (${GRANT_MONTHS.min} to ${GRANT_MONTHS.max})`}
                hint={`A creator with a promo code gets ${CREATOR_MONTHS}.`}
              >
                <TextInput
                  type='number'
                  inputMode='numeric'
                  min={GRANT_MONTHS.min}
                  max={GRANT_MONTHS.max}
                  step={1}
                  value={months}
                  disabled={forLife}
                  onChange={(e) => setMonths(e.target.value)}
                />
              </FormField>
              <CheckboxInput
                id='grant-for-life'
                wrapperClassName='sm:col-span-2'
                checked={forLife}
                onChange={(e) => setForLife(e.target.checked)}
                label='For life (no end date)'
              />
              <FormField
                id='grant-extra-maps'
                label='Extra maps'
                hint='Maps on the plan besides their main map. 0: the main map only, the other two free maps stay on Economy. 2: all three.'
              >
                <TextInput
                  type='number'
                  inputMode='numeric'
                  min={0}
                  max={MAX_EXTRA_MAPS}
                  step={1}
                  value={extraMaps}
                  onChange={(e) => setExtraMaps(e.target.value)}
                />
              </FormField>
            </div>
            <FormField id='grant-reason' label='Reason (only admins see it)' hint='For example: influencer, spring 2027.'>
              <TextInput value={reason} maxLength={REASON_MAX} onChange={(e) => setReason(e.target.value)} />
            </FormField>
            <div className='grid justify-end'>
              <Button type='submit' busy={busy}>
                Give membership
              </Button>
            </div>
          </form>
        </>
      ) : null}
    </Modal>
  );
}

export default UserPlanDialog;
