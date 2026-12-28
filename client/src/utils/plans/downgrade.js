// A move to a lower plan from the account page (24 Dec 2026, the user's wish: an "are you sure"
// before a downgrade, and a warning about what happens to content over the lower plan's limits).
// A downgrade deletes nothing (docs/API.md "Plan limits"): what's over the lower plan's limits
// stays, and only adding more is refused. A paying member's move up, or to paying monthly or
// yearly, asks too (28 Dec 2026, the user's wish: a confirm box for upgrades), saying what it
// costs and when (planChangeText). Pure, so the dialogs' words are tested here.
import { planOf } from '@/utils/constants/plans';
import { formatDay } from '@/utils/functions/dates';
import { INTERVAL_NAMES, priceText } from '@/utils/plans/billing';

const GB = 1000 ** 3;
const count = (n) => n.toLocaleString('en-GB');

/** True when `toId` is a lower plan than `fromId`. */
export const isDowngrade = (fromId, toId) => planOf(toId).rank < planOf(fromId).rank;

/**
 * How a paying member reaches Economy: with extra maps paid for, the plan line goes at once and
 * the extra maps carry on (POST /billing/change-plan `FREE`, which needs them); without, Stripe's
 * page cancels the subscription, which lasts to the end of the time paid for.
 */
export const economyAtOnce = (billing) => (billing?.extraMapsPaid ?? 0) > 0;

/** What the Economy ticket says after "Free": when it starts. */
export function economyFareWords(billing) {
  if (economyAtOnce(billing)) return ', from now. Your extra maps carry on.';
  const day = formatDay(billing?.renewsAt);
  const ends = billing?.status === 'trialing' ? 'your free trial ends' : 'the time you’ve paid for ends';
  return day ? `, from ${day}, when ${ends}.` : `, when ${ends}.`;
}

/** The dialog's first words: when the change happens and what it costs. */
export function downgradeWhenText(billing, toId) {
  const from = planOf(billing.plan).name;
  const to = planOf(toId).name;
  const trialing = billing.status === 'trialing';
  if (toId === 'FREE' && !economyAtOnce(billing)) {
    const day = formatDay(billing.renewsAt);
    const until = day ? ` until ${day}` : '';
    return trialing
      ? `Stripe’s page opens to cancel your free trial. You keep ${from}${until}, nothing is charged, and then you’re on Economy. Nothing is deleted.`
      : `Stripe’s page opens to cancel ${from}. You keep it${until}, the end of the time you’ve paid for, and then you’re on Economy. Nothing is deleted.`;
  }
  // A change of plan ends a trial (the server's trial_end: 'now'): the new plan is paid from today
  const carryOn = toId === 'FREE' ? ' Your extra maps carry on.' : '';
  if (trialing) {
    return toId === 'FREE'
      ? `Your free trial of ${from} ends now, and you’re on Economy from today.${carryOn} Nothing is deleted.`
      : `Your free trial of ${from} ends now, and you pay for ${to} from today. Nothing is deleted.`;
  }
  return `You’re on ${to} from now, and Stripe takes the time left on ${from} off your next payment.${carryOn} Nothing is deleted.`;
}

/**
 * The confirm box's words for a paying member's move up (`toId` above the plan in force) or to
 * the other interval on the same plan, made at once on the subscription (POST
 * /billing/change-plan, prorated): when it starts and what it costs. `price`: the new line's
 * price at `interval` in `currency` (choicePrice). A new plan ends a free trial (the server's
 * trial_end: 'now'); the same plan on the other interval keeps it. Stripe charges it at once (28
 * Dec 2026, the user's decision): on the same interval the difference for the time left, on a new
 * interval the new period less what's left of the old one.
 */
export function planChangeText(billing, toId, interval, price, currency) {
  const from = planOf(billing.plan).name;
  const to = planOf(toId).name;
  const cost = priceText(price, interval, currency);
  const samePlan = toId === billing.plan;
  if (billing.status === 'trialing') {
    return samePlan
      ? `Your free trial of ${from} carries on, and then you pay ${INTERVAL_NAMES[interval]}, ${cost}.`
      : `Your free trial of ${from} ends now, and you pay for ${to} from today, ${cost}.`;
  }
  if (billing.interval && interval !== billing.interval) {
    const was = INTERVAL_NAMES[billing.interval];
    const what = samePlan ? `You pay ${INTERVAL_NAMES[interval]} from today` : `You’re on ${to} from now, paid ${INTERVAL_NAMES[interval]}`;
    return `${what}, ${cost}. Stripe charges it today, less what’s left of your ${was} payment.`;
  }
  const day = formatDay(billing.renewsAt);
  return `You’re on ${to} from now, ${cost}. Stripe charges the difference today, for the time left${day ? ` until ${day}` : ''}.`;
}

/** Each limit the lower plan cuts, and what happens to what's already over it. */
export function downgradeLimitLines(fromId, toId) {
  const from = planOf(fromId).limits;
  const to = planOf(toId).limits;
  const lines = [];
  if (to.photosPerCountry < from.photosPerCountry) {
    const n = count(to.photosPerCountry);
    lines.push(`A country with more than ${n} photos on a map keeps them all, but takes no new ones until it has fewer than ${n}.`);
  }
  if (from.videos && !to.videos) lines.push('Your videos stay, but you can’t add new ones.');
  if (to.photoShows < from.photoShows) {
    const n = count(to.photoShows);
    lines.push(`A map with more than ${n} saved slideshows keeps them, but can’t save new ones until it has fewer than ${n}.`);
  }
  if (from.keepsOriginals && !to.keepsOriginals) {
    lines.push('The full-size originals you’ve uploaded stay; new photos are kept as print copies, good up to A4.');
  }
  if (to.storageCapBytes && (!from.storageCapBytes || to.storageCapBytes < from.storageCapBytes)) {
    lines.push(`A map with more than ${count(to.storageCapBytes / GB)} GB of photos takes no new ones.`);
  }
  return lines;
}
