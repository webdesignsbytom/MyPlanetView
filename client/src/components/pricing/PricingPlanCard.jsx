import React from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Constants
import { ACCOUNT_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { formatPence, planOf } from '@/utils/constants/plans';
// Utils
import { monthsFreeWords, planCardLabel } from '@/utils/plans/billing';
import { TRIAL_DAYS } from '@/utils/plans/trials';
import { FOUNDING_NAME, foundingPrice } from '@/utils/plans/foundingPlaces';
// Components
import AppLink from '@/components/common/AppLink';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import PricingFeature from '@/components/pricing/PricingFeature';

// One plan as a boarding pass: the class on a parchment strip, its fare monthly and
// yearly, what it adds, and a way aboard (sign up; once signed in, the plan on the
// account page, the account's own plan saying so once `currentPlan` is known). The first
// render is signed out, as the pre-rendered page is. A paid plan can be tried free for 30 days
// with a card (docs/API.md "Free trials"): signed out the card says so; signed in, `canTry`
// (the account may try it) adds "Try free for 30 days", `onTry(planId)`, and `trying` its answer.
// `founding` (the founding members' offer while places are left): a paid plan's fares are its
// founding ones, the usual monthly one struck through beside them.
function PricingPlanCard({ ticket, currentPlan = null, founding = null, canTry = false, trying = null, onTry }) {
  const { user } = useAuth();
  const plan = planOf(ticket.id);
  const free = plan.price.MONTH === 0;
  const offered = Boolean(founding) && !free;
  const monthly = offered ? foundingPrice(founding, plan.id, 'MONTH') : plan.price.MONTH;
  const yearly = offered ? foundingPrice(founding, plan.id, 'YEAR') : plan.price.YEAR;
  const headingId = `plan-${plan.id.toLowerCase()}-heading`;
  const isCurrent = Boolean(user) && Boolean(currentPlan) && planOf(currentPlan).id === plan.id;

  return (
    <article
      aria-labelledby={headingId}
      data-current-plan={isCurrent || undefined}
      className='ticket-edge grid min-w-0 grid-rows-[auto_1fr] overflow-hidden rounded-lg bg-paper-cream text-colour4'
    >
      <header className='paper-aged grid gap-1 border-b-2 border-dashed border-poster-brown px-6 pb-4 pt-5 text-poster-ink'>
        <p className='font-travel text-xs uppercase tracking-xl text-poster-brown'>{ticket.tagline}</p>
        <h3 id={headingId} className='font-travel text-3xl uppercase leading-tight tracking-wide text-poster-red-deep'>
          {plan.name}
        </h3>
      </header>

      <div className='grid content-between gap-6 px-6 py-6'>
        <div className='grid content-start gap-5'>
          <p className='grid gap-1'>
            {free ? (
              <span className='font-travel text-4xl uppercase leading-none text-colour6'>Free</span>
            ) : (
              <span className='grid grid-row items-baseline gap-2'>
                <span className='font-travel text-4xl leading-none text-colour6'>{formatPence(monthly)}</span>
                <span className='text-sm'>a month</span>
                {offered ? (
                  <s className='text-sm opacity-70' aria-hidden='true'>
                    {formatPence(plan.price.MONTH)}
                  </s>
                ) : null}
              </span>
            )}
            <span className='text-sm opacity-80'>
              {free ? 'No card needed, for as long as you like' : `or ${formatPence(yearly)} a year: ${monthsFreeWords({ MONTH: monthly, YEAR: yearly })}`}
            </span>
            {offered ? (
              <span className='text-sm font-semibold text-poster-red-deep' data-founding-price={plan.id}>
                {FOUNDING_NAME}
                <span className='sr-only'>
                  , usually {formatPence(plan.price.MONTH)} a month or {formatPence(plan.price.YEAR)} a year
                </span>
              </span>
            ) : null}
          </p>

          <ul className='grid gap-2'>
            {ticket.features.map((feature) => (
              <PricingFeature key={feature.text} feature={feature} className='text-sm' />
            ))}
          </ul>
        </div>

        <div className='grid gap-2'>
          <AppLink
            to={user ? ACCOUNT_PAGE_URL : SIGN_UP_PAGE_URL}
            label={planCardLabel({ planId: plan.id, signedIn: Boolean(user), currentPlan })}
            className={`${free || isCurrent ? 'btn-paper' : 'btn-poster'} justify-self-stretch text-center`}
          />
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
      </div>
    </article>
  );
}

export default PricingPlanCard;
