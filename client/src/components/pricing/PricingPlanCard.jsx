import React from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Constants
import { ACCOUNT_PAGE_URL } from '@/utils/constants/routes';
import { DEFAULT_CURRENCY, formatPrice, planOf, planPrice } from '@/utils/constants/plans';
// Utils
import { monthsFreeWords, perMonthPrice, planCardLabel } from '@/utils/plans/billing';
import { TRIAL_DAYS } from '@/utils/plans/trials';
import { FOUNDING_NAME, foundingPrice } from '@/utils/plans/foundingPlaces';
import { DEAL_NAME, dealPrice } from '@/utils/plans/dealOffers';
import { sectionHeadingId } from '@/utils/account/accountSections';
// Signed out, a paid plan's way aboard carries it through sign-up to the plan page (25 Dec 2026)
import { signUpPath } from '@/utils/plans/signUpPlan';
// Components
import AppLink from '@/components/common/AppLink';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import PricingFeature from '@/components/pricing/PricingFeature';
import { ClassStamp, TICKET_LABEL as LABEL, TearLine } from '@/components/pricing/TicketParts';

// One plan as a travel ticket (19 Dec 2026, the user's wish: "lets try an incorporate or travel
// ticket style a bit more so stuff looks cool and less boring", from the bucket list's tickets and
// the contact page's boarding pass): "Boarding pass" and its fare class (Y, J, F, as an airline
// prints them) over the plan's name in capitals and its line in italics, its fare (the yearly price
// first, as a month: "£4.00 a month, paid yearly", the year's total and the monthly price under it;
// 19 Dec 2026, the user's wish), three boarding-pass fields (`ticket.fields`) as a ticket's rows, then a tear line with punched notches and
// what it adds, then another and the stub: a way aboard (sign up; once signed in, the plan on the
// account page, the account's own plan saying so once `currentPlan` is known), its class stamp
// (the fare class's letter),
// "Admit one" and a barcode. A dashed line inside its edge (styles/pricing.css .pricing-ticket).
// No plan is marked over the others (the user's word). From lg the three share their parent's
// rows (subgrid), so their tear lines and stubs line up whatever each lists.
// The first render is signed out, as the pre-rendered page is. A paid plan can be tried free for
// 30 days with a card (docs/API.md "Free trials"): signed out the stub says so; signed in, `canTry`
// (the account may try it) adds "Try free for 30 days", `onTry(planId)`, and `trying` its answer.
// `founding` (the founding members' offer while places are left): a paid plan's fares are its
// founding ones, the usual monthly one struck through beside them. `deal` (a special offer the
// signed-in account was sent, HISTORY.md job 22) the same way, when there's no founding offer.
// `currency` the prices' (docs/API.md "Prices in your currency"; DEFAULT_CURRENCY, as pre-rendered).
// Navy in light mode, cream in dark (the paperwork's tokens).
// Signed in, every button goes to the account page's plan card (#account-plan-heading), never its
// top; `planSource` (GET /billing's `source`) says whether the plan in force is paid or given.
function PricingPlanCard({ ticket, currency = DEFAULT_CURRENCY, currentPlan = null, planSource = null, founding = null, deal = null, canTry = false, trying = null, onTry }) {
  const { user } = useAuth();
  const plan = planOf(ticket.id);
  const usual = (interval) => planPrice(plan.id, interval, currency);
  const money = (amount) => formatPrice(amount, currency);
  const free = !(usual('MONTH') > 0);
  const dealt = !founding && Boolean(deal) && !free;
  const offered = (Boolean(founding) && !free) || dealt;
  const priceOf = (interval) => (dealt ? dealPrice(deal, plan.id, interval, currency) : offered ? foundingPrice(founding, plan.id, interval, currency) : usual(interval));
  const monthly = priceOf('MONTH');
  const yearly = priceOf('YEAR');
  const headingId = `plan-${plan.id.toLowerCase()}-heading`;
  const isCurrent = Boolean(user) && Boolean(currentPlan) && planOf(currentPlan).id === plan.id;
  // The way aboard: null for a plan below one given as a membership, which can't be moved down to
  const label = planCardLabel({ planId: plan.id, signedIn: Boolean(user), currentPlan, planSource });
  const fields = ticket.fields || [];

  return (
    <article
      aria-labelledby={headingId}
      data-current-plan={isCurrent || undefined}
      data-plan-card={plan.id}
      className='pricing-ticket relative grid min-w-0 grid-rows-[auto_1fr_auto] overflow-hidden rounded-2xl text-atlas-cream lg:row-span-3 lg:grid-rows-subgrid lg:gap-y-0'
    >
      {/* The fields at the foot of the top part, so they're level across the three (the rows are shared) */}
      <header className={`grid gap-5 px-6 pb-6 pt-7 sm:px-7 ${fields.length ? 'grid-rows-[auto_auto_auto_1fr]' : 'content-start'}`}>
        <p aria-hidden='true' className={`grid grid-cols-[minmax(0,1fr)_auto] gap-3 ${LABEL}`}>
          <span>Boarding pass</span>
          <span data-fare-class={ticket.fareClass}>Fare class {ticket.fareClass}</span>
        </p>
        <div className='grid gap-1'>
          <h3 id={headingId} className='text-3xl font-bold uppercase leading-tight tracking-wide text-atlas-title'>
            {plan.name}
          </h3>
          <p className='italic'>{ticket.tagline}</p>
        </div>

        <div className='grid gap-1' data-ticket-fare=''>
          <span aria-hidden='true' className={LABEL}>
            Fare
          </span>
          <p className='grid gap-1'>
            {free ? (
              <span className='text-5xl font-bold leading-none text-atlas-title'>Free</span>
            ) : (
              <span className='grid grid-row items-baseline gap-2' data-ticket-per-month=''>
                <span className='text-5xl font-bold leading-none text-atlas-title'>{perMonthPrice(yearly, currency)}</span>
                <span className='text-sm'>a month, paid yearly</span>
                {offered ? (
                  <s className='text-sm opacity-70' aria-hidden='true'>
                    {perMonthPrice(usual('YEAR'), currency)}
                  </s>
                ) : null}
              </span>
            )}
            {free ? (
              <span className='text-sm opacity-80'>No card needed, for as long as you like</span>
            ) : (
              <span className='grid text-sm opacity-80'>
                <span data-ticket-yearly=''>
                  {[`Billed ${money(yearly)} a year`, monthsFreeWords({ MONTH: monthly, YEAR: yearly })].filter(Boolean).join(': ')}
                </span>
                <span data-ticket-monthly=''>or {money(monthly)} paid monthly</span>
              </span>
            )}
            {offered ? (
              <span
                className='text-sm font-semibold text-atlas-gold'
                data-founding-price={dealt ? undefined : plan.id}
                data-deal-price={dealt ? plan.id : undefined}
              >
                {dealt ? DEAL_NAME : FOUNDING_NAME}
                <span className='sr-only'>
                  , usually {money(usual('MONTH'))} a month or {money(usual('YEAR'))} a year
                </span>
              </span>
            ) : null}
          </p>
        </div>

        {fields.length ? (
          <dl className='pricing-fields grid self-end px-4 py-1' data-ticket-fields=''>
            {fields.map((field) => (
              <div key={field.label} className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-3 py-2'>
                <dt className='text-xs font-semibold uppercase tracking-wider'>{field.label}</dt>
                <dd className='text-right font-bold'>{field.value}</dd>
              </div>
            ))}
          </dl>
        ) : null}
      </header>

      <div className='relative border-t border-dashed border-atlas-gold-muted px-6 py-6 sm:px-7'>
        <TearLine />
        <ul className='grid content-start gap-2'>
          {ticket.features.map((feature) => (
            <PricingFeature key={feature.text} feature={feature} className='text-sm' />
          ))}
        </ul>
      </div>

      <div className='relative grid content-between gap-5 border-t border-dashed border-atlas-gold-muted px-6 pb-7 pt-6 sm:px-7' data-ticket-stub=''>
        <TearLine />
        <div className='grid gap-2'>
          {label ? (
            <AppLink
              to={user ? `${ACCOUNT_PAGE_URL}#${sectionHeadingId('plan')}` : signUpPath(plan.id)}
              label={label}
              className={`${free || isCurrent ? 'btn-paper' : 'btn-poster'} justify-self-stretch text-center`}
            />
          ) : null}
          {trying?.text ? (
            <InlineAlert tone='good'>{trying.text}</InlineAlert>
          ) : user && canTry && onTry ? (
            <Button quiet busy={Boolean(trying?.busy)} onClick={() => onTry(plan.id)}>
              {`Try free for ${TRIAL_DAYS} days`}
            </Button>
          ) : !user && !free ? (
            <p className='text-center text-sm opacity-80' data-trial-note=''>
              Try it free for {TRIAL_DAYS} days once you’ve signed up. Cancel any time before then.
            </p>
          ) : null}
          {trying?.error ? <InlineAlert>{trying.error}</InlineAlert> : null}
        </div>
        <div aria-hidden='true' className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-4'>
          <ClassStamp fareClass={ticket.fareClass} />
          <span className='grid gap-1.5 whitespace-nowrap text-2xs uppercase tracking-wider text-atlas-gold-muted'>
            <span>Admit one</span>
            <span>Any country</span>
          </span>
          <span data-barcode='' className='atlas-barcode h-12 w-16' />
        </div>
      </div>
    </article>
  );
}

export default PricingPlanCard;
