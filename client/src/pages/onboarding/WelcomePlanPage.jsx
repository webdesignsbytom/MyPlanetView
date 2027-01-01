import React, { useCallback, useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
// Api
import { CHECKOUT_FROM_SIGN_UP, getBilling, startCheckout, startTrial } from '@/api/plansApi';
// Constants
import { WELCOME_PAGE_URL, WELCOME_PLAN_PAGE_URL } from '@/utils/constants/routes';
// Icons
import { FaTicketAlt } from 'react-icons/fa';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import TravelTicket from '@/components/auth/TravelTicket';
import InlineAlert from '@/components/common/InlineAlert';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import IntervalPicker from '@/components/plans/IntervalPicker';
import PlanChoices from '@/components/account/PlanChoices';
// Utils
import { planOf } from '@/utils/constants/plans';
import { FIRST_INTERVAL, billingCurrency, choicePrice, goToUrl, plansMonthsFreeWords } from '@/utils/plans/billing';
import { needsPlanChoice, pickedPlanInSearch } from '@/utils/plans/signUpPlan';
import { trackCheckoutStarted, trackTrialCheckout } from '@/utils/analytics/siteActions';

// Straight after sign-up, before the map's setup (25 Dec 2026, the user's wish: "id like them to
// be asked to pick account type after that page, and they can pick and go right to payments if
// needed"). The account page's plan tickets with Economy as a ticket of its own: carrying on with
// it goes to the map's setup; a trial or a paid plan goes to Stripe's Checkout, which comes back
// to the map's setup (`from: 'sign-up'`), or here when cancelled. Paying needs no verified email
// (the user's decision, the same day), so it works before the email link is clicked. A plan picked
// on the Pricing page (`?plan=`) is named. An account with nothing to choose (on a plan already,
// or payments not set up) goes straight on.
function WelcomePlanPage() {
  const navigate = useNavigate();
  const { search } = useLocation();
  const cancelled = new URLSearchParams(search).get('billing') === 'cancelled';
  const picked = pickedPlanInSearch(search);
  const [billing, setBilling] = useState(null);
  const [loadError, setLoadError] = useState(null);
  const [interval, setChosenInterval] = useState(FIRST_INTERVAL);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  const goOn = useCallback(() => navigate(WELCOME_PAGE_URL, { replace: true }), [navigate]);

  useEffect(() => {
    let gone = false;
    getBilling()
      .then((loaded) => {
        if (gone) return;
        if (needsPlanChoice(loaded)) setBilling(loaded);
        else goOn();
      })
      .catch((err) => !gone && setLoadError(err.friendlyMessage || 'The plans could not be loaded.'));
    return () => {
      gone = true;
    };
  }, [goOn]);

  // Back from Stripe with the browser's back button, the page may be the one left (the back-forward
  // cache), its buttons still busy: they're ready again
  useEffect(() => {
    const shown = (event) => {
      if (event.persisted) setBusy(false);
    };
    window.addEventListener('pageshow', shown);
    return () => window.removeEventListener('pageshow', shown);
  }, []);

  // Off to Stripe when it answers with a URL; anything else, on to the map's setup. Refused, the
  // plan is looked at again: a payment already made whose news hadn't arrived (Back from Stripe
  // straight after paying; the server records it and refuses a second, 26 Dec 2026) goes on too
  const leaveFor = async (request) => {
    setBusy(true);
    setError(null);
    try {
      const answer = await request();
      if (answer?.url) {
        goToUrl(answer.url);
        return;
      }
      goOn();
    } catch (err) {
      const now = await getBilling().catch(() => null);
      if (now && !needsPlanChoice(now)) {
        goOn();
        return;
      }
      setError(err.friendlyMessage || 'That didn’t work. Please try again.');
      setBusy(false);
    }
  };

  const choosePlan = (planId) =>
    leaveFor(async () => {
      const answer = await startCheckout({ plan: planId, interval, from: CHECKOUT_FROM_SIGN_UP });
      if (answer?.url) {
        trackCheckoutStarted({ item: 'plan', plan: planId, interval, pence: choicePrice(billing, planId, interval), currency: billingCurrency(billing) });
      }
      return answer;
    });

  const tryPlan = (planId, trialInterval = interval) =>
    leaveFor(async () => {
      const answer = await startTrial(planId, trialInterval, { from: CHECKOUT_FROM_SIGN_UP });
      if (answer?.url) trackTrialCheckout(planId, 'sign-up', trialInterval);
      return answer;
    });

  return (
    <>
      <AppPageHead route={WELCOME_PLAN_PAGE_URL} />
      {/* Wider than the other sign-in pages, so the three plans fit side by side from xl */}
      <AppPageShell width='max-w-7xl' mainProps={{ 'aria-labelledby': 'welcome-plan-heading', 'aria-describedby': 'welcome-plan-intro' }}>
        {/* Between the sign-up page's boarding pass and the map's check-in: the same ticket */}
        <TravelTicket
          kicker='Ticket desk'
          title='Choose your plan'
          headingId='welcome-plan-heading'
          subtitle='Economy is free for as long as you like. Business and First Class keep more photos, as originals, and you can try them free first. You can change your plan any time from your account page.'
          subtitleId='welcome-plan-intro'
          // No stub here (25 Dec 2026, the user's wish): the plans have the room
          stub={false}
          widthClassName=''
        >
          <div className='grid gap-5'>
            {cancelled ? (
              <InlineAlert tone='info'>Checkout was cancelled, so nothing was charged. Choose again, or carry on with Economy.</InlineAlert>
            ) : null}
            <InlineAlert>{loadError || error}</InlineAlert>
            {loadError ? (
              <Link to={WELCOME_PAGE_URL} className='btn-poster justify-self-start'>
                Set up your map
              </Link>
            ) : null}
            {!billing && !loadError ? <PanelEmptyState busy shape='card' icon={<FaTicketAlt />} title='Loading the plans…' /> : null}
            {billing ? (
              <>
                {picked ? (
                  <p className='text-sm' data-picked-plan={picked}>
                    You picked {planOf(picked).name} on the Pricing page: try it free below, or choose another.
                  </p>
                ) : null}
                <IntervalPicker
                  name='welcome-plan-interval'
                  legend='Pay monthly or yearly'
                  value={interval}
                  onChange={setChosenInterval}
                  yearlyHint={plansMonthsFreeWords(billing)}
                  disabled={busy}
                  look='buttons'
                />
                <PlanChoices
                  billing={billing}
                  interval={interval}
                  busy={busy}
                  onChoose={choosePlan}
                  onTry={tryPlan}
                  onStayFree={goOn}
                  listClassName='sm:grid-cols-2 xl:grid-cols-3'
                  checkoutNote='You pay on Stripe’s secure checkout, then come back to set up your map.'
                />
              </>
            ) : null}
          </div>
        </TravelTicket>
      </AppPageShell>
    </>
  );
}

export default WelcomePlanPage;
