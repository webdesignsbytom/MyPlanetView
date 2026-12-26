// @vitest-environment node
// Special offers for free members (src/utils/plans/dealOffers.js; HISTORY.md job 22): the rules are
// the server's (server/src/utils/dealOffers.js), compared here; the words are the site's.
import { describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/dealOffers.js';
import {
  DEAL_DAYS,
  DEAL_NAME,
  DEAL_PERCENT_OFF,
  dealEndsAt,
  dealKeptText,
  dealLastDay,
  dealNoteText,
  dealPrice,
  dealPricePence,
  dealPriceWords,
  dealPricesView,
  dealTagWords,
  dealView,
  dealWhat,
  isRunningDeal,
} from '@/utils/plans/dealOffers';
import { choicePrice, currentPrice, dealApplies } from '@/utils/plans/billing';

const NOW = new Date('2027-03-10T12:00:00Z');
const DAY = 24 * 60 * 60 * 1000;
const OFFER = { id: 'deal-1', percentOff: 25, sentAt: NOW, endsAt: dealEndsAt(NOW), takenAt: null };

describe('the rules, as the server’s', () => {
  it('the same offer, prices and days', () => {
    expect([DEAL_PERCENT_OFF, DEAL_DAYS]).toEqual([server.DEAL_PERCENT_OFF, server.DEAL_DAYS]);
    expect(dealPricesView()).toEqual(server.dealPricesView());
    expect(dealPricesView(40)).toEqual(server.dealPricesView(40));
    for (const plan of ['REGULAR', 'PREMIUM']) {
      for (const interval of ['MONTH', 'YEAR']) expect(dealPricePence(plan, interval)).toBe(server.dealPricePence(plan, interval));
    }
    for (const at of [NOW, new Date('2027-12-31T23:59:59Z'), new Date('2028-02-28T00:00:00Z')]) expect(dealEndsAt(at)).toEqual(server.dealEndsAt(at));
  });

  it('the same running offer and view', () => {
    for (const offer of [OFFER, { ...OFFER, takenAt: NOW }, { ...OFFER, endsAt: new Date(NOW.getTime() - 1) }, null]) {
      expect(isRunningDeal(offer, NOW)).toBe(server.isRunningDeal(offer, NOW));
      expect(dealView(offer, NOW)).toEqual(server.dealView(offer, NOW));
    }
  });
});

describe('the words', () => {
  const deal = dealView(OFFER, NOW);

  it('say what it is and its last day, as the email does', () => {
    expect(dealLastDay(deal)).toBe('Tuesday 16 March');
    expect(server.dealEmailWords({ endsAt: deal.endsAt }).endsText).toBe('The offer ends on Tuesday 16 March.');
    expect(dealWhat(deal)).toBe('25% off Business or First Class, for as long as you keep it');
    expect(dealNoteText(deal)).toBe('25% off Business or First Class, for as long as you keep it. Until Tuesday 16 March.');
    expect(dealTagWords(deal)).toEqual({ title: '25% off, just for you', text: 'Business or First Class, for as long as you keep it. Until Tuesday 16 March.' });
    expect(DEAL_NAME).toBe('Your special offer');
    expect(dealPriceWords(deal, 'PREMIUM', 'YEAR', 'GBP')).toBe('£47.99 a year, usually £63.99');
    expect(dealKeptText({ percentOff: 25 })).toBe('Special offer: 25% off your plan, for as long as you keep paying.');
  });

  it('a plan’s price is the server’s, else worked out', () => {
    // The server’s, in its own currency
    expect(dealPrice(deal, 'REGULAR', 'MONTH')).toBe(599);
    expect(dealPrice(deal, 'REGULAR', 'MONTH', 'USD')).toBe(599);
    // Another currency: worked out
    expect(dealPrice(deal, 'REGULAR', 'MONTH', 'GBP')).toBe(449);
    expect(dealPrice({ percentOff: 25 }, 'PREMIUM', 'MONTH', 'GBP')).toBe(599);
    // None for Economy: the usual price stands (choicePrice)
    expect(dealPrice(deal, 'FREE', 'MONTH')).toBeNull();
  });
});

describe('the prices the account page uses', () => {
  const deal = dealView(OFFER, NOW);
  const FREE = { plan: 'FREE', currency: 'GBP', prices: null, founding: null, deal: null };

  it('a running offer prices the next plan, unless the founding price does', () => {
    expect(choicePrice(FREE, 'REGULAR', 'MONTH')).toBe(599);
    expect(choicePrice({ ...FREE, deal }, 'REGULAR', 'MONTH')).toBe(449);
    expect(choicePrice({ ...FREE, deal }, 'PREMIUM', 'YEAR')).toBe(4799);
    expect(dealApplies({ ...FREE, deal })).toBe(true);
    const founding = { applies: true, prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };
    expect(dealApplies({ ...FREE, deal, founding })).toBe(false);
    expect(choicePrice({ ...FREE, deal, founding }, 'REGULAR', 'MONTH')).toBe(449);
  });

  it('an offer the subscription took is the price paid', () => {
    const paying = { plan: 'PREMIUM', interval: 'YEAR', currency: 'GBP', founding: null, dealKept: { percentOff: 25, since: NOW.toISOString() } };
    expect(currentPrice(paying)).toBe(4799);
    expect(currentPrice({ ...paying, dealKept: null })).toBe(6399);
    expect(currentPrice({ ...paying, interval: 'MONTH' })).toBe(599);
  });

  it('ends at the end of its seventh day', () => {
    expect(dealView(OFFER, new Date(OFFER.endsAt.getTime() - 1))).not.toBeNull();
    expect(dealView(OFFER, new Date(NOW.getTime() + 7 * DAY))).toBeNull();
  });
});
