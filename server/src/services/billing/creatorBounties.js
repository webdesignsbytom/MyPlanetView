// Creator payouts (docs/API.md "Creator payouts"; job 6, 9 Dec 2026): a follower's payments
// counted from the webhook's `invoice.paid`, and a refund's `charge.refunded` cancelling.
import { findSubscriptionByCustomer } from '../../domain/billing.js';
import { cancelRefundedBountiesInDB, countBountyPaymentInDB, findFollowerPromo } from '../../domain/creatorBounties.js';
import { prisma } from '../../prisma.js';
import { bountyCodeProblem, invoicePayment } from '../../utils/creatorBounties.js';
import { stripeIdOf } from '../../utils/stripeState.js';
import { priceKind, stripeClient } from './stripe.js';

// A bounty that's no longer being earned takes no more payments (earned, held, paid or cancelled)
const settled = (bounty) => Boolean(bounty && (bounty.earnedAt || bounty.cancelledAt || bounty.paidAt));

/** The card a payment was made with (Stripe's fingerprint), or null when it can't be read. */
export async function cardFingerprintOf(stripe, paymentIntentId) {
  if (!paymentIntentId) return null;
  try {
    const intent = await stripe.paymentIntents.retrieve(paymentIntentId, { expand: ['payment_method'] });
    const method = intent?.payment_method;
    return typeof method === 'object' ? (method?.card?.fingerprint ?? null) : null;
  } catch (err) {
    console.error('[billing] card fingerprint not read:', err?.message);
    return null;
  }
}

/**
 * invoice.paid: a payment counted towards the bounty of the creator whose code the payer signed
 * up with (utils/creatorBounties.js). Nothing for an account without a creator's code, nor once
 * its bounty is settled, both read from the database before Stripe is asked anything; then the
 * invoice as Stripe has it, with its payments (their payment intents, for a refund), and the
 * card. -> `{ bounty, changed }`, or null when it counts for nothing
 */
export async function countCreatorPayment(invoice) {
  const customerId = stripeIdOf(invoice?.customer);
  if (!invoice?.id || !customerId) return null;
  const row = await findSubscriptionByCustomer(customerId);
  if (!row) return null;
  const promo = await findFollowerPromo(row.userId);
  if (bountyCodeProblem(promo, row.userId)) return null;
  const had = await prisma.creatorBounty.findUnique({ where: { followerId: row.userId }, select: { earnedAt: true, cancelledAt: true, paidAt: true } });
  if (settled(had)) return null;

  const stripe = await stripeClient();
  const fresh = await stripe.invoices.retrieve(invoice.id, { expand: ['payments'] });
  const payment = invoicePayment(fresh?.id ? fresh : invoice, priceKind);
  if (!payment || payment.customerId !== customerId) return null;
  const fingerprint = await cardFingerprintOf(stripe, payment.paymentIntentIds[0]);
  return countBountyPaymentInDB({ promoCodeId: promo.id, followerId: row.userId, payment, fingerprint });
}

/**
 * charge.refunded: any refund of a counted payment (all or part of it) cancels its bounty for
 * good, unless it's paid already. -> the bounties cancelled
 */
export async function cancelBountiesForRefund(charge) {
  const paymentIntentId = stripeIdOf(charge?.payment_intent);
  if (!paymentIntentId || !(Number(charge?.amount_refunded) > 0)) return [];
  return cancelRefundedBountiesInDB(paymentIntentId);
}
