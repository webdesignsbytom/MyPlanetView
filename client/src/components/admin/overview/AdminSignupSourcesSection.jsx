import React, { useCallback, useEffect, useId, useState } from 'react';
// Api
import { getAdminSignupSources } from '@/api/adminApi';
// Icons
import { FaUserPlus } from 'react-icons/fa';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import PanelEmptyState from '@/components/map/PanelEmptyState';
// Utils
import { FUNNEL_STEPS, STEP_WORDS, shareOf, sourceWords } from '@/utils/admin/signupSources';
import { PERIOD_OFF, PERIOD_ON } from '@/utils/layout/tabStyles';
import { ADMIN_SMALL } from '@/utils/layout/adminStyles';

const count = (n) => (Number(n) || 0).toLocaleString('en-GB');

const PERIODS = [
  { id: 'recent', label: 'Last 30 days' },
  { id: 'allTime', label: 'All time' },
];

/** One step's figure: the count, and beyond the first step its share of those who signed up */
function StepCell({ steps, step }) {
  return (
    <td className='px-3 py-2 text-right tabular-nums'>
      {count(steps[step])}
      {step === 'signedUp' ? null : <span className='block text-xs text-colour4/80'>{shareOf(steps[step], steps.signedUp)}</span>}
    </td>
  );
}

/**
 * Where sign-ups come from (docs/API.md "Where sign-ups come from"; 10 Dec 2026, job 3): each
 * source's accounts at every step of the funnel (signed up → verified → a country marked → a
 * photo → shared → a plan tried → paying), the last 30 days or all time. Every account counts,
 * cookies or not: the server keeps how each one found us.
 */
function AdminSignupSourcesSection() {
  const [view, setView] = useState(null);
  const [error, setError] = useState(null);
  const [period, setPeriod] = useState('recent');
  const noteId = useId();

  const load = useCallback(async () => {
    setError(null);
    setView(null);
    try {
      setView((await getAdminSignupSources()).signupSources || null);
    } catch (err) {
      setError(err.friendlyMessage || 'The sign-ups couldn’t be loaded.');
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const rows = view ? view.sources.filter((entry) => entry[period].signedUp > 0) : [];
  return (
    <PaperCard
      title='Where sign-ups come from'
      titleId='admin-sources-heading'
      action={
        <Button small quiet onClick={load} ariaLabel='Reload the sign-ups by source'>
          Reload
        </Button>
      }
    >
      {error ? (
        <p className='text-center text-status-critical' role='alert'>
          {error}
        </p>
      ) : !view ? (
        <PanelEmptyState busy shape='card' icon={<FaUserPlus />} title='Counting the sign-ups…' />
      ) : (
        <div className='grid gap-4' data-signup-sources=''>
          <p id={noteId} className='text-sm'>
            Each account counts once at every step it has reached, cookies or not. Under each step, its share of those who signed up from
            that source.
          </p>
          <div role='group' aria-label='Which sign-ups' className='grid grid-cols-2 gap-2 justify-self-start'>
            {PERIODS.map((p) => (
              <button
                key={p.id}
                type='button'
                aria-pressed={period === p.id}
                onClick={() => setPeriod(p.id)}
                className={`${period === p.id ? PERIOD_ON : PERIOD_OFF} ${ADMIN_SMALL}`}
                data-sources-period={p.id}
              >
                {p.label}
              </button>
            ))}
          </div>
          {rows.length ? (
            <div className='overflow-x-auto'>
              <table className='w-full border-collapse text-sm' aria-describedby={noteId}>
                <caption className='sr-only'>Sign-ups by source, {PERIODS.find((p) => p.id === period).label.toLowerCase()}</caption>
                <thead>
                  <tr className='border-b-2 border-poster-brown'>
                    <th scope='col' className='px-3 py-2 text-left'>
                      Source
                    </th>
                    {FUNNEL_STEPS.map((step) => (
                      <th key={step} scope='col' className='px-3 py-2 text-right'>
                        {STEP_WORDS[step]}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {rows.map((entry) => (
                    <tr key={entry.source ?? 'none'} className='border-b border-poster-brown/40' data-source-row={entry.source ?? ''}>
                      <th scope='row' className='px-3 py-2 text-left font-semibold'>
                        {sourceWords(entry.source)}
                      </th>
                      {FUNNEL_STEPS.map((step) => (
                        <StepCell key={step} steps={entry[period]} step={step} />
                      ))}
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr className='border-t-2 border-poster-brown' data-source-row='total'>
                    <th scope='row' className='px-3 py-2 text-left'>
                      Everyone
                    </th>
                    {FUNNEL_STEPS.map((step) => (
                      <StepCell key={step} steps={view.totals[period]} step={step} />
                    ))}
                  </tr>
                </tfoot>
              </table>
            </div>
          ) : (
            <p className='text-sm'>No sign-ups in this time.</p>
          )}
        </div>
      )}
    </PaperCard>
  );
}

export default AdminSignupSourcesSection;
