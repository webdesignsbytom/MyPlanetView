import React, { useCallback, useEffect, useId, useState } from 'react';
// Api
import { getAdminPriceNumbers } from '@/api/adminApi';
// Icons
import { FaCoins } from 'react-icons/fa';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import PanelEmptyState from '@/components/map/PanelEmptyState';
// Utils
import { aimWords, leftShare, monthLongWords, monthWords, overAim, paidShare, planName, splitWords, trialingWords } from '@/utils/admin/priceNumbers';
import { PERIOD_OFF, PERIOD_ON } from '@/utils/layout/tabStyles';
import { ADMIN_SMALL } from '@/utils/layout/adminStyles';

const count = (n) => (Number(n) || 0).toLocaleString('en-GB');

const TRIAL_PERIODS = [
  { id: 'recent', label: 'Last 30 days' },
  { id: 'allTime', label: 'All time' },
];

const HEAD = 'px-3 py-2 text-right';
const CELL = 'px-3 py-2 text-right tabular-nums';
const ROW = 'border-b border-poster-brown/40';
const ROW_HEAD = 'px-3 py-2 text-left font-semibold';

/** A count with who it was under it ("Business 2 · 2 monthly"). */
function SplitCell({ split }) {
  const words = splitWords(split);
  return (
    <td className={CELL}>
      {count(split.total)}
      {words ? <span className='block text-xs text-colour4/80'>{words}</span> : null}
    </td>
  );
}

/** The paying members now: each paid plan monthly, yearly, in all and set to end; those in a trial. */
function PayingNow({ members }) {
  return (
    <section className='grid gap-2' aria-labelledby='price-numbers-paying'>
      <h3 id='price-numbers-paying' className='font-semibold'>
        Paying now
      </h3>
      <div className='overflow-x-auto'>
        <table className='w-full border-collapse text-sm' data-price-members=''>
          <caption className='sr-only'>Paying members now, by plan and by monthly or yearly</caption>
          <thead>
            <tr className='border-b-2 border-poster-brown'>
              <th scope='col' className='px-3 py-2 text-left'>
                Plan
              </th>
              <th scope='col' className={HEAD}>
                Monthly
              </th>
              <th scope='col' className={HEAD}>
                Yearly
              </th>
              <th scope='col' className={HEAD}>
                In all
              </th>
              <th scope='col' className={HEAD}>
                Set to end
              </th>
            </tr>
          </thead>
          <tbody>
            {members.plans.map((entry) => (
              <tr key={entry.plan} className={ROW} data-members-row={entry.plan}>
                <th scope='row' className={ROW_HEAD}>
                  {planName(entry.plan)}
                </th>
                <td className={CELL}>{count(entry.MONTH)}</td>
                <td className={CELL}>{count(entry.YEAR)}</td>
                <td className={CELL}>{count(entry.total)}</td>
                <td className={CELL}>{count(entry.ending)}</td>
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr className='border-t-2 border-poster-brown' data-members-row='total'>
              <th scope='row' className='px-3 py-2 text-left'>
                Everyone
              </th>
              <td className={CELL}>{count(members.total.MONTH)}</td>
              <td className={CELL}>{count(members.total.YEAR)}</td>
              <td className={CELL}>{count(members.total.total)}</td>
              <td className={CELL}>{count(members.total.ending)}</td>
            </tr>
          </tfoot>
        </table>
      </div>
      <p className='text-sm' data-price-trialing=''>
        In a free trial now: {trialingWords(members.trialing)}
      </p>
    </section>
  );
}

/** How the free trials ended, the last 30 days or all time, by plan. */
function TrialEndings({ trials }) {
  const [period, setPeriod] = useState('recent');
  const noteId = useId();
  const view = trials[period];
  const row = (key, label, entry, className = ROW) => (
    <tr key={key} className={className} data-trials-row={key}>
      <th scope='row' className={ROW_HEAD}>
        {label}
      </th>
      <td className={CELL}>{count(entry.started)}</td>
      <td className={CELL}>{count(entry.running)}</td>
      <td className={CELL}>{count(entry.paid)}</td>
      <td className={CELL}>{count(entry.cancelled)}</td>
      <td className={CELL}>{paidShare(entry)}</td>
    </tr>
  );
  return (
    <section className='grid gap-2' aria-labelledby='price-numbers-trials'>
      <h3 id='price-numbers-trials' className='font-semibold'>
        How free trials end
      </h3>
      <p id={noteId} className='text-sm'>
        The trials started in that time. A trial ends paid once its first payment is taken, and cancelled once it ends without one.
      </p>
      <div role='group' aria-label='Which trials' className='grid grid-cols-2 gap-2 justify-self-start'>
        {TRIAL_PERIODS.map((p) => (
          <button
            key={p.id}
            type='button'
            aria-pressed={period === p.id}
            onClick={() => setPeriod(p.id)}
            className={`${period === p.id ? PERIOD_ON : PERIOD_OFF} ${ADMIN_SMALL}`}
            data-trials-period={p.id}
          >
            {p.label}
          </button>
        ))}
      </div>
      <div className='overflow-x-auto'>
        <table className='w-full border-collapse text-sm' aria-describedby={noteId} data-price-trials={period}>
          <caption className='sr-only'>Free trials by plan, {TRIAL_PERIODS.find((p) => p.id === period).label.toLowerCase()}</caption>
          <thead>
            <tr className='border-b-2 border-poster-brown'>
              <th scope='col' className='px-3 py-2 text-left'>
                Plan
              </th>
              <th scope='col' className={HEAD}>
                Started
              </th>
              <th scope='col' className={HEAD}>
                Still running
              </th>
              <th scope='col' className={HEAD}>
                Paid
              </th>
              <th scope='col' className={HEAD}>
                Cancelled
              </th>
              <th scope='col' className={HEAD}>
                Paid, of those ended
              </th>
            </tr>
          </thead>
          <tbody>{view.plans.map((entry) => row(entry.plan, planName(entry.plan), entry))}</tbody>
          <tfoot>{row('total', 'Everyone', view.total, 'border-t-2 border-poster-brown')}</tfoot>
        </table>
      </div>
    </section>
  );
}

/** Month by month: paying on the 1st, joined, left, and the share who left against the aim. */
function MonthByMonth({ months, aim }) {
  const noteId = useId();
  return (
    <section className='grid gap-2' aria-labelledby='price-numbers-months'>
      <h3 id='price-numbers-months' className='font-semibold'>
        Month by month
      </h3>
      <p id={noteId} className='text-sm'>
        Members who started paying and who stopped each month, by the plan they were on. The share who left is against those paying on the
        1st; the aim is {aimWords(aim)}.
      </p>
      <div className='overflow-x-auto'>
        <table className='w-full border-collapse text-sm' aria-describedby={noteId} data-price-months=''>
          <caption className='sr-only'>Paying members joining and leaving, the last 12 months, newest first</caption>
          <thead>
            <tr className='border-b-2 border-poster-brown'>
              <th scope='col' className='px-3 py-2 text-left'>
                Month
              </th>
              <th scope='col' className={HEAD}>
                Paying on the 1st
              </th>
              <th scope='col' className={HEAD}>
                Joined
              </th>
              <th scope='col' className={HEAD}>
                Left
              </th>
              <th scope='col' className={HEAD}>
                Left, of those paying
              </th>
            </tr>
          </thead>
          <tbody>
            {months.map((month) => {
              const over = overAim(month, aim);
              return (
                <tr key={month.month} className={ROW} data-month-row={month.month}>
                  <th scope='row' className={`${ROW_HEAD} whitespace-nowrap`}>
                    <span aria-hidden='true'>{monthWords(month.month)}</span>
                    <span className='sr-only'>{monthLongWords(month.month)}</span>
                  </th>
                  <td className={CELL}>{count(month.payingAtStart)}</td>
                  <SplitCell split={month.joined} />
                  <SplitCell split={month.left} />
                  <td className={`${CELL} ${over ? 'font-semibold text-status-critical' : ''}`} data-left-share={leftShare(month)} data-over-aim={over ? 'true' : undefined}>
                    {leftShare(month)}
                    {over ? <span className='block text-xs'>Over the aim</span> : null}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}

/**
 * The numbers that show whether the prices are right (docs/history/HISTORY.md job 21; 19 Dec 2026, the
 * user's wish: "Price numbers on the admin overview: members by plan, how free trials end, and
 * cancellations by month"): the paying members now by plan and by monthly or yearly, how free
 * trials ended (the last 30 days or all time), and each of the last 12 months' members joining
 * and leaving against the aim. The server keeps each subscription's start and end, and each
 * trial's ending, from Stripe's webhook.
 */
function AdminPriceNumbersSection() {
  const [view, setView] = useState(null);
  const [error, setError] = useState(null);

  const load = useCallback(async () => {
    setError(null);
    setView(null);
    try {
      setView((await getAdminPriceNumbers()).priceNumbers || null);
    } catch (err) {
      setError(err.friendlyMessage || 'The price numbers couldn’t be loaded.');
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <PaperCard
      title='Paying members and free trials'
      titleId='admin-price-numbers-heading'
      action={
        <Button small quiet onClick={load} ariaLabel='Reload the paying members and free trials'>
          Reload
        </Button>
      }
    >
      {error ? (
        <p className='text-center text-status-critical' role='alert'>
          {error}
        </p>
      ) : !view ? (
        <PanelEmptyState busy shape='card' icon={<FaCoins />} title='Counting the members…' />
      ) : (
        <div className='grid gap-6' data-price-numbers=''>
          <PayingNow members={view.members} />
          <TrialEndings trials={view.trials} />
          <MonthByMonth months={view.months} aim={view.leavingAim} />
        </div>
      )}
    </PaperCard>
  );
}

export default AdminPriceNumbersSection;
