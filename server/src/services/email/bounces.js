// What Resend's webhook tells the site (docs/API.md "Bounces"; 26 Dec 2026): an address that
// bounced for good is noted on its account, so "On this day", "Welcome home" and special offers
// stop going to it and the account page asks for a working one; a spam report switches off every
// email the person can stop. Emails about the account itself aren't held back here: Resend's own
// list of bounced and reporting addresses stops those.
import { bounceAction, eventRecipients } from '../../utils/emailBounces.js';
import { OFFER_EMAILS_VIA } from '../../utils/offerEmails.js';
import { findUsersByEmails, markEmailBouncedInDB, turnOffOptionalEmailsInDB } from '../../domain/emailBounces.js';

/**
 * Apply one checked notice. -> `{ action, userIds }`: 'bounced', 'complained' or null (nothing
 * to do), and the accounts changed. An address with no account (a contact-form notice to the
 * site's own mailbox) changes nothing. Applying the same notice twice changes nothing more.
 */
export async function applyResendNotice(event, { now = new Date() } = {}) {
  const action = bounceAction(event);
  if (!action) return { action: null, userIds: [] };
  const users = await findUsersByEmails(eventRecipients(event));
  for (const user of users) {
    if (action === 'bounced') await markEmailBouncedInDB(user.id, user.email, now);
    else await turnOffOptionalEmailsInDB(user.id, { at: now, via: OFFER_EMAILS_VIA.spamReport });
  }
  return { action, userIds: users.map((user) => user.id) };
}
