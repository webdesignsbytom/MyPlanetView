// Stripe's customer portal (docs/API.md "POST /billing/portal"): the plain portal (card, invoices,
// cancelling), or with `flow: 'cancel'` opened on cancelling the subscription (the account page's
// Economy ticket, 24 Dec 2026), back to `returnUrl` when done. Tested in tests/billingPortal.test.js.

const PORTAL_FLOWS = Object.freeze(['cancel']);

/** True for no flow, or one the portal opens on. */
export const isPortalFlow = (flow) => flow === undefined || PORTAL_FLOWS.includes(flow);

/** What stripe.billingPortal.sessions.create is given. */
export function portalSessionParams({ customerId, subscriptionId, returnUrl, flow }) {
  const params = { customer: customerId, return_url: returnUrl };
  if (flow === 'cancel') {
    params.flow_data = {
      type: 'subscription_cancel',
      subscription_cancel: { subscription: subscriptionId },
      after_completion: { type: 'redirect', redirect: { return_url: returnUrl } },
    };
  }
  return params;
}
