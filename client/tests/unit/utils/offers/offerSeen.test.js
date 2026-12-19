// Counting the offer cards seen (utils/offers/offerSeen.js): the counts wait, then go together
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('@/api/offersApi', () => ({ reportOffersSeen: vi.fn(() => Promise.resolve(true)) }));

const { reportOffersSeen } = await import('@/api/offersApi');
const { FLUSH_MS, flushOffersSeen, noteOfferSeen, offersSeenWaiting, resetOffersSeen } = await import('@/utils/offers/offerSeen');

const id = (n) => `0ffe0000-0000-4000-8000-${String(n).padStart(12, '0')}`;

beforeEach(() => {
  vi.useFakeTimers();
  reportOffersSeen.mockClear();
});
afterEach(() => {
  resetOffersSeen();
  vi.useRealTimers();
});

describe('noteOfferSeen', () => {
  it('adds up the same card in the same place, and sends them all after a while', () => {
    noteOfferSeen(id(1), 'GALLERY');
    noteOfferSeen(id(1), 'GALLERY');
    noteOfferSeen(id(1), 'TRAVEL_DESK');
    expect(offersSeenWaiting()).toEqual([
      { offerId: id(1), placement: 'GALLERY', count: 2 },
      { offerId: id(1), placement: 'TRAVEL_DESK', count: 1 },
    ]);
    expect(reportOffersSeen).not.toHaveBeenCalled();
    vi.advanceTimersByTime(FLUSH_MS);
    expect(reportOffersSeen).toHaveBeenCalledTimes(1);
    expect(reportOffersSeen.mock.calls[0][0]).toHaveLength(2);
    expect(offersSeenWaiting()).toEqual([]);
  });

  it('never counts a card more than the API takes, or a place that isn’t one', () => {
    for (let i = 0; i < 30; i += 1) noteOfferSeen(id(2), 'SLIDESHOW');
    noteOfferSeen(id(2), 'BANNER');
    noteOfferSeen(null, 'GALLERY');
    expect(offersSeenWaiting()).toEqual([{ offerId: id(2), placement: 'SLIDESHOW', count: 20 }]);
  });

  it('sends at once when 50 cards are waiting', () => {
    for (let n = 1; n <= 50; n += 1) noteOfferSeen(id(n), 'GALLERY');
    expect(reportOffersSeen).toHaveBeenCalledTimes(1);
    expect(reportOffersSeen.mock.calls[0][0]).toHaveLength(50);
  });

  it('sends what’s waiting when the page is hidden, and nothing when nothing is', () => {
    noteOfferSeen(id(3), 'PRINT');
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
    document.dispatchEvent(new Event('visibilitychange'));
    delete document.visibilityState;
    expect(reportOffersSeen).toHaveBeenCalledWith([{ offerId: id(3), placement: 'PRINT', count: 1 }]);
    expect(flushOffersSeen()).toBeNull();
    expect(reportOffersSeen).toHaveBeenCalledTimes(1);
  });
});
