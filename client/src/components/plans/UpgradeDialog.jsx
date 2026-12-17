import React, { useEffect, useState } from 'react';
import { createPortal } from 'react-dom';
// Api
import { getBilling, startCheckout, startTrial } from '@/api/plansApi';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Constants
import { ACCOUNT_PAGE_URL, PRICING_PAGE_URL } from '@/utils/constants/routes';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import AppLink from '@/components/common/AppLink';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
// Utils
import { isTopPlan } from '@/utils/constants/plans';
import { billingFrom, choicePrice, dealApplies, goToUrl, hasSubscription, planPrice, priceText } from '@/utils/plans/billing';
import { DEAL_NAME, dealNoteText } from '@/utils/plans/dealOffers';
import { FOUNDING_NAME, FOUNDING_PROMISE, hasFoundingPrice, placesLeftText } from '@/utils/plans/foundingPlaces';
import { trialDaysFor, trialPromiseText, trialStartedText, tryLabel } from '@/utils/plans/trials';
import { ECONOMY_MAP_TEXT, TOP_PLAN_TEXT, askOwnerText, upgradeChoices, upgradeWords } from '@/utils/plans/upgradeReasons';
import { announcePlanChanged } from '@/utils/plans/planEvents';
import { trackCheckoutStarted, trackTrialCheckout, trackTrialStarted, trackUpgradeChosen, trackUpgradeShown } from '@/utils/analytics/siteActions';

const LINK_CLASS = 'font-semibold underline underline-offset-2';

/**
 * A plan's limit, hit (docs/API.md "Map limits"; 7 Dec 2026, the user's wish): what was hit,
 * then what each higher plan gives for it, its price, and its buttons: "Try Business free" (a
 * 30-day trial with a card, through Stripe's Checkout, or at once for a Business member trying
 * First Class: docs/API.md "Free trials") and "Choose Business" (Stripe's Checkout,
 * or the account page when there's a subscription to change). `reason`: `{ limit, used, max,
 * place, message }` and the map's `{ mapPlan, tier, isOwner, ownerName }`, or `account: true`
 * for the account's own limit (a postcard's front). Someone who isn't the map's owner is told to
 * ask them, as a map's plan is its owner's; one of the free Economy maps is told how to move it
 * onto the plan; First Class gets the words alone. While the founding members' price applies to
 * the account (GET /billing's `founding.applies`: docs/API.md "Founding members' price"), each
 * plan shows it, the usual price struck through, and how many places are left; a special offer
 * the account was sent (GET /billing's `deal`, JOBS.md job 22) the same way, with its last day.
 */
function UpgradeDialog({ reason, onClose }) {
  const { user } = useAuth();
  const { limit, account = false } = reason;
  const owner = account || reason.isOwner;
  const economyMap = !account && reason.tier === 'ECONOMY';
  const words = upgradeWords(limit, reason);
  const [billing, setBilling] = useState(null);
  const [loadError, setLoadError] = useState(null);
  const [busy, setBusy] = useState(null);
  const [error, setError] = useState(null);
  const [started, setStarted] = useState(null);
  const wantsBilling = Boolean(user) && owner && !economyMap;

  useEffect(() => {
    trackUpgradeShown(limit);
  }, [limit]);

  useEffect(() => {
    if (!wantsBilling) return undefined;
    let alive = true;
    getBilling()
      .then((loaded) => alive && setBilling(loaded))
      .catch((err) => alive && setLoadError(err.friendlyMessage || 'Your plan could not be loaded.'));
    return () => {
      alive = false;
    };
  }, [wantsBilling]);

  // The plan the limit is of: the map's (its owner's on their main map and paid ones), or the
  // account's own
  const current = account ? billing?.plan : reason.mapPlan || billing?.plan;
  // Once the account's plan is in: which trials it may start, and whether it pays already
  const choices = wantsBilling && billing && current ? upgradeChoices(limit, current) : [];
  const subscribed = hasSubscription(billing);
  // The founding members' price, when the account's next plan would be at it
  const founding = billing?.founding?.applies ? billing.founding : null;
  // A special offer (JOBS.md job 22), when it's what the next plan would be at
  const deal = dealApplies(billing) ? billing.deal : null;

  const tryPlan = async (planId) => {
    trackUpgradeChosen(limit, 'try', planId);
    setBusy(`try-${planId}`);
    setError(null);
    try {
      const answer = await startTrial(planId, 'MONTH');
      // To Stripe's Checkout for the card; a Business member's subscription moved at once
      if (answer?.url) {
        trackTrialCheckout(planId, 'dialog');
        goToUrl(answer.url);
        return;
      }
      trackTrialStarted(planId, 'dialog');
      announcePlanChanged();
      setStarted(billingFrom(answer)?.trial || { plan: planId });
      setBusy(null);
    } catch (err) {
      setError(err.friendlyMessage || 'The trial couldn’t be started.');
      setBusy(null);
    }
  };

  const choosePlan = async (planId) => {
    trackUpgradeChosen(limit, 'choose', planId);
    setBusy(`choose-${planId}`);
    setError(null);
    try {
      const answer = await startCheckout({ plan: planId, interval: 'MONTH' });
      if (answer?.url) {
        trackCheckoutStarted({ item: 'plan', plan: planId, interval: 'MONTH', pence: choicePrice(billing, planId, 'MONTH'), currency: billing?.prices?.currency });
        goToUrl(answer.url);
        return;
      }
      setBusy(null);
    } catch (err) {
      setError(err.friendlyMessage || 'Checkout couldn’t be started.');
      setBusy(null);
    }
  };

  return createPortal(
    <Modal title={words.title} onClose={onClose}>
      <div className='grid gap-4' data-upgrade-dialog={limit}>
        {words.detail ? <p className='font-semibold'>{words.detail}</p> : null}

        {started ? (
          <InlineAlert tone='good'>{trialStartedText(started)}</InlineAlert>
        ) : (
          <>
            <p className='text-sm'>{words.why}</p>

            {!owner ? <p data-upgrade-ask-owner>{askOwnerText(reason.ownerName)}</p> : null}
            {owner && economyMap ? <p data-upgrade-economy-map>{ECONOMY_MAP_TEXT}</p> : null}
            {wantsBilling && billing && !choices.length && isTopPlan(current) ? <p data-upgrade-top>{TOP_PLAN_TEXT}</p> : null}

            <InlineAlert>{loadError || error}</InlineAlert>
            {wantsBilling && !billing && !loadError ? (
              <div className='grid place-items-center py-4' role='status'>
                <LoadingSpinner md />
                <span className='sr-only'>Loading your plan…</span>
              </div>
            ) : null}

            {choices.length && founding ? (
              <p className='text-sm' data-founding-offer={hasFoundingPrice(founding) ? 'member' : founding.left}>
                <strong className='font-semibold'>
                  {hasFoundingPrice(founding) ? `${FOUNDING_NAME}: yours on any plan` : `${FOUNDING_NAME}: ${placesLeftText(founding)}`}.
                </strong>{' '}
                {FOUNDING_PROMISE}
              </p>
            ) : choices.length && deal ? (
              <p className='text-sm' data-deal-offer={deal.percentOff}>
                <strong className='font-semibold'>{DEAL_NAME}:</strong> {dealNoteText(deal)}
              </p>
            ) : null}
            {choices.length ? (
              <ul className='grid gap-3 sm:grid-cols-2' aria-label='Plans that give more'>
                {choices.map((choice) => {
                  const canTry = Boolean(billing?.paymentsEnabled && billing?.trials?.includes(choice.plan));
                  return (
                    <li
                      key={choice.plan}
                      data-upgrade-plan={choice.plan}
                      className='ticket-edge grid content-between gap-3 rounded-lg p-4'
                    >
                      <span className='grid gap-1'>
                        <span className='font-travel text-lg uppercase leading-tight tracking-wide'>{choice.name}</span>
                        <span className='text-sm'>{choice.gives[0].toUpperCase() + choice.gives.slice(1)}.</span>
                        {founding || deal ? (
                          <span className='text-sm' data-founding-price={founding ? choice.plan : undefined} data-deal-price={founding ? undefined : choice.plan}>
                            <s className='opacity-70' aria-hidden='true'>
                              {priceText(planPrice(billing, choice.plan, 'MONTH'), 'MONTH')}
                            </s>{' '}
                            <strong className='font-semibold'>{priceText(choicePrice(billing, choice.plan, 'MONTH'), 'MONTH')}</strong>
                            <span className='sr-only'>, usually {priceText(planPrice(billing, choice.plan, 'MONTH'), 'MONTH')}</span>
                          </span>
                        ) : (
                          <span className='text-sm opacity-80'>{priceText(planPrice(billing, choice.plan, 'MONTH'), 'MONTH')}</span>
                        )}
                      </span>
                      <span className='grid gap-2'>
                        {canTry ? (
                          <Button busy={busy === `try-${choice.plan}`} disabled={Boolean(busy)} onClick={() => tryPlan(choice.plan)}>
                            {tryLabel(choice.plan)}
                          </Button>
                        ) : null}
                        {!billing?.paymentsEnabled ? null : subscribed ? (
                          <AppLink
                            to={`${ACCOUNT_PAGE_URL}#account-plan-heading`}
                            label={`Choose ${choice.name}`}
                            onClick={() => {
                              trackUpgradeChosen(limit, 'choose', choice.plan);
                              onClose();
                            }}
                            className={`${canTry ? 'btn-paper' : 'btn-poster'} text-center`}
                          />
                        ) : (
                          <Button
                            quiet={canTry}
                            busy={busy === `choose-${choice.plan}`}
                            disabled={Boolean(busy)}
                            onClick={() => choosePlan(choice.plan)}
                          >
                            {`Choose ${choice.name}`}
                          </Button>
                        )}
                      </span>
                    </li>
                  );
                })}
              </ul>
            ) : null}
            {billing?.paymentsEnabled && choices.some((c) => billing?.trials?.includes(c.plan)) ? <p className='text-xs opacity-80'>{trialPromiseText(trialDaysFor(billing))}</p> : null}
          </>
        )}

        <div className='grid grid-row items-center justify-between gap-3'>
          <AppLink
            to={PRICING_PAGE_URL}
            label='Compare the plans'
            onClick={() => {
              trackUpgradeChosen(limit, 'compare');
              onClose();
            }}
            className={LINK_CLASS}
          />
          <Button quiet={!started} onClick={onClose}>
            {started ? 'Carry on' : 'Not now'}
          </Button>
        </div>
      </div>
    </Modal>,
    document.body,
  );
}

export default UpgradeDialog;
