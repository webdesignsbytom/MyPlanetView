import { beforeEach, describe, expect, it, vi } from 'vitest';
import { trackEvent, trackEventLater } from '@/utils/analytics/initGA';
import {
  ANALYTICS_EVENTS,
  achievementIdOf,
  trackAddedToHomeScreen,
  trackBadgeEarned,
  trackCheckoutPaid,
  trackCheckoutStarted,
  trackCountriesMarked,
  trackDailyFinished,
  trackDailyStarted,
  trackGiftRedeemed,
  trackGroupJoined,
  trackKeepsakeMade,
  trackLandmarkMarked,
  trackCapitalMarked,
  trackChallengeProof,
  trackBucketTicked,
  trackLogin,
  trackMapSetUp,
  trackModelCardOpened,
  trackPhotosUploaded,
  trackShare,
  trackSignUp,
  trackTrialCheckout,
  trackTrialReturned,
  trackTrialStarted,
  trackUpgradeChosen,
  trackUpgradeShown,
} from '@/utils/analytics/siteActions';

vi.mock('@/utils/analytics/initGA', () => ({ trackEvent: vi.fn(), trackEventLater: vi.fn() }));

beforeEach(() => {
  vi.clearAllMocks();
  sessionStorage.clear();
});

// The things analytics counts (the audit, 26 Nov 2026): GA4's names, nothing about who or where
describe('analytics events', () => {
  it('uses GA4’s own names where one fits', () => {
    expect(ANALYTICS_EVENTS).toEqual({
      signUp: 'sign_up',
      login: 'login',
      mapSetUp: 'map_set_up',
      makeKeepsake: 'make_keepsake',
      joinGroup: 'join_group',
      unlockAchievement: 'unlock_achievement',
      markCapital: 'mark_capital',
      tickBucketList: 'tick_bucket_list',
      postScore: 'post_score',
      markLandmark: 'mark_landmark',
      redeemGift: 'redeem_gift',
      addToHomeScreen: 'add_to_home_screen',
      selectContent: 'select_content',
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
      pageSpeed: 'web_vital',
    });
  });

  // Friends challenges (20 Dec 2026, job 23): a result or a thing ticked, what the challenge
  // counts only, never the challenge or the photo
  it('counts a challenge’s result added, by what it counts alone', () => {
    trackChallengeProof('CHECKLIST');
    expect(trackEvent).toHaveBeenLastCalledWith('post_score', { content_type: 'checklist' });
    trackChallengeProof('OWN_RESULTS');
    expect(trackEvent).toHaveBeenLastCalledWith('post_score', { content_type: 'own_results' });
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
    // Monthly or yearly when it's known (HISTORY.md job 21)
    trackTrialStarted('REGULAR', 'account', 'YEAR');
    expect(trackEvent).toHaveBeenLastCalledWith('start_trial', { plan: 'Business', method: 'account', interval: 'YEAR' });
  });

  // A trial takes a card (7 Dec 2026): counted once back from Stripe's Checkout, never on leaving
  it('a trial through Checkout counts as started once back, once', () => {
    trackTrialCheckout('REGULAR', 'pricing', 'MONTH');
    expect(trackEvent).not.toHaveBeenCalled();
    trackTrialReturned();
    expect(trackEvent).toHaveBeenCalledWith('start_trial', { plan: 'Business', method: 'pricing', interval: 'MONTH' });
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
    trackCheckoutStarted({ item: 'plan', plan: 'PREMIUM', interval: 'YEAR', pence: 9900, currency: 'GBP' });
    expect(trackEvent).toHaveBeenLastCalledWith('begin_checkout', { currency: 'GBP', value: 99, item: 'plan', plan: 'First Class', interval: 'YEAR' });
    trackCheckoutPaid('gift');
    // Another item's return: nothing, and the plan's is forgotten too
    expect(trackEvent).toHaveBeenCalledTimes(1);

    trackCheckoutStarted({ item: 'gift', plan: 'REGULAR', interval: 'YEAR', pence: 4900, currency: 'gbp' });
    trackCheckoutPaid('gift');
    expect(trackEvent).toHaveBeenLastCalledWith('purchase', { currency: 'GBP', value: 49, item: 'gift', plan: 'Business', interval: 'YEAR' });
    trackCheckoutPaid('gift');
    expect(trackEvent).toHaveBeenCalledTimes(3);
  });

  // The print shop (11 Dec 2026, HISTORY.md job 20): a print's checkout, with no plan
  it('a print’s checkout carries its price and nothing of what was printed', () => {
    trackCheckoutStarted({ item: 'print', pence: 3158, currency: 'gbp' });
    expect(trackEvent).toHaveBeenLastCalledWith('begin_checkout', { currency: 'GBP', value: 31.58, item: 'print' });
    trackCheckoutPaid('print');
    expect(trackEvent).toHaveBeenLastCalledWith('purchase', { currency: 'GBP', value: 31.58, item: 'print' });
  });

  it('a return with nothing started sends nothing', () => {
    trackCheckoutPaid('plan');
    expect(trackEvent).not.toHaveBeenCalled();
  });

  // Job 4 (9 Dec 2026): the checkout's currency is the prices' own (job 5, 19 Dec 2026: every caller says it)
  it('a checkout carries the currency its price is in, the purchase too', () => {
    trackCheckoutStarted({ item: 'plan', plan: 'REGULAR', interval: 'MONTH', pence: 399, currency: 'usd' });
    expect(trackEvent).toHaveBeenLastCalledWith('begin_checkout', { currency: 'USD', value: 3.99, item: 'plan', plan: 'Business', interval: 'MONTH' });
    trackCheckoutPaid('plan');
    expect(trackEvent).toHaveBeenLastCalledWith('purchase', { currency: 'USD', value: 3.99, item: 'plan', plan: 'Business', interval: 'MONTH' });
    // None, or something that isn't a currency: the site's default, US dollars
    trackCheckoutStarted({ item: 'plan', plan: 'REGULAR', interval: 'MONTH', pence: 499, currency: 'pounds' });
    expect(trackEvent).toHaveBeenLastCalledWith('begin_checkout', expect.objectContaining({ currency: 'USD' }));
    trackCheckoutStarted({ item: 'plan', plan: 'REGULAR', interval: 'MONTH', pence: 499 });
    expect(trackEvent).toHaveBeenLastCalledWith('begin_checkout', expect.objectContaining({ currency: 'USD' }));
  });
});

// Job 4 (9 Dec 2026): nine more events, each with nothing that says who or where
describe('the steps after signing up', () => {
  it('counts signing in and a map set up, and who the map is for', () => {
    trackLogin();
    expect(trackEvent).toHaveBeenLastCalledWith('login', { method: 'email' });
    trackMapSetUp('COUPLE');
    expect(trackEvent).toHaveBeenLastCalledWith('map_set_up', { group_type: 'couple' });
    trackMapSetUp('FAMILY');
    expect(trackEvent).toHaveBeenLastCalledWith('map_set_up', { group_type: 'family' });
  });

  it('counts a keepsake made by its kind, and nothing it doesn’t know', () => {
    for (const kind of ['poster', 'postcard', 'slideshow', 'guess_game', 'video']) {
      trackKeepsakeMade(kind);
      expect(trackEvent).toHaveBeenLastCalledWith('make_keepsake', { content_type: kind });
    }
    trackKeepsakeMade('Paris photos');
    expect(trackEvent).toHaveBeenCalledTimes(5);
  });

  it('counts joining from a page with a code in its address on the page after, by its kind only', () => {
    for (const kind of ['challenge', 'vs', 'map', 'trip']) {
      trackGroupJoined(kind);
      expect(trackEventLater).toHaveBeenLastCalledWith('join_group', { content_type: kind });
    }
    trackGroupJoined('CHA2-YR5R-DTRP');
    expect(trackEventLater).toHaveBeenCalledTimes(4);
    expect(trackEvent).not.toHaveBeenCalled();
  });

  it('counts a gift redeemed on the page after, with its plan', () => {
    trackGiftRedeemed('PREMIUM');
    expect(trackEventLater).toHaveBeenLastCalledWith('redeem_gift', { plan: 'First Class' });
    expect(trackEvent).not.toHaveBeenCalled();
  });

  it('counts a badge earned, a country collection’s medal without its country', () => {
    expect(achievementIdOf('countries-10')).toBe('countries-10');
    expect(achievementIdOf('collect-IT-gold')).toBe('collect-gold');
    expect(achievementIdOf('collect-XE-bronze')).toBe('collect-bronze');
    trackBadgeEarned('continents-all');
    expect(trackEvent).toHaveBeenLastCalledWith('unlock_achievement', { achievement_id: 'continents-all' });
    trackBadgeEarned('collect-MT-silver');
    expect(trackEvent).toHaveBeenLastCalledWith('unlock_achievement', { achievement_id: 'collect-silver' });
    expect(JSON.stringify(trackEvent.mock.calls)).not.toContain('MT');
  });

  it('counts a landmark marked by how, a model’s card opened and the site added to the home screen, never which', () => {
    trackLandmarkMarked('tick');
    expect(trackEvent).toHaveBeenLastCalledWith('mark_landmark', { method: 'tick' });
    trackLandmarkMarked('photo');
    expect(trackEvent).toHaveBeenLastCalledWith('mark_landmark', { method: 'photo' });
    // A capital city ticked (job 19), by a box or from the photos' suggestions
    trackCapitalMarked('tick');
    expect(trackEvent).toHaveBeenLastCalledWith('mark_capital', { method: 'tick' });
    trackCapitalMarked('photos');
    expect(trackEvent).toHaveBeenLastCalledWith('mark_capital', { method: 'photos' });
    // Something on a bucket list ticked off: the list's numbers, never which thing
    trackBucketTicked({ done: 3, items: 8 });
    expect(trackEvent).toHaveBeenLastCalledWith('tick_bucket_list', { done: 3, items: 8 });
    trackBucketTicked({});
    expect(trackEvent).toHaveBeenLastCalledWith('tick_bucket_list', {});
    trackModelCardOpened();
    expect(trackEvent).toHaveBeenLastCalledWith('select_content', { content_type: 'landmark_model' });
    trackAddedToHomeScreen();
    expect(trackEvent).toHaveBeenLastCalledWith('add_to_home_screen');
  });
});
