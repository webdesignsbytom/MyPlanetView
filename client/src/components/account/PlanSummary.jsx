import React from 'react';
// Utils
import { formatDay } from '@/utils/functions/dates';
import { planOf } from '@/utils/constants/plans';
import { isForLife } from '@/utils/plans/promoCodes';
import { INTERVAL_NAMES, billingCurrency, currentPrice, hasSubscription, priceText } from '@/utils/plans/billing';
import { foundingMemberText } from '@/utils/plans/foundingPlaces';
import { dealKeptText } from '@/utils/plans/dealOffers';
import { daysLeftWords } from '@/utils/plans/trials';
// Components
import PlanStamp from '@/components/plans/PlanStamp';
import { AccountFacts, PART_NOTE } from './accountParts';

const number = (n) => Number(n).toLocaleString('en-GB');
const gigabytes = (bytes) => `${Math.round(bytes / 1000 ** 3)} GB`;

// What the account's plan is, where it comes from (a subscription, a complimentary
// membership or nothing: Economy), when it renews or ends, and what it keeps. Drawn (20 Dec 2026,
// the account page in the site's style) as the plan's gold postmark beside its class and
// membership as a boarding pass's fields, the rest in lines under them
// "until 5 Dec 2027", or "for life" (a promo code of your own: utils/plans/promoCodes.js)
const grantEnd = (grant) => (isForLife(grant.endsAt) ? 'for life' : `until ${formatDay(grant.endsAt)}`);

function PlanSummary({ billing }) {
  const plan = planOf(billing.plan);
  const grantPlan = billing.grant ? planOf(billing.grant.plan) : null;
  const subscribed = hasSubscription(billing);

  // A free trial (docs/API.md "Free trials"): a subscription in Stripe's trial, a card taken,
  // its first payment when it ends unless cancelled (a promo code's free month is one too)
  const trial = billing.trial || null;
  const source = trial
    ? `Free trial: ${daysLeftWords(trial.daysLeft)}, until ${formatDay(trial.endsAt)}`
    : billing.source === 'COMPLIMENTARY' && billing.grant
      ? `Complimentary ${grantPlan.name} ${grantEnd(billing.grant)}`
      : billing.source === 'STRIPE'
        ? `Paid ${INTERVAL_NAMES[billing.interval] || ''}, ${priceText(currentPrice(billing), billing.interval || 'MONTH', billingCurrency(billing))}`
        : 'Free';

  // In a trial, the period ends when the first payment is due
  const trialing = billing.status === 'trialing';
  const firstPayment = priceText(currentPrice(billing), billing.interval || 'MONTH', billingCurrency(billing));
  // The founding members' price (docs/API.md "Founding members' price"): a member's, kept while
  // the subscription lives, or a trial's, which ends in it
  const founding = billing.founding?.standing === 'MEMBER' && subscribed ? 'MEMBER' : trial?.founding ? 'TRIAL' : null;
  const foundingLine =
    founding === 'MEMBER'
      ? `${foundingMemberText(billing.founding)}. You keep your price for as long as you keep paying.`
      : 'Founding member: your first payment is at the founding members’ price, and you keep it for as long as you keep paying.';
  // A special offer this subscription took (HISTORY.md job 22): kept for as long as it lives
  const dealKept = !founding && subscribed && billing.dealKept ? billing.dealKept : null;
  // Paused on Stripe's billing page: nothing charged, so the plan isn't in force (the server's
  // `paused`, 28 Dec 2026) and nothing renews until it's resumed. A failed payment says so instead
  // of a renewal day (28 Dec 2026: "Renews on" under "didn't go through" read oddly)
  const paused = billing.status === 'paused';
  const renewal = !subscribed || paused || billing.status === 'past_due'
    ? null
    : billing.cancelAtPeriodEnd
      ? trialing
        ? `Cancelled in your free trial: it stops on ${formatDay(billing.renewsAt)}, nothing is charged and nothing is deleted.`
        : `Cancelled: it stops on ${formatDay(billing.renewsAt)}, and nothing is deleted.`
      : billing.renewsAt
        ? trialing
          ? `Free until ${formatDay(billing.renewsAt)}. Your first payment, ${firstPayment}, is then, unless you cancel before.`
          : `Renews on ${formatDay(billing.renewsAt)}.`
        : null;

  const limits = [
    `${number(plan.limits.photosPerCountry)} photos of each country on each map`,
    plan.limits.keepsOriginals ? 'your full-size originals' : 'a print-quality copy of each photo (good up to A4)',
    plan.limits.storageCapBytes ? `up to ${gigabytes(plan.limits.storageCapBytes)} of photos on each map` : null,
  ].filter(Boolean);
  const keeps = limits.length > 1 ? `${limits.slice(0, -1).join(', ')} and ${limits[limits.length - 1]}` : limits[0];

  return (
    <div className='grid items-center gap-5 sm:grid-cols-[minmax(0,13rem)_minmax(0,1fr)] sm:gap-8' data-plan-summary-card=''>
      {/* The plan as the gold postmark Settings heads its Plan part with */}
      <div className='mx-auto grid w-full max-w-[15rem]'>
        <PlanStamp planId={plan.id} />
      </div>
      <div className='grid min-w-0 gap-3'>
        <AccountFacts
          facts={[
            { key: 'class', term: 'Travel class', value: plan.name },
            { key: 'membership', term: 'Membership', value: source, valueProps: { 'data-trial': trial ? trial.plan : undefined } },
          ]}
        />
        {founding ? (
          <p className='text-sm font-semibold text-atlas-gold' data-founding-member={founding}>
            {foundingLine}
          </p>
        ) : null}
        {dealKept ? (
          <p className='text-sm font-semibold text-atlas-gold' data-deal-kept={dealKept.percentOff}>
            {dealKeptText(dealKept)}
          </p>
        ) : null}
        {renewal ? <p className='text-sm'>{renewal}</p> : null}
        {billing.status === 'past_due' ? (
          <p className='text-sm text-status-critical'>
            Your last payment didn’t go through. Stripe will try again; check your card under Manage billing.
          </p>
        ) : null}
        {paused ? (
          <p className='text-sm text-status-critical' data-plan-paused=''>
            Your plan is paused, so nothing is charged and you’re on Economy. Resume it under Manage billing to have it back.
          </p>
        ) : null}
        {/* A membership running beside a subscription that wins, or the other way round */}
        {billing.source !== 'COMPLIMENTARY' && billing.grant && !trial ? (
          <p className='text-sm'>
            You also have complimentary {grantPlan.name} {grantEnd(billing.grant)}.
          </p>
        ) : null}
        {billing.source === 'COMPLIMENTARY' && subscribed ? (
          <p className='text-sm'>
            Your subscription carries on beside it{billing.renewsAt ? `, and renews on ${formatDay(billing.renewsAt)}` : ''}.
          </p>
        ) : null}
        <p className={PART_NOTE}>Your plan keeps {keeps}.</p>
      </div>
    </div>
  );
}

export default PlanSummary;
