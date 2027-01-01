// The admin's offer results page's words, spans and spreadsheets (utils/offers/offerResultsView.js)
import { describe, expect, it } from 'vitest';
import {
  RESULT_PERIODS,
  clickRate,
  daysCsv,
  offersWithResults,
  periodRange,
  resultsCsv,
  resultsCsvName,
  spanWords,
  viewsWord,
} from '@/utils/offers/offerResultsView';

describe('the offer results page', () => {
  it('offers 7, 30 and 90 days and 12 months, each ending today (UTC)', () => {
    expect(RESULT_PERIODS.map((p) => p.days)).toEqual([7, 30, 90, 365]);
    expect(periodRange(30, new Date('2026-12-19T23:30:00Z'))).toEqual({ from: '2026-11-20', to: '2026-12-19' });
    expect(periodRange(7, new Date('2027-01-03T00:10:00Z'))).toEqual({ from: '2026-12-28', to: '2027-01-03' });
  });

  it('gives the share of views clicked, and nothing to share without views', () => {
    expect(clickRate(3, 125)).toBe('2.4%');
    expect(clickRate(30, 125)).toBe('24%');
    expect(clickRate(0, 50)).toBe('0%');
    expect(clickRate(2, 0)).toBe('–');
    expect(viewsWord(1)).toBe('1 view');
    expect(viewsWord(1234)).toBe('1,234 views');
  });

  it('says the span, with the year once unless it spans two', () => {
    expect(spanWords('2026-11-20', '2026-12-19')).toBe('20 Nov to 19 Dec 2026');
    expect(spanWords('2025-12-20', '2026-12-19')).toBe('20 Dec 2025 to 19 Dec 2026');
    expect(spanWords('2026-11-20', '2026-12-19', { us: true })).toBe('11/20/2026 to 12/19/2026');
  });

  it('lists the offers seen or clicked; the spreadsheets have every offer, never a formula', () => {
    const results = {
      from: '2026-12-13',
      to: '2026-12-19',
      byDay: [
        { day: '2026-12-18', views: 4, clicks: 1 },
        { day: '2026-12-19', views: 0, clicks: 0 },
      ],
      offers: [
        { key: 'a', partner: 'Alpha', title: '=HYPERLINK("x")', countryCode: 'FR', views: 4, clicks: 1, byPlacement: { GALLERY: { views: 4, clicks: 1 } } },
        { key: 'b', partner: 'Beta', title: 'Quiet', countryCode: null, views: 0, clicks: 0, byPlacement: {} },
      ],
    };
    expect(offersWithResults(results.offers).map((o) => o.key)).toEqual(['a']);
    const lines = resultsCsv(results).trim().split('\r\n');
    expect(lines[0]).toBe(
      'Key,Partner,Title,Country,Views,Clicks,Click rate,Photo galleries views,Photo galleries clicks,End of a slideshow views,End of a slideshow clicks,Country pages views,Country pages clicks,Travel Desk views,Travel Desk clicks,Print or download views,Print or download clicks',
    );
    expect(lines[1]).toBe(`a,Alpha,"'=HYPERLINK(""x"")",FR,4,1,25%,4,1,0,0,0,0,0,0,0,0`);
    expect(lines[2]).toBe('b,Beta,Quiet,Anywhere,0,0,–,0,0,0,0,0,0,0,0,0,0');
    expect(daysCsv(results).trim().split('\r\n')).toEqual(['Day,Views,Clicks,Click rate', '2026-12-18,4,1,25%', '2026-12-19,0,0,–']);
    expect(resultsCsvName(results)).toBe('offer-results-2026-12-13-to-2026-12-19.csv');
  });
});
