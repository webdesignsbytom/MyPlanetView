import React, { useCallback, useEffect, useState } from 'react';
// Icons
import { FiEyeOff } from 'react-icons/fi';
// Auth
import { useAuth } from '@/auth/AuthContext';
// API
import { getBilling, getFoundingOffer, startTrial } from '@/api/plansApi';
// Data
import { adsLine, planTickets } from '@/utils/data/pricingData';
// Components
import PricingPlanCard from './PricingPlanCard';
import PricingFoundingOffer from './PricingFoundingOffer';
import PricingDealOffer from './PricingDealOffer';
import PricingCompare from './PricingCompare';
// Constants
import { DEFAULT_CURRENCY, PLAN_IDS, planPrice } from '@/utils/constants/plans';
// Utils
import { trialStartedText } from '@/utils/plans/trials';
import { foundingOffered, foundingPrice } from '@/utils/plans/foundingPlaces';
import { dealPrice } from '@/utils/plans/dealOffers';
import { goToUrl } from '@/utils/plans/billing';
import { announcePlanChanged } from '@/utils/plans/planEvents';
import { trackTrialCheckout, trackTrialStarted } from '@/utils/analytics/siteActions';

// The three plans as travel tickets side by side (stacked before lg; from lg their rows shared, so
// their tear lines and stubs line up: PricingPlanCard), then the one line about ads that
// the plans allow, then the plans compared row by row (PricingCompare, 19 Dec 2026, the user's
// design), its prices the cards' (docs/FEATURE-PLAN.md, "Ads by tier"). Signed in, it asks which plan
// the account is on (GET /billing), so that card says "Your plan", and which it may try free
// for 30 days (docs/API.md "Free trials"), whose cards offer it. The founding members' price
// (docs/API.md "Founding members' price") is asked for after the first render, for anyone: while
// places are left, the paid cards show it with the usual price struck through, and a line says
// how many are left; once they're gone, the usual prices, as the pre-rendered page has them.
// Signed in with a special offer running (GET /billing's `deal`, JOBS.md job 22), its prices.
// `currency` the prices' (DEFAULT_CURRENCY, as the page is pre-rendered), handed to the cards and the comparison.
function PricingPlans({ currency = DEFAULT_CURRENCY }) {
  const { user } = useAuth();
  const userId = user?.id ?? null;
  const [current, setCurrent] = useState({ userId: null, plan: null, trials: [], deal: null });
  // The trial being started or started: { plan, busy, text, error }
  const [trying, setTrying] = useState(null);
  // GET /billing/founding's offer, or null (off, gone, or not asked yet)
  const [founding, setFounding] = useState(null);

  useEffect(() => {
    let alive = true;
    getFoundingOffer()
      .then((answer) => alive && setFounding(answer?.founding ?? null))
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, []);
  const offer = foundingOffered(founding) ? founding : null;

  const take = useCallback((billing) => setCurrent({ userId, plan: billing?.plan ?? null, trials: billing?.trials ?? [], deal: billing?.deal ?? null }), [userId]);

  useEffect(() => {
    if (!userId) return undefined;
    let alive = true;
    getBilling()
      .then((billing) => alive && take(billing))
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, [userId, take]);

  // Another account's answer (or none, signed out) is never shown
  const mine = Boolean(userId) && current.userId === userId;
  const currentPlan = mine ? current.plan : null;
  const trials = mine ? current.trials : [];
  // A special offer the account was sent (JOBS.md job 22): its prices, never with the founding ones
  const deal = mine && !offer ? current.deal : null;

  // A trial takes a card: Stripe's Checkout, or at once for a Business member trying First Class
  const tryPlan = async (planId) => {
    setTrying({ plan: planId, busy: true });
    try {
      const answer = await startTrial(planId, 'MONTH');
      if (answer?.url) {
        trackTrialCheckout(planId, 'pricing', 'MONTH');
        goToUrl(answer.url);
        return;
      }
      trackTrialStarted(planId, 'pricing', 'MONTH');
      const billing = answer?.billing;
      announcePlanChanged();
      take(billing);
      setTrying({ plan: planId, text: trialStartedText(billing?.trial || { plan: planId }) });
    } catch (err) {
      setTrying({ plan: planId, error: err.friendlyMessage || 'The trial couldn’t be started.' });
    }
  };

  // Each plan's price a year as its card shows it (null for Economy), for the comparison's heads,
  // which show it as a month (the yearly price first, 19 Dec 2026)
  const yearly = Object.fromEntries(
    PLAN_IDS.map((id) => {
      const usual = planPrice(id, 'YEAR', currency);
      if (!(usual > 0)) return [id, null];
      return [id, offer ? foundingPrice(offer, id, 'YEAR', currency) : deal ? dealPrice(deal, id, 'YEAR', currency) : usual];
    }),
  );

  return (
    <>
      <section aria-labelledby='pricing-plans-heading' className='grid gap-6'>
        <h2 id='pricing-plans-heading' className='sr-only'>
          The plans
        </h2>
        {offer ? <PricingFoundingOffer offer={offer} /> : deal ? <PricingDealOffer deal={deal} /> : null}
        <div className='grid w-full max-w-xl justify-self-center gap-8 lg:max-w-none lg:grid-cols-3 lg:gap-x-6 lg:gap-y-0' data-plan-tickets=''>
          {planTickets.map((ticket) => (
            <PricingPlanCard
              key={ticket.id}
              ticket={ticket}
              currency={currency}
              currentPlan={currentPlan}
              founding={offer}
              deal={deal}
              canTry={trials.includes(ticket.id)}
              trying={trying?.plan === ticket.id ? trying : null}
              onTry={tryPlan}
            />
          ))}
        </div>
        <div className='ticket-edge grid grid-cols-[auto_minmax(0,1fr)] items-start gap-4 rounded-2xl sm:items-center bg-atlas-raised px-5 py-4 sm:gap-5 sm:px-8' data-pricing-ads=''>
          {/* 19 Dec 2026, the user's wish: an icon on its left, in the founding offer's gold well */}
          <span aria-hidden='true' className='grid size-10 place-items-center rounded-full bg-atlas-gold text-lg text-atlas-deep' data-pricing-ads-icon=''>
            <FiEyeOff />
          </span>
          <p className='text-sm leading-relaxed text-atlas-cream'>
            <strong className='font-semibold text-atlas-title'>{adsLine.lead}</strong> {adsLine.text}
          </p>
        </div>
      </section>
      <PricingCompare yearly={yearly} currency={currency} />
    </>
  );
}

export default PricingPlans;
