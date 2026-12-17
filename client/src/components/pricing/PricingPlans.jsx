import React, { useCallback, useEffect, useState } from 'react';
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
// Utils
import { trialStartedText } from '@/utils/plans/trials';
import { foundingOffered } from '@/utils/plans/foundingPlaces';
import { goToUrl } from '@/utils/plans/billing';
import { announcePlanChanged } from '@/utils/plans/planEvents';
import { trackTrialCheckout, trackTrialStarted } from '@/utils/analytics/siteActions';

// The three plans side by side (stacked on phones), then the one line about ads that
// the plans allow (docs/FEATURE-PLAN.md, "Ads by tier"). Signed in, it asks which plan
// the account is on (GET /billing), so that card says "Your plan", and which it may try free
// for 30 days (docs/API.md "Free trials"), whose cards offer it. The founding members' price
// (docs/API.md "Founding members' price") is asked for after the first render, for anyone: while
// places are left, the paid cards show it with the usual price struck through, and a line says
// how many are left; once they're gone, the usual prices, as the pre-rendered page has them.
// Signed in with a special offer running (GET /billing's `deal`, JOBS.md job 22), its prices.
function PricingPlans() {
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
        trackTrialCheckout(planId, 'pricing');
        goToUrl(answer.url);
        return;
      }
      trackTrialStarted(planId, 'pricing');
      const billing = answer?.billing;
      announcePlanChanged();
      take(billing);
      setTrying({ plan: planId, text: trialStartedText(billing?.trial || { plan: planId }) });
    } catch (err) {
      setTrying({ plan: planId, error: err.friendlyMessage || 'The trial couldn’t be started.' });
    }
  };

  return (
    <section aria-labelledby='pricing-plans-heading' className='grid gap-4 lg:gap-2'>
      <h2 id='pricing-plans-heading' className='sr-only'>
        The plans
      </h2>
      {offer ? <PricingFoundingOffer offer={offer} /> : deal ? <PricingDealOffer deal={deal} /> : null}
      <div className='grid gap-4 md:grid-cols-3 lg:gap-2'>
        {planTickets.map((ticket) => (
          <PricingPlanCard
            key={ticket.id}
            ticket={ticket}
            currentPlan={currentPlan}
            founding={offer}
            deal={deal}
            canTry={trials.includes(ticket.id)}
            trying={trying?.plan === ticket.id ? trying : null}
            onTry={tryPlan}
          />
        ))}
      </div>
      <p className='ticket-edge paper-aged rounded-lg px-6 py-4 text-sm leading-relaxed text-poster-ink sm:px-8'>
        <strong className='font-semibold'>{adsLine.lead}</strong> {adsLine.text}
      </p>
    </section>
  );
}

export default PricingPlans;
