import { beforeEach, describe, expect, it, vi } from 'vitest';
import { trackEvent } from '@/utils/analytics/initGA';
import {
  ANALYTICS_EVENTS,
  trackCheckoutPaid,
  trackCheckoutStarted,
  trackCountriesMarked,
  trackDailyFinished,
  trackDailyStarted,
  trackPhotosUploaded,
  trackShare,
  trackSignUp,
  trackTrialCheckout,
  trackTrialReturned,
  trackTrialStarted,
  trackUpgradeChosen,
  trackUpgradeShown,
} from '@/utils/analytics/siteActions';

vi.mock('@/utils/analytics/initGA', () => ({ trackEvent: vi.fn() }));

beforeEach(() => {
  vi.clearAllMocks();
  sessionStorage.clear();
});

// The things analytics counts (the audit, 26 Nov 2026): GA4's names, nothing about who or where
describe('analytics events', () => {
  it('uses GA4’s own names where one fits', () => {
    expect(ANALYTICS_EVENTS).toEqual({
      signUp: 'sign_up',
      markCountry: 'mark_country',
      uploadPhotos: 'upload_photos',
      share: 'share',
      beginCheckout: 'begin_checkout',
      purchase: 'purchase',
      viewPromotion: 'view_promotion',
      selectPromotion: 'select_promotion',
      startTrial: 'start_trial',
      levelStart: 'level_start',
      levelEnd: 'level_end',
    });
  });

  // The daily landmark (9 Dec 2026, job 16): a play and a finish, never the landmark or a guess
  it('counts the daily landmark played and finished, and nothing about which', () => {
    trackDailyStarted();
    expect(trackEvent).toHaveBeenLastCalledWith('level_start', { level_name: 'daily_landmark' });
    trackDailyFinished({ won: true, guesses: 3 });
    expect(trackEvent).toHaveBeenLastCalledWith('level_end', { level_name: 'daily_landmark', success: true, guesses: 3 });
    trackDailyFinished({ won: false, guesses: 6 });
    expect(trackEvent).toHaveBeenLastCalledWith('level_end', { level_name: 'daily_landmark', success: false, guesses: 6 });
  });

  // The upgrade dialog and free trials (7 Dec 2026): which limit, never the place; the plan by name
  it('counts the upgrade dialog shown and chosen, and a trial started', () => {
    trackUpgradeShown('photosPerCountry');
    expect(trackEvent).toHaveBeenLastCalledWith('view_promotion', { promotion_id: 'photosPerCountry', promotion_name: 'upgrade' });
    trackUpgradeChosen('photosPerCountry', 'try', 'REGULAR');
    expect(trackEvent).toHaveBeenLastCalledWith('select_promotion', expect.objectContaining({ promotion_id: 'photosPerCountry', promotion_name: 'upgrade', creative_slot: 'try' }));
    trackUpgradeChosen('videos', 'compare');
    expect(trackEvent).toHaveBeenLastCalledWith('select_promotion', expect.objectContaining({ promotion_id: 'videos', creative_slot: 'compare' }));
    trackTrialStarted('PREMIUM', 'dialog');
    expect(trackEvent).toHaveBeenLastCalledWith('start_trial', { plan: 'First Class', method: 'dialog' });
  });

  // A trial takes a card (7 Dec 2026): counted once back from Stripe's Checkout, never on leaving
  it('a trial through Checkout counts as started once back, once', () => {
    trackTrialCheckout('REGULAR', 'pricing');
    expect(trackEvent).not.toHaveBeenCalled();
    trackTrialReturned();
    expect(trackEvent).toHaveBeenCalledWith('start_trial', { plan: 'Business', method: 'pricing' });
    trackTrialReturned();
    expect(trackEvent).toHaveBeenCalledTimes(1);
    sessionStorage.setItem('mpv:trialCheckout', '{broken');
    trackTrialReturned();
    expect(trackEvent).toHaveBeenCalledTimes(1);
  });

  it('counts sign-ups, countries marked, uploads and shares, with no ids or places', () => {
    trackSignUp();
    expect(trackEvent).toHaveBeenLastCalledWith('sign_up', { method: 'email' });
    trackCountriesMarked({ status: 'LIVED' });
    expect(trackEvent).toHaveBeenLastCalledWith('mark_country', { status: 'lived', count: 1, method: 'one' });
    trackCountriesMarked({ status: 'VISITED', count: 14, method: 'quick_fill' });
    expect(trackEvent).toHaveBeenLastCalledWith('mark_country', { status: 'visited', count: 14, method: 'quick_fill' });
    trackPhotosUploaded(6);
    expect(trackEvent).toHaveBeenLastCalledWith('upload_photos', { count: 6 });
    trackShare({ method: 'invite', contentType: 'trip' });
    expect(trackEvent).toHaveBeenLastCalledWith('share', { method: 'invite', content_type: 'trip' });
  });

  it('a checkout started, then its purchase once on the way back', () => {
    trackCheckoutStarted({ item: 'plan', plan: 'PREMIUM', interval: 'YEAR', pence: 9900 });
    expect(trackEvent).toHaveBeenLastCalledWith('begin_checkout', { currency: 'GBP', value: 99, item: 'plan', plan: 'First Class', interval: 'YEAR' });
    trackCheckoutPaid('gift');
    // Another item's return: nothing, and the plan's is forgotten too
    expect(trackEvent).toHaveBeenCalledTimes(1);

    trackCheckoutStarted({ item: 'gift', plan: 'REGULAR', interval: 'YEAR', pence: 4900 });
    trackCheckoutPaid('gift');
    expect(trackEvent).toHaveBeenLastCalledWith('purchase', { currency: 'GBP', value: 49, item: 'gift', plan: 'Business', interval: 'YEAR' });
    trackCheckoutPaid('gift');
    expect(trackEvent).toHaveBeenCalledTimes(3);
  });

  it('a return with nothing started sends nothing', () => {
    trackCheckoutPaid('plan');
    expect(trackEvent).not.toHaveBeenCalled();
  });
});
