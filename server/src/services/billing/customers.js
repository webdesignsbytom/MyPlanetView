// One Stripe customer per account (docs/API.md "Plans and billing"), made at its first
// Checkout (a subscription's or a gift's) and kept on its Subscription row.
import { claimStripeCustomer } from '../../domain/billing.js';

/** The account's Stripe customer id: `existingId`, else a new one claimed for the account. */
export async function ensureStripeCustomer(stripe, user, existingId) {
  if (existingId) return existingId;
  const made = (await stripe.customers.create({ email: user.email, metadata: { userId: user.id } })).id;
  const customer = await claimStripeCustomer({ userId: user.id, stripeCustomerId: made });
  // Another Checkout (a double click) gave the account its customer first: this one is
  // never used, so it goes, and both Checkouts share one customer
  if (customer !== made) {
    try {
      await stripe.customers.del(made);
    } catch {
      // An unused customer left in Stripe: harmless
    }
  }
  return customer;
}

/**
 * A deleted account's Stripe customer goes too, once its subscriptions have ended
 * (subscriptions.js endSubscriptionOfDeletedAccount; 1 Jan 2027, the user's call on the
 * browser test run: the customer, with the email, stayed in Stripe after the account went).
 * Stripe keeps the invoices, receipts and payments themselves, the records the privacy policy
 * keeps for six years; only the customer record (its email and saved cards) goes. One Stripe
 * doesn't have (a seeded stand-in, or gone already) counts as gone. -> true when one was deleted
 */
export async function deleteStripeCustomer(stripe, customerId) {
  if (!customerId) return false;
  try {
    await stripe.customers.del(customerId);
    return true;
  } catch (err) {
    if (err?.code === 'resource_missing') return false;
    throw err;
  }
}
