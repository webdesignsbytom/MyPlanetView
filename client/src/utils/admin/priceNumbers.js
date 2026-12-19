// The words of the admin overview's price numbers (docs/JOBS.md job 21; 19 Dec 2026, the user's
// wish: "Price numbers on the admin overview: members by plan, how free trials end, and
// cancellations by month"). The numbers are the server's (GET /api/users/admin/price-numbers).
import { planOf } from '@/utils/constants/plans';
import { shareOf } from './signupSources';

/** A plan's name: "Business", "First Class". */
export const planName = (plan) => planOf(plan).name;

/** A month, "2026-12", in words: "Dec 2026". */
export const monthWords = (month) =>
  new Date(`${month}-01T00:00:00Z`).toLocaleDateString('en-GB', { month: 'short', year: 'numeric', timeZone: 'UTC' });

/** A month in full, for screen readers and captions: "December 2026". */
export const monthLongWords = (month) =>
  new Date(`${month}-01T00:00:00Z`).toLocaleDateString('en-GB', { month: 'long', year: 'numeric', timeZone: 'UTC' });

/**
 * Who a count was, in a line: "Business 2, First Class 1 · 2 monthly, 1 yearly" (`split`: the
 * server's `{ total, byPlan, byInterval }`); nothing for none.
 */
export function splitWords(split) {
  if (!split?.total) return '';
  const plans = Object.entries(split.byPlan)
    .filter(([, count]) => count > 0)
    .map(([plan, count]) => `${planName(plan)} ${count}`);
  const intervals = [
    split.byInterval.MONTH ? `${split.byInterval.MONTH} monthly` : null,
    split.byInterval.YEAR ? `${split.byInterval.YEAR} yearly` : null,
  ].filter(Boolean);
  return [plans.join(', '), intervals.join(', ')].filter(Boolean).join(' · ');
}

/** The share of a month's paying members who left: "4%", or "–" with nobody paying on its first. */
export const leftShare = (month) => shareOf(month.left.total, month.payingAtStart);

/** Whether a month's leavers are over the aim (5%): never with nobody paying on its first. */
export const overAim = (month, aim) => month.payingAtStart > 0 && month.left.total / month.payingAtStart > aim;

/** Of the trials that have ended, the share that paid: "60%", or "–" before any has ended. */
export const paidShare = (trials) => shareOf(trials.paid, trials.paid + trials.cancelled);

/** Those in a free trial now: "5 (Business 4, First Class 1)", "None". */
export function trialingWords(trialing) {
  if (!trialing?.total) return 'None';
  const parts = trialing.plans.filter((entry) => entry.count > 0).map((entry) => `${planName(entry.plan)} ${entry.count}`);
  return `${trialing.total} (${parts.join(', ')})`;
}

/** The aim as words: "under 5% a month". */
export const aimWords = (aim) => `under ${Math.round(aim * 100)}% a month`;
