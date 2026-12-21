import React, { useCallback, useEffect, useRef, useState } from 'react';
// Api
import { getOfferResults } from '@/api/offerAdminApi';
// Icons
import { FaChartBar } from 'react-icons/fa';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import AppLink from '@/components/common/AppLink';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import ResultsDayBars from './ResultsDayBars';
import ResultsTables from './ResultsTables';
// Constants
import { ADMIN_OFFERS_PAGE_URL } from '@/utils/constants/routes';
// Utils
import { downloadCsv } from '@/utils/admin/creatorPayouts';
import {
  DEFAULT_PERIOD,
  RESULT_PERIODS,
  clickRate,
  count,
  daysCsv,
  daysCsvName,
  periodRange,
  spanWords,
} from '@/utils/offers/offerResultsView';
import { PERIOD_OFF, PERIOD_ON } from '@/utils/layout/tabStyles';
import { ADMIN_ROW, ADMIN_SMALL } from '@/utils/layout/adminStyles';

/** One headline number: its name over it */
function Total({ name, value, id }) {
  return (
    <div className={`${ADMIN_ROW} gap-1 text-center`} data-results-total={id}>
      <dt className='text-sm'>{name}</dt>
      <dd className='text-2xl font-semibold tabular-nums'>{value}</dd>
    </div>
  );
}

/**
 * The travel offers' results (docs/API.md, "Travel offers"; docs/business/ADS-AND-AFFILIATES.md):
 * for the last 7, 30 or 90 days or 12 months, how often the cards were seen and clicked, in all
 * and day by day, then where they showed and each offer, with spreadsheets of both. A view is a
 * card at least half on screen for a second; robots aren't counted.
 */
function OfferResultsMainContainer() {
  const [period, setPeriod] = useState(DEFAULT_PERIOD);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  // Each request numbered: an older span's answer arriving late never replaces a newer one's
  const asked = useRef(0);
  const load = useCallback(async (id) => {
    const ask = ++asked.current;
    setError(null);
    setResults(null);
    try {
      const { days } = RESULT_PERIODS.find((p) => p.id === id);
      const answer = await getOfferResults(periodRange(days));
      if (ask === asked.current) setResults(answer);
    } catch (err) {
      if (ask === asked.current) setError(err.friendlyMessage || 'The results couldn’t be loaded.');
    }
  }, []);

  useEffect(() => {
    load(period);
  }, [load, period]);

  const { totals } = results || {};
  return (
    <>
      <PaperCard
        title='Views and clicks'
        titleId='offer-results-heading'
        action={
          <Button small quiet onClick={() => load(period)} ariaLabel='Reload the results'>
            Reload
          </Button>
        }
      >
        <div className='grid gap-4'>
          <div role='group' aria-label='Which days' className='grid grid-cols-2 gap-2 justify-self-start sm:grid-cols-4'>
            {RESULT_PERIODS.map((p) => (
              <button
                key={p.id}
                type='button'
                aria-pressed={period === p.id}
                onClick={() => setPeriod(p.id)}
                className={`${period === p.id ? PERIOD_ON : PERIOD_OFF} ${ADMIN_SMALL}`}
                data-results-period={p.id}
              >
                {p.label}
              </button>
            ))}
          </div>
          {error ? (
            <p className='text-center text-status-critical' role='alert'>
              {error}
            </p>
          ) : !results ? (
            <PanelEmptyState busy shape='card' icon={<FaChartBar />} title='Counting the views and clicks…' />
          ) : (
            <div className='grid gap-4' data-offer-results={`${results.from}:${results.to}`}>
              <p className='text-sm'>
                {spanWords(results.from, results.to)} (UTC days). A view is an ad at least half on screen for a second, counted once each
                time it’s shown; search engines and other robots aren’t counted.
              </p>
              <dl className='grid grid-cols-3 gap-2 sm:gap-3'>
                <Total id='views' name='Views' value={count(totals.views)} />
                <Total id='clicks' name='Clicks' value={count(totals.clicks)} />
                <Total id='rate' name='Click rate' value={clickRate(totals.clicks, totals.views)} />
              </dl>
              <div className='grid gap-6 lg:grid-cols-2'>
                <ResultsDayBars days={results.byDay} measure='views' title='Views per day' />
                <ResultsDayBars days={results.byDay} measure='clicks' title='Clicks per day' />
              </div>
              <details className='grid gap-2' data-results-days=''>
                <summary className='cursor-pointer text-sm font-semibold'>The days as a table</summary>
                <div className='max-h-80 overflow-auto'>
                  <table className='w-full border-collapse text-sm'>
                    <caption className='sr-only'>Views and clicks per day, {spanWords(results.from, results.to)}</caption>
                    <thead>
                      <tr className='border-b-2 border-poster-brown'>
                        <th scope='col' className='px-3 py-2 text-left'>
                          Day
                        </th>
                        <th scope='col' className='px-3 py-2 text-right'>
                          Views
                        </th>
                        <th scope='col' className='px-3 py-2 text-right'>
                          Clicks
                        </th>
                        <th scope='col' className='px-3 py-2 text-right'>
                          Click rate
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {[...results.byDay].reverse().map((d) => (
                        <tr key={d.day} className='border-b border-poster-brown/40'>
                          <th scope='row' className='px-3 py-1.5 text-left font-normal tabular-nums'>
                            {d.day}
                          </th>
                          <td className='px-3 py-1.5 text-right tabular-nums'>{count(d.views)}</td>
                          <td className='px-3 py-1.5 text-right tabular-nums'>{count(d.clicks)}</td>
                          <td className='px-3 py-1.5 text-right tabular-nums'>{clickRate(d.clicks, d.views)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </details>
              <Button small quiet className='justify-self-start' onClick={() => downloadCsv(daysCsv(results), daysCsvName(results))}>
                Download the days (CSV)
              </Button>
            </div>
          )}
        </div>
      </PaperCard>
      {results ? <ResultsTables results={results} /> : null}
      <p className='text-center text-sm'>
        To change, turn off or add an offer, go to <AppLink to={ADMIN_OFFERS_PAGE_URL} label='Travel Offers' />.
      </p>
    </>
  );
}

export default OfferResultsMainContainer;
