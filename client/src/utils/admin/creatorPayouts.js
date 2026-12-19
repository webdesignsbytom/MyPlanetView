// The admins' creator payouts page (docs/API.md "Creator payouts"): amounts in dollars, where
// each bounty stands in words, and the file of what's due, one row per creator.
import { formatDay } from '@/utils/functions/dates';
import { planOf } from '@/utils/constants/plans';

export const BOUNTY_STATUS_LABELS = {
  EARNING: 'Earning',
  WAITING: 'Waiting',
  PAYABLE: 'Payable',
  HELD: 'Held',
  PAID: 'Paid',
  CANCELLED: 'Cancelled',
};

/** 500 -> "$5", 1250 -> "$12.50" (the bounties are in dollars, whatever the plan's currency) */
export function money(cents, currency = 'usd') {
  const amount = Number(cents) || 0;
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: String(currency || 'usd').toUpperCase(),
    minimumFractionDigits: amount % 100 ? 2 : 0,
    maximumFractionDigits: 2,
  }).format(amount / 100);
}

const plural = (n, one, many) => `${n.toLocaleString('en-GB')} ${n === 1 ? one : many}`;

/** The rule, as the page states it, from the server's numbers (`rules`) */
export function payoutRuleWords(rules) {
  const { cents, currency, monthlyPayments, yearlyPayments, refundDays } = rules;
  return (
    `A creator earns ${money(cents.REGULAR, currency)} for each follower who pays for Business and ${money(cents.PREMIUM, currency)} for First Class, ` +
    `once the follower has made ${plural(monthlyPayments, 'monthly payment', 'monthly payments')} or ${plural(yearlyPayments, 'yearly one', 'yearly ones')}. ` +
    `It’s payable ${refundDays} days after that payment, unless the payment is refunded first. One per follower, ever.`
  );
}

/** Where one bounty stands, in a few words (its status label beside it) */
export function bountyStatusWords(bounty, rules) {
  switch (bounty.status) {
    case 'EARNING': {
      const needed = rules?.monthlyPayments ?? 2;
      return `${bounty.monthlyPayments} of ${needed} monthly payments so far`;
    }
    case 'WAITING':
      return `Earned ${formatDay(bounty.earnedAt)}, payable from ${formatDay(bounty.payableAt)}`;
    case 'PAYABLE':
      return `Payable since ${formatDay(bounty.payableAt)}`;
    case 'HELD':
      return 'Held: paid with the same card as another follower';
    case 'PAID':
      return `Paid ${formatDay(bounty.paidAt)}${bounty.paidNote ? `: ${bounty.paidNote}` : ''}`;
    case 'CANCELLED':
      return bounty.cancelReason === 'REFUNDED'
        ? `Cancelled ${formatDay(bounty.cancelledAt)}: a payment was refunded`
        : `Cancelled ${formatDay(bounty.cancelledAt)} by an admin`;
    default:
      return '';
  }
}

/** "Business, $5": the plan that earned it (or is earning it) and its amount */
export const bountyPlanWords = (bounty) => `${planOf(bounty.plan).name}, ${money(bounty.amountCents, bounty.currency)}`;

/** The creator's bounties payable now (paid together, with one reference) */
export const payableBounties = (creator) => (creator.bounties || []).filter((bounty) => bounty.status === 'PAYABLE');

/** The creator's account in words: "Sam Ray (sam@example.com)", or that none is linked */
export const creatorAccountWords = (creator) => (creator.creator ? `${creator.creator.name} (${creator.creator.email})` : 'No account linked');

// A spreadsheet must never read a cell as a formula (a follower's name is theirs to write)
export function csvCell(value) {
  let text = String(value ?? '');
  if (/^[=+\-@\t\r]/.test(text)) text = `'${text}`;
  return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

const CSV_HEADER = ['Code', 'Label', 'Creator', 'Email', 'Followers', 'Amount', 'Currency'];

/** What's due: one row per creator with something payable now, the amount in dollars ("15.00") */
export function dueCsv(creators) {
  const rows = creators
    .filter((creator) => payableBounties(creator).length)
    .map((creator) => {
      const due = payableBounties(creator);
      const cents = due.reduce((sum, bounty) => sum + (bounty.amountCents || 0), 0);
      return [
        creator.code,
        creator.label || '',
        creator.creator?.name || '',
        creator.creator?.email || '',
        due.length,
        (cents / 100).toFixed(2),
        String(due[0].currency || 'usd').toUpperCase(),
      ];
    });
  return `${[CSV_HEADER, ...rows].map((row) => row.map(csvCell).join(',')).join('\r\n')}\r\n`;
}

export const dueCsvName = (now = new Date()) => `creator-payouts-due-${now.toISOString().slice(0, 10)}.csv`;

/** Hand the browser a CSV file to save. */
export function downloadCsv(text, fileName) {
  const blob = new Blob([text], { type: 'text/csv;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = fileName;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
