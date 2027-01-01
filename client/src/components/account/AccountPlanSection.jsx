import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
// Api
import { changePlan, getBilling, openBillingPortal, refundPlan, setExtraMaps, startCheckout, startTrial, syncBilling } from '@/api/plansApi';
import { createMap } from '@/api/travelApi';
// Auth
import { useAuth } from '@/auth/AuthContext';
import { goToAccountSection } from '@/hooks/useAccountSection';
// Constants
import { mapPath } from '@/utils/constants/routes';
// Components
import Button from '@/components/common/Button';
import ConfirmModal from '@/components/modals/ConfirmModal';
import useConfirmAction from '@/hooks/useConfirmAction';
import InlineAlert from '@/components/common/InlineAlert';
import AppLink from '@/components/common/AppLink';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import IntervalPicker from '@/components/plans/IntervalPicker';
import PlanSummary from './PlanSummary';
import PlanChoices from './PlanChoices';
import ExtraMapsSummary from './ExtraMapsSummary';
import { AccountRow, PARTS, PART_HEADING } from './accountParts';
// Icons
import { FaTicketAlt } from 'react-icons/fa';
// Utils
import { planOf } from '@/utils/constants/plans';
import { forgetMapLists, myMaps } from '@/utils/map/mapListCache';
import { plural } from '@/utils/functions/plural';
import {
  FIRST_INTERVAL,
  INTERVAL_NAMES,
  billingCurrency,
  billingFrom,
  choicePrice,
  forgetPendingMap,
  goToUrl,
  hasSubscription,
  plansMonthsFreeWords,
  readPendingMap,
} from '@/utils/plans/billing';
import { trackCheckoutPaid, trackCheckoutStarted, trackTrialCheckout, trackTrialReturned, trackTrialStarted } from '@/utils/analytics/siteActions';
import { TRIAL_REFUSED_TEXT, trialStartedText } from '@/utils/plans/trials';
import { economyAtOnce } from '@/utils/plans/downgrade';
import { announcePlanChanged } from '@/utils/plans/planEvents';
import { REFUND_BUTTON, REFUND_TITLE, refundConfirmText, refundOfferText, refundedText } from '@/utils/plans/planRefunds';

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
// After Stripe's checkout the plan arrives with its webhook: read it again a little later
const REREAD_AFTER_MS = [3000, 8000];
// A new map waiting for its extra map: tried this many times, this far apart, while 402
const PENDING_MAP_TRIES = 4;
const PENDING_MAP_GAP_MS = 2500;

// "Your plan" on the account page (GET /api/billing): the plan and where it comes from,
// renewal, upgrades (Checkout, or a change to the subscription), yearly or monthly (yearly to
// start with unless the account pays monthly: 19 Dec 2026, the user's wish), the
// maps owned against the slots with a way to add an extra map, and Stripe's billing page.
// Back from Checkout (`?billing=success|cancelled`) it says how it went, and makes the
// new map that was waiting for its extra map (the map switcher's 402 dialog).
// Its parts (20 Dec 2026, the account page in the site's style) under dashed gold lines: the plan
// as its stamp and fields, changing it (yearly or monthly as the site's choice buttons, each plan a
// small ticket), the maps, and billing as a row with its button on the right.
function AccountPlanSection() {
  const { user } = useAuth();
  const userId = user?.id || null;
  const [searchParams] = useSearchParams();
  const billingReturn = searchParams.get('billing');
  const [billing, setBilling] = useState(null);
  const [loadError, setLoadError] = useState(null);
  const [interval, setChosenInterval] = useState(FIRST_INTERVAL);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const [notice, setNotice] = useState(null);
  const [lockedNames, setLockedNames] = useState([]);
  // The waiting new map: { body, status: 'making' | 'made' | 'waiting' | 'failed' | 'cancelled', map?, error? }
  const [pending, setPending] = useState(null);
  const alive = useRef(true);

  useEffect(() => {
    alive.current = true;
    return () => {
      alive.current = false;
    };
  }, []);

  const reread = useCallback(() => getBilling().then((next) => alive.current && setBilling(next)), []);

  // Back from Checkout or Stripe's billing page (`portal`), what was paid for or changed there is
  // recorded first: the server asks Stripe for it rather than waiting for Stripe's notice (27 Dec
  // 2026), and a plain read stands in if that fails
  const [backFromCheckout] = useState(() => ['success', 'trial', 'portal'].includes(billingReturn));

  // Back from Checkout, paid or not, or from Stripe's billing page, the page opens on this card,
  // which says how it went (28 Dec 2026: it came back at the page's top, the plan far below)
  const [arrivedFromCheckout] = useState(() => ['success', 'trial', 'cancelled', 'portal'].includes(billingReturn));
  useEffect(() => {
    if (arrivedFromCheckout) goToAccountSection('plan', { instant: true });
  }, [arrivedFromCheckout]);

  useEffect(() => {
    (backFromCheckout ? syncBilling().catch(() => getBilling()) : getBilling())
      .then((loaded) => {
        if (!alive.current) return;
        setBilling(loaded);
        if (loaded.interval) setChosenInterval(loaded.interval);
      })
      .catch((err) => alive.current && setLoadError(err.friendlyMessage || 'Your plan could not be loaded.'));
  }, [backFromCheckout]);

  // Back from a paid Checkout: the purchase, counted once (utils/analytics/siteActions.js)
  useEffect(() => {
    if (billingReturn === 'success') trackCheckoutPaid('plan');
    if (billingReturn === 'trial') trackTrialReturned();
  }, [billingReturn]);

  // Back from a paid Checkout: Stripe's webhook may land a moment after the person does
  useEffect(() => {
    if (billingReturn !== 'success' && billingReturn !== 'trial') return undefined;
    const timers = REREAD_AFTER_MS.map((ms) => setTimeout(() => reread().catch(() => {}), ms));
    return () => timers.forEach(clearTimeout);
  }, [billingReturn, reread]);

  const makePendingMap = useCallback(
    async (body) => {
      setPending({ body, status: 'making' });
      for (let attempt = 0; attempt < PENDING_MAP_TRIES; attempt += 1) {
        try {
          const { map } = await createMap(body);
          forgetPendingMap();
          forgetMapLists();
          if (alive.current) setPending({ body, status: 'made', map });
          reread().catch(() => {});
          return;
        } catch (err) {
          if (err.response?.status !== 402) {
            if (alive.current) setPending({ body, status: 'failed', error: err.friendlyMessage || 'The map could not be made.' });
            return;
          }
          if (attempt < PENDING_MAP_TRIES - 1) await wait(PENDING_MAP_GAP_MS);
        }
      }
      if (alive.current) setPending({ body, status: 'waiting' });
    },
    [reread],
  );

  // The new map that was waiting for this payment
  useEffect(() => {
    // A trial's Checkout is never the payment a new map waits on, nor is Stripe's billing page
    if (!userId || !['success', 'cancelled'].includes(billingReturn)) return;
    const body = readPendingMap(userId);
    if (!body) return;
    if (billingReturn === 'success') makePendingMap(body);
    else {
      forgetPendingMap();
      setPending({ body, status: 'cancelled' });
    }
  }, [billingReturn, userId, makePendingMap]);

  // Name the maps that aren't paid for
  const lockedKey = billing?.lockedMapIds?.join(',') || '';
  useEffect(() => {
    if (!lockedKey || !userId) {
      setLockedNames([]);
      return;
    }
    const ids = lockedKey.split(',');
    myMaps
      .load(userId)
      .then((list) => alive.current && setLockedNames(list.filter((m) => ids.includes(m.id)).map((m) => m.name)))
      .catch(() => {});
  }, [lockedKey, userId]);

  // A billing write: off to Stripe when it answers with a URL, else the new state
  const act = async (request, doneText) => {
    setBusy(true);
    setError(null);
    setNotice(null);
    let leaving = false;
    try {
      const answer = await request();
      if (answer?.url) {
        leaving = true;
        goToUrl(answer.url);
        return;
      }
      const next = billingFrom(answer);
      if (next) setBilling(next);
      else await reread();
      forgetMapLists();
      if (doneText) setNotice(typeof doneText === 'function' ? doneText(next, answer) : doneText);
    } catch (err) {
      setError(err.friendlyMessage || 'That didn’t work. Please try again.');
    } finally {
      if (!leaving) setBusy(false);
    }
  };

  const subscribed = hasSubscription(billing);

  const choosePlan = (planId) =>
    act(
      async () => {
        if (subscribed) return changePlan({ plan: planId, interval });
        const answer = await startCheckout({ plan: planId, interval });
        // What Checkout asks: a founding member's price where it applies, in the prices' currency
        if (answer?.url) {
          trackCheckoutStarted({ item: 'plan', plan: planId, interval, pence: choicePrice(billing, planId, interval), currency: billingCurrency(billing) });
        }
        return answer;
      },
      `Done: you’re on ${planOf(planId).name}, paid ${INTERVAL_NAMES[interval]}.`,
    );

  // A free trial: 30 days of the plan with a card, then `trialInterval`'s price unless cancelled
  // (docs/API.md "Free trials"): Stripe's Checkout, or at once for a Business member
  const tryPlan = (planId, trialInterval = interval) =>
    act(
      async () => {
        const answer = await startTrial(planId, trialInterval);
        if (answer?.url) trackTrialCheckout(planId, 'account', trialInterval);
        else {
          trackTrialStarted(planId, 'account', trialInterval);
          announcePlanChanged();
        }
        return answer;
      },
      // The trial names its currency; one that doesn't is in the account's
      (next) => trialStartedText({ plan: planId, currency: billingCurrency(next ?? billing), ...next?.trial }),
    );

  const addExtraMap = () =>
    act(
      () => setExtraMaps({ quantity: billing.extraMapsPaid + 1, interval: subscribed ? undefined : interval }),
      (next) => `Done: you pay for ${plural(next?.extraMapsPaid ?? billing.extraMapsPaid + 1, 'extra map')}.`,
    );

  const removeUnusedExtraMap = () =>
    act(
      () => setExtraMaps({ quantity: billing.extraMapsPaid - 1 }),
      (next) => `Done: you pay for ${plural(next?.extraMapsPaid ?? billing.extraMapsPaid - 1, 'extra map')}.`,
    );

  const manageBilling = () => act(() => openBillingPortal());

  // "Cancel and refund" (28 Dec 2026, docs/API.md "Refunds"): asked first, as it can't be undone.
  // A refusal (a card refunded on another account…) is said beside the button, which is far below
  // the card's own notices; once done, the card scrolls up to its notice, and the thanks for the
  // Checkout it refunded goes, so only the refund's notice is left
  const { confirmAction, modalOpen, modalContent, handleModalConfirm, setModalOpen } = useConfirmAction();
  const [refundDone, setRefundDone] = useState(false);
  const [refundError, setRefundError] = useState(null);
  const askRefund = () =>
    confirmAction({
      header: `${REFUND_BUTTON}?`,
      message: refundConfirmText(billing),
      action: () =>
        act(
          async () => {
            setRefundError(null);
            try {
              const answer = await refundPlan();
              setRefundDone(true);
              announcePlanChanged();
              goToAccountSection('plan');
              return answer;
            } catch (err) {
              setRefundError(err.friendlyMessage || 'That didn’t work. Please try again.');
              return null;
            }
          },
          (next, answer) => (answer ? refundedText(answer.refunded) : null),
        ),
    });

  // Economy (24 Dec 2026, the user's wish), asked about first in PlanChoices: with extra maps paid
  // for, the plan line goes now and they carry on, on the interval they're paid on; else Stripe's
  // page cancels the subscription, which lasts to the end of the time paid for
  const changeToEconomy = () =>
    economyAtOnce(billing)
      ? act(() => changePlan({ plan: 'FREE', interval: billing.interval || interval }), 'Done: you’re on Economy, and your extra maps carry on.')
      : act(() => openBillingPortal({ flow: 'cancel' }));

  // A subscription that's running is on record
  const recorded = ['active', 'trialing'].includes(billing?.status);

  return (
    <div className='grid gap-4'>
      {/* One free trial per card (26 Dec 2026): free days on a card that had a free trial on another
          account were refused, so that's said instead of the thanks */}
      {billing?.trialRefused ? <InlineAlert tone='info'>{TRIAL_REFUSED_TEXT}</InlineAlert> : null}
      {/* Once the subscription is recorded (straight away, as the page asks Stripe for it), the
          thanks no longer says it's on its way (28 Dec 2026) */}
      {billingReturn === 'success' && !billing?.trialRefused && !refundDone ? (
        <InlineAlert tone='good'>
          {recorded
            ? 'Thank you: checkout went through, and it’s all in place below.'
            : 'Thank you: checkout went through. Your plan shows here as soon as Stripe confirms it, usually within a few seconds.'}
        </InlineAlert>
      ) : null}
      {billingReturn === 'trial' && !billing?.trialRefused && !refundDone ? (
        <InlineAlert tone='good'>
          Your free trial has started: nothing is charged until it ends, and we email you a week before.
          {recorded ? null : ' It shows here as soon as Stripe confirms it, usually within a few seconds.'}
        </InlineAlert>
      ) : null}
      {billingReturn === 'cancelled' ? <InlineAlert tone='info'>Checkout was cancelled, so nothing was charged.</InlineAlert> : null}

      {pending?.status === 'making' ? (
        <p role='status' className='text-sm'>
          Making your new map “{pending.body.name}”…
        </p>
      ) : null}
      {pending?.status === 'made' ? (
        <InlineAlert tone='good'>
          Your new map “{pending.map.name}” is ready.{' '}
          <AppLink to={mapPath(pending.map.id)} label='Open it' className='font-semibold underline' />
        </InlineAlert>
      ) : null}
      {pending?.status === 'waiting' ? (
        <div className='grid gap-2 justify-items-start'>
          <InlineAlert tone='info'>
            Stripe hasn’t confirmed the extra map yet, so “{pending.body.name}” isn’t made. Try again in a minute.
          </InlineAlert>
          <Button small quiet onClick={() => makePendingMap(pending.body)}>
            Make “{pending.body.name}” now
          </Button>
        </div>
      ) : null}
      {pending?.status === 'failed' ? <InlineAlert>{pending.error}</InlineAlert> : null}
      {pending?.status === 'cancelled' ? (
        <InlineAlert tone='info'>Your new map “{pending.body.name}” wasn’t made, as nothing was paid.</InlineAlert>
      ) : null}

      <InlineAlert>{loadError || error}</InlineAlert>
      {notice ? <InlineAlert tone='good'>{notice}</InlineAlert> : null}

      {!billing && !loadError ? (
        <PanelEmptyState busy shape='card' icon={<FaTicketAlt />} title='Loading your plan…' />
      ) : null}

      {billing ? (
        <div className={PARTS}>
          <PlanSummary billing={billing} />

          <section className='grid gap-4' aria-labelledby='change-plan-heading' data-plan-part='change'>
            <h3 id='change-plan-heading' className={PART_HEADING}>
              Change plan
            </h3>
            {billing.paymentsEnabled ? (
              <IntervalPicker
                name='plan-interval'
                legend='Pay monthly or yearly'
                value={interval}
                onChange={setChosenInterval}
                yearlyHint={plansMonthsFreeWords(billing)}
                disabled={busy}
                look='buttons'
              />
            ) : (
              <InlineAlert tone='info'>Payments aren’t set up yet.</InlineAlert>
            )}
            <PlanChoices billing={billing} interval={interval} busy={busy} onChoose={choosePlan} onTry={tryPlan} onEconomy={changeToEconomy} />
          </section>

          <ExtraMapsSummary
            billing={billing}
            lockedNames={lockedNames}
            interval={interval}
            busy={busy}
            onAdd={addExtraMap}
            onRemoveUnused={removeUnusedExtraMap}
          />

          {billing.status ? (
            <section aria-labelledby='manage-billing-heading' data-plan-part='billing'>
              <AccountRow
                id='billing'
                title='Billing'
                headingId='manage-billing-heading'
                action={
                  <Button small quiet busy={busy} disabled={!billing.paymentsEnabled} onClick={manageBilling}>
                    Manage billing
                  </Button>
                }
              >
                <p>Your card, invoices and cancelling are on Stripe’s billing page.</p>
              </AccountRow>
            </section>
          ) : null}

          {billing.refund ? (
            <section aria-labelledby='refund-plan-heading' data-plan-part='refund'>
              <AccountRow
                id='refund'
                title={REFUND_TITLE}
                headingId='refund-plan-heading'
                action={
                  <Button small danger busy={busy} disabled={!billing.paymentsEnabled} onClick={askRefund}>
                    {REFUND_BUTTON}
                  </Button>
                }
              >
                <p>{refundOfferText(billing.refund)}</p>
                {refundError ? <InlineAlert>{refundError}</InlineAlert> : null}
              </AccountRow>
            </section>
          ) : null}
        </div>
      ) : null}

      {modalOpen ? (
        <ConfirmModal
          header={modalContent.header}
          message={modalContent.message}
          confirmLabel={REFUND_BUTTON}
          danger
          onConfirm={handleModalConfirm}
          onClose={() => setModalOpen(false)}
        />
      ) : null}
    </div>
  );
}

export default AccountPlanSection;
