// Creator payouts (docs/API.md "Creator payouts"; job 6, 9 Dec 2026): the admins' page of what
// each creator's code has earned, and marking it paid (ADMIN or DEVELOPER).
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createBillingEvent } from '../event/travelUtils.js';
import { isUuid } from '../utils/travelValidation.js';
import {
  BOUNTY_CENTS,
  BOUNTY_CURRENCY,
  BOUNTY_REFUND_DAYS,
  MONTHLY_PAYMENTS_NEEDED,
  YEARLY_PAYMENTS_NEEDED,
  bountyStatus,
  bountyTotals,
  parseMarkPaid,
} from '../utils/creatorBounties.js';
import { listPromoCodesWithCounts } from '../domain/promoCodes.js';
import { decideHeldBountyInDB, findBountiesForCodes, markBountiesPaidInDB } from '../domain/creatorBounties.js';
import { badRequest, conflict, handler, notFound } from './helpers/travel.js';

const D = DOMAINS.billing;
const iso = (date) => (date ? new Date(date).toISOString() : null);

// What the page shows of a bounty: never the card, the invoices or the follower's address
const bountyView = (bounty, now) => ({
  id: bounty.id,
  follower: bounty.follower?.name ?? null,
  plan: bounty.plan,
  monthlyPayments: bounty.monthlyPayments,
  yearlyPayments: bounty.yearlyPayments,
  // Earned: its amount; still being earned: what the plan would earn
  amountCents: bounty.amountCents ?? BOUNTY_CENTS[bounty.plan],
  currency: bounty.currency,
  status: bountyStatus(bounty, now),
  lastPaymentAt: iso(bounty.lastPaymentAt),
  earnedAt: iso(bounty.earnedAt),
  payableAt: iso(bounty.payableAt),
  holdReason: bounty.holdReason ?? null,
  paidAt: iso(bounty.paidAt),
  paidNote: bounty.paidNote ?? null,
  cancelledAt: iso(bounty.cancelledAt),
  cancelReason: bounty.cancelReason ?? null,
  createdAt: iso(bounty.createdAt),
});

/**
 * GET /api/users/admin/creator-payouts -> `{ creators, rules }`: each creator's code (an admin's,
 * not a code for life), newest first, with its sign-ups, paying members, its bounties and their
 * totals (counts by status, cents payable now and paid); `rules` the amounts and the rule.
 */
export const listCreatorPayoutsHandler = handler(D, 'List creator payouts', async (req, res) => {
  const now = new Date();
  const codes = (await listPromoCodesWithCounts()).filter((code) => !code.freePlan);
  const bounties = await findBountiesForCodes(codes.map((code) => code.id));
  const byCode = new Map(codes.map((code) => [code.id, []]));
  for (const bounty of bounties) byCode.get(bounty.promoCodeId)?.push(bounty);
  const creators = codes.map((code) => {
    const own = byCode.get(code.id);
    return {
      id: code.id,
      code: code.code,
      label: code.label,
      active: code.active,
      creator: code.creator ? { name: code.creator.name, email: code.creator.email } : null,
      signUps: code.signUps,
      paying: code.paying,
      ...bountyTotals(own, now),
      bounties: own.map((bounty) => bountyView(bounty, now)),
    };
  });
  return sendDataResponse(res, 200, {
    creators,
    rules: {
      cents: BOUNTY_CENTS,
      currency: BOUNTY_CURRENCY,
      monthlyPayments: MONTHLY_PAYMENTS_NEEDED,
      yearlyPayments: YEARLY_PAYMENTS_NEEDED,
      refundDays: BOUNTY_REFUND_DAYS,
    },
  });
});

/**
 * POST /api/users/admin/creator-bounties/paid `{ bountyIds, note }`: the bounties shown payable
 * (one creator's), paid together by PayPal or Wise with `note` its reference. All or nothing:
 * 409 when any isn't payable now. -> `{ paid: { count, cents } }`
 */
export const markBountiesPaidHandler = handler(D, 'Mark creator bounties paid', async (req, res) => {
  const parsed = parseMarkPaid(req.body, isUuid);
  if (!parsed.ok) return badRequest(req, res, D, EVENT_MESSAGES[parsed.message]);
  const result = await markBountiesPaidInDB({ ...parsed.data, paidById: req.user.id });
  if (!result.ok) return conflict(req, res, D, EVENT_MESSAGES.bountiesNotPayable);
  logEvent(createBillingEvent({ user: req.user, action: 'Creator Bounties Paid', detail: `count=${result.count} cents=${result.cents}` }));
  return sendDataResponse(res, 200, { paid: { count: result.count, cents: result.cents } });
});

// A held bounty (the same card as another follower's): paid as any other, or cancelled
const decideHeld = (pay) =>
  handler(D, pay ? 'Release creator bounty' : 'Cancel creator bounty', async (req, res) => {
    const id = req.params.bountyId;
    const result = isUuid(id) ? await decideHeldBountyInDB(id, { pay }) : null;
    if (!result) return notFound(req, res, D, EVENT_MESSAGES.bountyNotFound);
    if (result.notHeld) return conflict(req, res, D, EVENT_MESSAGES.bountyNotHeld);
    logEvent(createBillingEvent({ user: req.user, action: pay ? 'Creator Bounty Released' : 'Creator Bounty Cancelled', id: result.id }));
    return sendDataResponse(res, 200, { bounty: { id: result.id, status: bountyStatus(result) } });
  });

// POST /api/users/admin/creator-bounties/:bountyId/release and /cancel
export const releaseBountyHandler = decideHeld(true);
export const cancelBountyHandler = decideHeld(false);
