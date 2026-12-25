// Card views and the admin's results (utils/offerResults.js; docs/API.md, "Travel offers")
import { describe, expect, it } from 'vitest';
import {
  OFFER_SEEN_MAX_COUNT,
  OFFER_SEEN_MAX_ITEMS,
  RESULTS_MAX_DAYS,
  buildOfferResults,
  daysFrom,
  isRobotAgent,
  parseResultsRange,
  parseSeenOffers,
} from '../src/utils/offerResults.js';
import { daysSpanned } from '../src/utils/dates.js';

const A = '11111111-1111-4111-8111-111111111111';
const B = '22222222-2222-4222-8222-222222222222';

describe('parseSeenOffers', () => {
  it('adds repeats together, one row per offer and placement', () => {
    const parsed = parseSeenOffers({
      seen: [
        { offerId: A, placement: 'GALLERY' },
        { offerId: A, placement: 'GALLERY', count: 2 },
        { offerId: A, placement: 'SLIDESHOW' },
        { offerId: B, placement: 'COUNTRY_PAGE', count: 1 },
      ],
    });
    expect(parsed).toEqual({
      ok: true,
      rows: [
        { offerId: A, placement: 'GALLERY', count: 3 },
        { offerId: A, placement: 'SLIDESHOW', count: 1 },
        { offerId: B, placement: 'COUNTRY_PAGE', count: 1 },
      ],
    });
  });

  it('caps each row', () => {
    const parsed = parseSeenOffers({ seen: [{ offerId: A, placement: 'GALLERY', count: 15 }, { offerId: A, placement: 'GALLERY', count: 15 }] });
    expect(parsed.rows[0].count).toBe(OFFER_SEEN_MAX_COUNT);
  });

  it('refuses anything else', () => {
    const one = { offerId: A, placement: 'GALLERY' };
    for (const body of [
      undefined,
      {},
      { seen: [] },
      { seen: 'GALLERY' },
      { seen: Array(OFFER_SEEN_MAX_ITEMS + 1).fill(one) },
      { seen: [{ ...one, offerId: 'not-an-id' }] },
      { seen: [{ ...one, placement: 'POPUP' }] },
      { seen: [{ ...one, count: 0 }] },
      { seen: [{ ...one, count: 1.5 }] },
      { seen: [{ ...one, count: '2' }] },
      { seen: [one, null] },
    ]) {
      expect(parseSeenOffers(body)).toEqual({ ok: false });
    }
    expect(parseSeenOffers({ seen: Array(OFFER_SEEN_MAX_ITEMS).fill(one) }).ok).toBe(true);
  });
});

describe('isRobotAgent', () => {
  it('tells robots and headless browsers from people', () => {
    expect(isRobotAgent('Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)')).toBe(true);
    expect(isRobotAgent('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/131.0.0.0 Safari/537.36')).toBe(true);
    expect(isRobotAgent('facebookexternalhit/1.1')).toBe(true);
    expect(isRobotAgent('Mozilla/5.0 (Linux; Android 10; K) Chrome-Lighthouse')).toBe(true);
    expect(isRobotAgent('')).toBe(true);
    expect(isRobotAgent(undefined)).toBe(true);
    expect(isRobotAgent('Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1')).toBe(false);
    expect(isRobotAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')).toBe(false);
  });
});

describe('parseResultsRange', () => {
  const now = new Date('2026-12-19T15:00:00Z');

  it('is the last 30 days with today by default', () => {
    expect(parseResultsRange({}, now)).toEqual({ ok: true, from: '2026-11-20', to: '2026-12-19' });
    expect(parseResultsRange({ from: '', to: '' }, now)).toEqual({ ok: true, from: '2026-11-20', to: '2026-12-19' });
    expect(parseResultsRange({ to: '2026-06-30' }, now)).toEqual({ ok: true, from: '2026-06-01', to: '2026-06-30' });
  });

  it('takes a span of real days up to today, and at most the limit', () => {
    expect(parseResultsRange({ from: '2026-12-01', to: '2026-12-01' }, now)).toEqual({ ok: true, from: '2026-12-01', to: '2026-12-01' });
    expect(parseResultsRange({ from: '2025-11-15', to: '2026-12-19' }, now).ok).toBe(true);
    expect(daysSpanned('2025-11-15', '2026-12-19')).toBe(RESULTS_MAX_DAYS);
    for (const query of [
      { from: '2025-11-14', to: '2026-12-19' },
      { from: '2026-12-10', to: '2026-12-01' },
      { from: '2026-12-01', to: '2026-12-20' },
      { from: '2026-02-30', to: '2026-03-02' },
      { from: '2026-13-01' },
      { to: '2026-00-10' },
      { from: '1 Dec 2026' },
      { from: ['2026-12-01'] },
    ]) {
      expect(parseResultsRange(query, now)).toEqual({ ok: false });
    }
  });
});

describe('daysFrom', () => {
  it('lists every day, both ends counted', () => {
    expect(daysFrom('2026-12-30', '2027-01-02')).toEqual(['2026-12-30', '2026-12-31', '2027-01-01', '2027-01-02']);
    expect(daysFrom('2027-03-01', '2027-03-01')).toEqual(['2027-03-01']);
  });
});

describe('buildOfferResults', () => {
  const offers = [
    { id: A, key: 'a-stays', title: 'Stays in Japan' },
    { id: B, key: 'b-tours', title: 'Tours in Peru' },
  ];
  const row = (offerId, day, placement, count) => ({ offerId, day: new Date(`${day}T00:00:00Z`), placement, count });

  it('adds up the span: in all, by placement, by day and by offer, most seen first', () => {
    const results = buildOfferResults({
      offers,
      views: [
        row(A, '2026-12-01', 'GALLERY', 10),
        row(A, '2026-12-02', 'SLIDESHOW', 4),
        row(B, '2026-12-02', 'GALLERY', 30),
        // Before the span: not counted
        row(B, '2026-11-30', 'GALLERY', 99),
      ],
      clicks: [row(A, '2026-12-01', 'GALLERY', 2), row(B, '2026-12-03', 'TRAVEL_DESK', 1)],
      from: '2026-12-01',
      to: '2026-12-03',
    });

    expect(results.totals).toEqual({ views: 44, clicks: 3 });
    expect(results.byPlacement).toEqual([
      { placement: 'GALLERY', views: 40, clicks: 2 },
      { placement: 'SLIDESHOW', views: 4, clicks: 0 },
      { placement: 'COUNTRY_PAGE', views: 0, clicks: 0 },
      { placement: 'TRAVEL_DESK', views: 0, clicks: 1 },
      { placement: 'PRINT', views: 0, clicks: 0 },
    ]);
    expect(results.byDay).toEqual([
      { day: '2026-12-01', views: 10, clicks: 2 },
      { day: '2026-12-02', views: 34, clicks: 0 },
      { day: '2026-12-03', views: 0, clicks: 1 },
    ]);
    expect(results.offers.map((o) => o.key)).toEqual(['b-tours', 'a-stays']);
    expect(results.offers[1]).toMatchObject({
      views: 14,
      clicks: 2,
      byPlacement: { GALLERY: { views: 10, clicks: 2 }, SLIDESHOW: { views: 4, clicks: 0 } },
      byDay: [
        { day: '2026-12-01', views: 10, clicks: 2 },
        { day: '2026-12-02', views: 4, clicks: 0 },
      ],
    });
  });

  it('lists an offer with nothing counted, with noughts', () => {
    const results = buildOfferResults({ offers, from: '2026-12-01', to: '2026-12-01' });
    expect(results.offers).toHaveLength(2);
    expect(results.offers[0]).toMatchObject({ views: 0, clicks: 0, byPlacement: {}, byDay: [] });
    expect(results.byDay).toEqual([{ day: '2026-12-01', views: 0, clicks: 0 }]);
  });
});
