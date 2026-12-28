import React, { useState } from 'react';
// Constants
import { PRICING_PAGE_URL } from '@/utils/constants/routes';
// Components
import Button from '@/components/common/Button';
import AppLink from '@/components/common/AppLink';
import ConfirmModal from '@/components/modals/ConfirmModal';
import { ClassStamp } from '@/components/pricing/TicketParts';
// Styles
import '@/styles/stubTicket.css';
// Data
import { FARE_CLASSES, ticketFields } from '@/utils/data/pricingData';
// Utils
import { PAID_PLAN_IDS, formatPrice, planOf } from '@/utils/constants/plans';
import { INTERVAL_NAMES, billingCurrency, choicePrice, dealApplies, hasSubscription, intervalPriceText, perMonthPrice, planPrice, priceText, yearlyMonthText } from '@/utils/plans/billing';
import { DEAL_NAME, dealNoteText } from '@/utils/plans/dealOffers';
import { FOUNDING_PROMISE, foundingOffered, hasFoundingPrice, placesLeftText } from '@/utils/plans/foundingPlaces';
import { freeTimeWords, promoTrialText } from '@/utils/plans/promoCodes';
import { inviteOfferText, offerCovers, offerMonthlyPrice, yearlyInviteSaving } from '@/utils/plans/inviteOffer';
import { TRIAL_PROMISE, tryLabel } from '@/utils/plans/trials';
import { downgradeLimitLines, downgradeWhenText, economyFareWords, isDowngrade, planChangeText } from '@/utils/plans/downgrade';

// An offer's notice (a code's free days, the founding members' price, a special offer, the invite
// offer): a gold-edged box on the card, a star in its corner
const NOTICE =
  "relative rounded-lg border border-atlas-gold/70 bg-atlas-raised/60 py-3 pl-10 pr-4 text-sm before:absolute before:left-4 before:top-3 before:text-atlas-gold before:content-['★'_/_'']";

// A punched notch at each end of a ticket's perforation, showing the card's own colour
const NOTCH = 'stub-ticket-notch absolute -top-2 size-4 rounded-full';
// The ticket's printed labels: the account's spaced capitals, spaced less, so they keep to one
// line on a ticket half the card wide
const LABEL = 'whitespace-nowrap text-2xs uppercase tracking-wider text-atlas-gold-muted';
// The rows' labels and values a size smaller below 350px (24 Dec 2026, the user's wish: at 320
// "Photos per country" ran into its value), their own sizes as soon as the widest pair fits
// ("Photos kept as" beside Economy's "Print copies", from 345px); below 350 the labels' letters
// spaced a little less and the row's gap (ROW_GAP) 0.5rem, so that pair fits at 320 too
const ROW_LABEL = 'whitespace-nowrap text-[0.625rem] uppercase tracking-wide text-atlas-gold-muted min-[350px]:text-2xs min-[350px]:tracking-wider';
const ROW_VALUE = 'text-right text-xs font-semibold min-[350px]:text-sm';
const ROW_GAP = 'gap-2 min-[350px]:gap-3';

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
// HISTORY.md job 22, a free member's, sent by email): its price on every plan the same way, with
// what it is and its last day. Every price is in the account's currency (GET /billing's `currency`).
// A yearly price shows as its month with the year's total ("£4.00 a month, paid yearly (£47.99 a
// year)"; 19 Dec 2026, the user's wish: the yearly price first).
// Each plan the site's ticket (21 Dec 2026, the user's wish: "give this section for upgrading our
// ticket style"; a small card with a dashed line before, 20 Dec 2026): a slim ticket on the card
// (styles/stubTicket.css), "Boarding pass" and its fare class (Y, J, F) printed along its top, the
// plan's name in capitals with its fare under it and its class stamp beside them, what it keeps as
// a boarding pass's rows in a dashed box, then a stub behind a dashed perforation punched at both
// ends (the card's colour) with its buttons, "Admit one" and a barcode. Their stubs line up side by
// side, their tear lines level (subgrid). An offer is a notice with a gold edge and star.
// Economy (24 Dec 2026, the user's wish: "a card for both options of other tiers"): a paying
// member's last ticket, whatever the interval, unless the subscription already stops;
// `onEconomy()` takes them there (utils/plans/downgrade.js economyAtOnce: at once with extra maps
// paid for, else Stripe's page cancels it at the end of the time paid for). Every move to a lower
// plan asks first (ConfirmModal): when it happens, that nothing is deleted, and what the lower
// plan's limits mean for content already over them.
// The plan page straight after sign-up (25 Dec 2026, the user's wish) passes `onStayFree`: Economy
// is then a ticket of its own, first, as plain a choice as the others ("Carry on with Economy"),
// `listClassName` lays the three out and `checkoutNote` says where Checkout comes back to.
function PlanTicket({ plan, fare, children }) {
  const fareClass = FARE_CLASSES[plan.id];
  return (
    <li
      // Side by side, the two share their rows (subgrid), so their tear lines are level
      className='stub-ticket stub-ticket-slim relative grid min-w-0 grid-rows-[1fr_auto] overflow-hidden sm:row-span-2 sm:grid-rows-subgrid sm:gap-y-0'
      data-plan-choice={plan.id}
    >
      <div className='grid content-start gap-3 px-5 pb-4 pt-4'>
        <p aria-hidden='true' className={`grid grid-cols-[auto_auto] justify-between gap-3 ${LABEL}`} data-plan-ticket-label=''>
          <span>Boarding pass</span>
          <span>Fare class {fareClass}</span>
        </p>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3'>
          <div className='grid min-w-0 gap-1'>
            <span className='text-xl font-bold uppercase leading-tight tracking-wider text-atlas-title'>{plan.name}</span>
            <p className='text-sm leading-snug' data-plan-fare=''>
              {fare}
            </p>
          </div>
          <ClassStamp fareClass={fareClass} small />
        </div>
        {/* What it keeps, as a boarding pass's rows */}
        <dl
          className='grid rounded-lg border border-dashed border-atlas-gold-muted/70 bg-atlas-raised/60 px-3 [&>div+div]:border-t [&>div+div]:border-dashed [&>div+div]:border-atlas-gold-muted/50'
          data-plan-fields=''
        >
          {ticketFields(plan.id).map((field) => (
            <div key={field.label} className={`grid grid-cols-[minmax(0,1fr)_auto] items-baseline ${ROW_GAP} py-1.5`}>
              <dt className={ROW_LABEL}>{field.label}</dt>
              <dd className={ROW_VALUE}>{field.value}</dd>
            </div>
          ))}
        </dl>
      </div>
      {/* The ticket's stub, behind a dashed perforation punched at both ends: its buttons
          across it, then "Admit one" and a barcode */}
      <div className='stub-ticket-stub relative grid content-between gap-3 border-t-2 border-dashed px-5 pb-4 pt-4' data-plan-stub=''>
        <span aria-hidden='true' className={`${NOTCH} -left-2`} />
        <span aria-hidden='true' className={`${NOTCH} -right-2`} />
        <div className='grid gap-2'>{children}</div>
        <span aria-hidden='true' className='grid grid-cols-[auto_auto] items-center justify-between gap-3'>
          <span className={LABEL}>Admit one</span>
          <span data-barcode='' className='atlas-barcode h-7 w-16' />
        </span>
      </div>
    </li>
  );
}

const CHECKOUT_NOTE = 'You pay on Stripe’s secure checkout, then come back here.';

function PlanChoices({ billing, interval, busy, onChoose, onTry, onEconomy, onStayFree = null, listClassName = 'sm:grid-cols-2', checkoutNote = CHECKOUT_NOTE }) {
  // The lower plan being asked about before the move
  const [asking, setAsking] = useState(null);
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

  // Economy, for a paying member whose subscription isn't already stopping
  const economy = paying && current.id !== 'FREE' && !billing.cancelAtPeriodEnd;
  // Economy kept, on the plan page after sign-up
  const stayFree = Boolean(onStayFree) && !paying && current.id === 'FREE';
  // A move down always asks first; so does any change made at once on a subscription, a plan
  // or extra maps alone (28 Dec 2026, the user's wish). A Checkout asks on Stripe's page
  const choose = (planId) => (isDowngrade(current.id, planId) || hasSubscription(billing) ? setAsking(planId) : onChoose(planId));
  const asked = asking ? planOf(asking) : null;
  const askedDown = Boolean(asked) && isDowngrade(current.id, asked.id);
  const limitLines = askedDown ? downgradeLimitLines(current.id, asked.id) : [];
  // The confirm box's words: a move down's, else the change's at once
  const askedFor = !asked
    ? null
    : askedDown
      ? { header: `Change to ${asked.name}?`, message: downgradeWhenText(billing, asked.id), confirm: `Change to ${asked.name}`, keep: `Keep ${current.name}` }
      : asked.id === current.id
        ? {
            header: `Pay ${INTERVAL_NAMES[interval]} instead?`,
            message: planChangeText(billing, asked.id, interval, choicePrice(billing, asked.id, interval), currency),
            confirm: `Pay ${INTERVAL_NAMES[interval]}`,
            keep: `Keep paying ${INTERVAL_NAMES[billing.interval] ?? 'as now'}`,
          }
        : {
            header: `Upgrade to ${asked.name}?`,
            message: planChangeText(billing, asked.id, interval, choicePrice(billing, asked.id, interval), currency),
            confirm: `Upgrade to ${asked.name}`,
            keep: `Keep ${current.name}`,
          };

  if (!choices.length && !economy) {
    return <p className='text-sm'>You’re on our top plan, so there’s nothing to upgrade to.</p>;
  }

  // The invite offer (19 Nov 2026): half price for 3 months, likewise only for a Checkout
  const offer = !trial && !hasSubscription(billing) ? billing.inviteOffer : null;
  const founding = billing.founding?.applies ? billing.founding : null;
  const foundingMember = founding && hasFoundingPrice(founding);
  // A special offer (HISTORY.md job 22): its price on every paid plan, never with the founding one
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
      <ul className={`grid gap-4 ${listClassName}`}>
        {stayFree ? (
          <PlanTicket
            plan={planOf('FREE')}
            fare={
              <>
                <strong className='font-semibold'>Free</strong>, for as long as you like.
              </>
            }
          >
            <Button small busy={busy} onClick={onStayFree}>
              Carry on with Economy
            </Button>
          </PlanTicket>
        ) : null}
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
          const fare = (
            <>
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
                      <strong className='font-semibold'>{yearlyMonthText(price, currency)}</strong> ({priceText(price, 'YEAR', currency)}
                      <span className='sr-only'>, usually {money(usual)}</span>)
                    </>
                  ) : (
                    <>
                      <strong className='font-semibold'>{priceText(price, interval, currency)}</strong>
                      <span className='sr-only'> (usually {money(usual)})</span>
                    </>
                  )}
                  <span className='font-semibold text-atlas-gold'>{deal ? ', for as long as you keep it' : ', the founding members’ price'}</span>
                </span>
              ) : (
                <strong className='font-semibold'>{intervalPriceText(price, interval, currency)}</strong>
              )}
              .
            </>
          );
          return (
            <PlanTicket key={plan.id} plan={plan} fare={fare}>
              {tries.includes(plan.id) ? (
                <Button small busy={busy} disabled={!billing.paymentsEnabled} onClick={() => onTry(plan.id, interval)}>
                  {tryLabel(plan.id)}
                </Button>
              ) : null}
              <Button small quiet={tries.includes(plan.id)} busy={busy} disabled={!billing.paymentsEnabled} onClick={() => choose(plan.id)}>
                {label}
              </Button>
            </PlanTicket>
          );
        })}
        {economy ? (
          <PlanTicket
            plan={planOf('FREE')}
            fare={
              <>
                <strong className='font-semibold'>Free</strong>
                {economyFareWords(billing)}
              </>
            }
          >
            <Button small busy={busy} disabled={!billing.paymentsEnabled} onClick={() => setAsking('FREE')}>
              Change to Economy
            </Button>
          </PlanTicket>
        ) : null}
      </ul>
      {asked ? (
        <ConfirmModal
          portal
          header={askedFor.header}
          message={askedFor.message}
          confirmLabel={askedFor.confirm}
          cancelLabel={askedFor.keep}
          onClose={() => setAsking(null)}
          onConfirm={() => (asked.id === 'FREE' ? onEconomy() : onChoose(asked.id))}
        >
          {limitLines.length ? (
            <>
              <p>If you have more than {asked.name} allows:</p>
              <ul className='grid list-disc gap-1.5 pl-5' data-downgrade-limits=''>
                {limitLines.map((line) => (
                  <li key={line}>{line}</li>
                ))}
              </ul>
            </>
          ) : null}
        </ConfirmModal>
      ) : null}
      {tries.length ? <p className='text-xs opacity-80'>{TRIAL_PROMISE}</p> : null}
      <p className='text-xs opacity-80'>
        {paying ? 'A move up is charged today for the time left; a move down comes off your next payment.' : checkoutNote}{' '}
        <AppLink to={PRICING_PAGE_URL} label='Compare the plans' className='font-semibold underline' />
      </p>
    </div>
  );
}

export default PlanChoices;
