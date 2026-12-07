import React from 'react';
// Constants
import { PRICING_PAGE_URL } from '@/utils/constants/routes';
// Components
import Button from '@/components/common/Button';
import AppLink from '@/components/common/AppLink';
// Utils
import { PAID_PLAN_IDS, planOf } from '@/utils/constants/plans';
import { INTERVAL_NAMES, hasSubscription, planPrice, priceText } from '@/utils/plans/billing';
import { promoTrialText } from '@/utils/plans/promoCodes';
import { inviteOfferText, offerCovers, offerMonthlyPrice, yearlyInviteSaving } from '@/utils/plans/inviteOffer';
import { formatPence } from '@/utils/constants/plans';
import { TRIAL_PROMISE, keepLabel, tryLabel } from '@/utils/plans/trials';

// The plans the account can move to, on the `interval` chosen above. With a subscription
// the plan line changes in place (change-plan, prorated by Stripe; the same plan on the
// other interval too); without one, each plan is a Stripe Checkout, whose first month is
// free when the account signed up with a promo code (`billing.promoTrial`). Stopping is in
// Stripe's billing page. `onChoose(planId)` runs the change.
// Free trials (docs/API.md "Free trials"; 7 Dec 2026): each plan the account may try
// (`billing.trials`) has "Try … free", `onTry(planId)`, which needs no payments set up. While a
// trial runs, its plan isn't the account's own: the choices start from the plan it has apart
// from its trials (`basePlan`), and the trial's plan says "Keep First Class".
function PlanChoices({ billing, interval, busy, onChoose, onTry }) {
  const current = planOf(billing.basePlan ?? billing.plan);
  // A subscription's own plan is only known when it's the one in force (apart from a trial)
  const paying = hasSubscription(billing) && (billing.baseSource ?? billing.source) === 'STRIPE';
  const trialPlan = billing.trial?.plan ?? null;
  const tries = onTry ? billing.trials || [] : [];

  const choices = PAID_PLAN_IDS.map(planOf).filter((plan) =>
    paying ? plan.id !== current.id || interval !== billing.interval : plan.rank > current.rank,
  );

  if (!choices.length) {
    return <p className='text-sm'>You’re on our top plan, so there’s nothing to upgrade to.</p>;
  }

  // A promo code's free month: only for a Checkout (no subscription yet)
  const trial = !paying && !hasSubscription(billing) ? billing.promoTrial : null;
  // The invite offer (19 Nov 2026): half price for 3 months, likewise only for a Checkout
  const offer = !trial && !hasSubscription(billing) ? billing.inviteOffer : null;

  return (
    <div className='grid gap-3'>
      {trial ? (
        <p className='border-2 border-dashed border-status-good bg-paper-cream p-3 text-sm' data-testid='promo-trial'>
          {promoTrialText(trial)}
        </p>
      ) : null}
      {offer ? (
        <p className='border-2 border-dashed border-status-good bg-paper-cream p-3 text-sm' data-testid='invite-offer'>
          {inviteOfferText(offer)}
        </p>
      ) : null}
      <ul className='grid gap-2 sm:grid-cols-2'>
        {choices.map((plan) => {
          const label =
            plan.id === current.id
              ? `Pay ${INTERVAL_NAMES[interval]} instead`
              : plan.id === trialPlan
                ? keepLabel(plan.id)
                : trial
                ? `Start a free month of ${plan.name}`
                : plan.rank > current.rank
                  ? `Upgrade to ${plan.name}`
                  : `Change to ${plan.name}`;
          return (
            <li key={plan.id} className='grid content-between gap-2 border-2 border-dashed border-poster-brown/60 p-3'>
              <span className='grid gap-1'>
                <span className='font-travel text-lg uppercase leading-tight tracking-wide'>{plan.name}</span>
                <span className='text-sm'>
                  {trial ? `Free for ${trial.days} days, then ` : ''}
                  {offerCovers(offer, plan.id)
                    ? interval === 'YEAR'
                      ? `${formatPence(planPrice(billing, plan.id, 'YEAR') - yearlyInviteSaving(plan.id))} for your first year, then `
                      : `${formatPence(offerMonthlyPrice(plan.id))} a month for 3 months, then `
                    : ''}
                  {priceText(planPrice(billing, plan.id, interval), interval)}.{' '}
                  {plan.limits.photosPerCountry.toLocaleString('en-GB')} photos of each country, originals kept
                  {plan.limits.videos ? ', videos' : ''}.
                </span>
              </span>
              <span className='grid gap-2'>
                {tries.includes(plan.id) ? (
                  <Button busy={busy} onClick={() => onTry(plan.id)}>
                    {tryLabel(plan.id)}
                  </Button>
                ) : null}
                <Button quiet={tries.includes(plan.id)} busy={busy} disabled={!billing.paymentsEnabled} onClick={() => onChoose(plan.id)}>
                  {label}
                </Button>
              </span>
            </li>
          );
        })}
      </ul>
      {tries.length ? <p className='text-xs opacity-80'>{TRIAL_PROMISE}</p> : null}
      <p className='text-xs opacity-80'>
        {paying
          ? 'Stripe adjusts your next payment for the time left on this one.'
          : 'You pay on Stripe’s secure checkout, then come back here.'}{' '}
        <AppLink to={PRICING_PAGE_URL} label='Compare the plans' className='font-semibold underline' />
      </p>
    </div>
  );
}

export default PlanChoices;
