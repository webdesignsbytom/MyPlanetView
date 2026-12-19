import React from 'react';
// Constants
import { PRICING_PAGE_URL } from '@/utils/constants/routes';
// Components
import Button from '@/components/common/Button';
import AppLink from '@/components/common/AppLink';
import { ClassStamp } from '@/components/pricing/TicketParts';
// Data
import { FARE_CLASSES } from '@/utils/data/pricingData';
// Utils
import { PAID_PLAN_IDS, formatPrice, planOf } from '@/utils/constants/plans';
import { INTERVAL_NAMES, billingCurrency, choicePrice, dealApplies, hasSubscription, intervalPriceText, perMonthPrice, planPrice, priceText, yearlyMonthText } from '@/utils/plans/billing';
import { DEAL_NAME, dealNoteText } from '@/utils/plans/dealOffers';
import { FOUNDING_PROMISE, foundingOffered, hasFoundingPrice, placesLeftText } from '@/utils/plans/foundingPlaces';
import { freeTimeWords, promoTrialText } from '@/utils/plans/promoCodes';
import { inviteOfferText, offerCovers, offerMonthlyPrice, yearlyInviteSaving } from '@/utils/plans/inviteOffer';
import { TRIAL_PROMISE, tryLabel } from '@/utils/plans/trials';

// An offer's notice (a code's free days, the founding members' price, a special offer, the invite
// offer): a gold-edged box on the card, a star in its corner
const NOTICE =
  "relative rounded-lg border border-atlas-gold/70 bg-atlas-raised/60 py-3 pl-10 pr-4 text-sm before:absolute before:left-4 before:top-3 before:text-atlas-gold before:content-['★'_/_'']";

// The plans the account can move to, on the `interval` chosen above. With a subscription
// the plan line changes in place (change-plan, prorated by Stripe; the same plan on the
// other interval too); without one, each plan is a Stripe Checkout, whose first days are
// free when the account signed up with a promo code (`billing.promoTrial`: a creator's 60, a
// member's 30). Stopping is in Stripe's billing page. `onChoose(planId)` runs the change.
// Free trials (docs/API.md "Free trials"; 7 Dec 2026): each plan the account may try
// (`billing.trials`) has "Try … free", `onTry(planId, interval)`: 30 days with a card, then the
// plan at `interval` unless cancelled. A trial running is the subscription's own plan, so its
// choices are a paying member's. A code's free days take the trial's place (9 Dec 2026: a
// creator's are longer, and its Checkout uses the trial up), so with one there's no "Try".
// The founding members' price (docs/API.md "Founding members' price"): while GET /billing's
// `founding.applies`, every plan is at it (the usual one struck through): a founding member's on
// any plan, anyone else's while places are left (with how many). A special offer (`billing.deal`,
// JOBS.md job 22, a free member's, sent by email): its price on every plan the same way, with
// what it is and its last day. Every price is in the account's currency (GET /billing's `currency`).
// A yearly price shows as its month with the year's total ("£4.00 a month, paid yearly (£47.99 a
// year)"; 19 Dec 2026, the user's wish: the yearly price first).
// Drawn as the Pricing page's tickets (20 Dec 2026, the account page in the site's style): each
// plan a small ticket with its fare class's stamp (Y, J, F) and its buttons on a stub under a
// dashed tear line; an offer a notice with a gold edge and star.
function PlanChoices({ billing, interval, busy, onChoose, onTry }) {
  const current = planOf(billing.plan);
  const currency = billingCurrency(billing);
  const money = (amount) => formatPrice(amount, currency);
  // A subscription's own plan is only known when it's the one in force
  const paying = hasSubscription(billing) && billing.source === 'STRIPE';
  // A promo code's free days: only for a Checkout (no subscription yet)
  const trial = !paying && !hasSubscription(billing) ? billing.promoTrial : null;
  const tries = onTry && !trial ? billing.trials || [] : [];

  const choices = PAID_PLAN_IDS.map(planOf).filter((plan) =>
    paying ? plan.id !== current.id || interval !== billing.interval : plan.rank > current.rank,
  );

  if (!choices.length) {
    return <p className='text-sm'>You’re on our top plan, so there’s nothing to upgrade to.</p>;
  }

  // The invite offer (19 Nov 2026): half price for 3 months, likewise only for a Checkout
  const offer = !trial && !hasSubscription(billing) ? billing.inviteOffer : null;
  const founding = billing.founding?.applies ? billing.founding : null;
  const foundingMember = founding && hasFoundingPrice(founding);
  // A special offer (JOBS.md job 22): its price on every paid plan, never with the founding one
  const deal = dealApplies(billing) ? billing.deal : null;

  return (
    <div className='grid gap-3'>
      {trial ? (
        <p className={NOTICE} data-testid='promo-trial'>
          {promoTrialText(trial)}
        </p>
      ) : null}
      {foundingMember ? (
        <p className={NOTICE} data-founding-offer='member'>
          As a founding member, you keep the founding members’ price on any plan for as long as you keep paying.
        </p>
      ) : founding && foundingOffered(founding) ? (
        <p className={NOTICE} data-founding-offer={founding.left}>
          <strong>Founding members’ price: {placesLeftText(founding)}.</strong> {FOUNDING_PROMISE}
        </p>
      ) : deal ? (
        <p className={NOTICE} data-deal-offer={deal.percentOff}>
          <strong>{DEAL_NAME}:</strong> {dealNoteText(deal)}
        </p>
      ) : null}
      {offer ? (
        <p className={NOTICE} data-testid='invite-offer'>
          {inviteOfferText(offer, currency)}
        </p>
      ) : null}
      <ul className='grid gap-2 sm:grid-cols-2'>
        {choices.map((plan) => {
          const price = choicePrice(billing, plan.id, interval);
          const usual = planPrice(billing, plan.id, interval);
          const label =
            plan.id === current.id
              ? `Pay ${INTERVAL_NAMES[interval]} instead`
              : trial
                ? `Start ${freeTimeWords(trial.days)} of ${plan.name}`
                : plan.rank > current.rank
                  ? `Upgrade to ${plan.name}`
                  : `Change to ${plan.name}`;
          return (
            <li
              key={plan.id}
              className='grid content-between gap-3 rounded-xl border border-atlas-gold-muted bg-atlas-raised/60 px-4 pb-4 pt-3 shadow-[0_6px_16px_color-mix(in_srgb,var(--atlas-shadow)_35%,transparent)]'
              data-plan-choice={plan.id}
            >
              <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3'>
                <span className='grid gap-1'>
                  <span className='text-lg font-bold uppercase leading-tight tracking-wider text-atlas-title'>{plan.name}</span>
                  <span className='text-sm'>
                    {trial ? `Free for ${trial.days} days, then ` : ''}
                    {offerCovers(offer, plan.id)
                      ? interval === 'YEAR'
                        ? `${money(price - yearlyInviteSaving(plan.id, currency))} for your first year, then `
                        : `${money(offerMonthlyPrice(plan.id, price))} a month for 3 months, then `
                      : ''}
                    {price < usual ? (
                      <span data-founding-price={deal ? undefined : plan.id} data-deal-price={deal ? plan.id : undefined}>
                        <s className='opacity-70' aria-hidden='true'>
                          {interval === 'YEAR' ? perMonthPrice(usual, currency) : money(usual)}
                        </s>{' '}
                        {interval === 'YEAR' ? (
                          <>
                            {yearlyMonthText(price, currency)} ({priceText(price, 'YEAR', currency)}
                            <span className='sr-only'>, usually {money(usual)}</span>)
                          </>
                        ) : (
                          <>
                            {priceText(price, interval, currency)}
                            <span className='sr-only'> (usually {money(usual)})</span>
                          </>
                        )}
                        {deal ? ', for as long as you keep it' : ', the founding members’ price'}
                      </span>
                    ) : (
                      intervalPriceText(price, interval, currency)
                    )}
                    .{' '}
                    {plan.limits.photosPerCountry.toLocaleString('en-GB')} photos of each country, originals kept
                    {plan.limits.videos ? ', videos' : ''}.
                  </span>
                </span>
                <ClassStamp fareClass={FARE_CLASSES[plan.id]} small />
              </span>
              {/* The ticket's stub: its buttons under a dashed tear line */}
              <span className='grid gap-2 border-t border-dashed border-atlas-gold-muted pt-3'>
                {tries.includes(plan.id) ? (
                  <Button small busy={busy} disabled={!billing.paymentsEnabled} onClick={() => onTry(plan.id, interval)}>
                    {tryLabel(plan.id)}
                  </Button>
                ) : null}
                <Button small quiet={tries.includes(plan.id)} busy={busy} disabled={!billing.paymentsEnabled} onClick={() => onChoose(plan.id)}>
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
