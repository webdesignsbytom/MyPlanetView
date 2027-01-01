// The site's mailboxes (26 Dec 2026; the list is docs/site/SiteInfo.md "Email"), all on
// the site's own domain. Each email leaves from the mailbox for its kind, picked by its
// template, so nothing is kept in step by hand and no address is a setting.
import { BusinessUrl } from './constants/siteConstants.js';

// What each one is for. The three that only receive are never an email's From.
export const SITE_MAILBOXES = {
  account: 'Verifying an address, password resets, a change of address, a map in the bin',
  sharing: 'Share invites, a trip sent to someone who was on it, travel copies',
  memories: '"On this day" and "Welcome home"',
  billing: 'Free trials ending, gifts, special offers',
  orders: 'The print shop: order placed, on its way, refunded',
  support: 'Contact-form notifications (and replies to people); the fallback',
  admin: "The admins' alerts: a daily job's problem, the shop, yearly reminders",
  hello: 'The public address on the site (receives only)',
  accounts: 'Signing up to outside services (receives only)',
  dmarc: 'DMARC reports (receives only)',
};

export const RECEIVE_ONLY_MAILBOXES = ['hello', 'accounts', 'dmarc'];

/** 'support' -> 'support@myplanetview.me' */
export const siteEmail = (mailbox) => `${mailbox}@${BusinessUrl}`;

// Each template and the mailbox it leaves from. A new template needs its line here (a test
// reads the templates folder); one missing goes from support@.
export const TEMPLATE_MAILBOX = {
  userVerificationEmail: 'account',
  userPasswordResetEmail: 'account',
  userChangeEmailConfirmation: 'account',
  mapBinnedEmail: 'account',
  deactivatedEmail: 'account',
  shareEmail: 'sharing',
  tripOfferEmail: 'sharing',
  travelCopyEmail: 'sharing',
  onThisDayEmail: 'memories',
  tripShareEmail: 'memories',
  trialEndingEmail: 'billing',
  trialRefusedEmail: 'billing',
  giftEmail: 'billing',
  giftPaymentFailedEmail: 'billing',
  dealEmail: 'billing',
  shopOrderEmail: 'orders',
  contactFormNotification: 'support',
  cronAlertEmail: 'admin',
  shopAlertEmail: 'admin',
  reminderEmail: 'admin',
  // Mux refusing videos (services/system/muxAlerts.js; 2 Jan 2027, the browser test run's finding 49)
  muxAlertEmail: 'admin',
};

const FALLBACK_MAILBOX = 'support';

/**
 * The address an email leaves from. `EMAIL_FROM` on the site's domain (as in production):
 * the template's own mailbox there. Any other (onboarding@resend.dev while the domain isn't
 * verified, a test address): `EMAIL_FROM` itself, unchanged.
 */
export function fromAddressFor(template, emailFrom) {
  const domain = String(emailFrom ?? '').split('@')[1]?.trim().toLowerCase();
  if (domain !== BusinessUrl.toLowerCase()) return emailFrom;
  return siteEmail(TEMPLATE_MAILBOX[template] ?? FALLBACK_MAILBOX);
}

/** Where contact-form notifications go: the setting when given, else support@. */
export const contactReceiver = (setting) => setting?.trim() || siteEmail('support');
