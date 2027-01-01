// POST /api/emails/resend-webhook (raw body, mounted before the JSON parser; docs/API.md
// "Bounces"; 26 Dec 2026): Resend's notice that an email bounced for good or was reported as
// spam. Checked with the webhook's signing secret (RESEND_WEBHOOK_SECRET); any other kind of
// notice is answered 200 and ignored, so Resend doesn't keep sending it.
import { verifyResendWebhook } from '../utils/emailBounces.js';
import { applyResendNotice } from '../services/email/bounces.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createEmailNoticeEvent } from '../event/travelUtils.js';

export const EMAIL_NOTICES_NOT_SET_UP = 'Email notices aren’t set up.';

const ACTION_WORDS = { bounced: 'Email Bounced', complained: 'Spam Reported' };

// Svix's names, or the Standard Webhooks ones
const header = (req, name) => req.get(`svix-${name}`) || req.get(`webhook-${name}`);

export const resendWebhookHandler = async (req, res) => {
  const secret = process.env.RESEND_WEBHOOK_SECRET;
  if (!secret) return res.status(503).json({ status: 'error', message: EMAIL_NOTICES_NOT_SET_UP });
  const raw = Buffer.isBuffer(req.body) ? req.body.toString('utf8') : '';
  const signed = verifyResendWebhook({
    id: header(req, 'id'),
    timestamp: header(req, 'timestamp'),
    signature: header(req, 'signature'),
    body: raw,
    secret,
  });
  if (!signed) return res.status(400).json({ status: 'fail', message: 'Bad signature.' });
  let event;
  try {
    event = JSON.parse(raw);
  } catch {
    return res.status(400).json({ status: 'fail', message: 'Bad body.' });
  }
  try {
    const { action, userIds } = await applyResendNotice(event);
    for (const userId of userIds) {
      logEvent(createEmailNoticeEvent({ user: null, action: ACTION_WORDS[action], targetId: userId }));
    }
    return res.json({ received: true, updated: userIds.length });
  } catch (err) {
    console.error('[email] webhook failed:', err.message);
    return res.status(500).json({ status: 'error', message: 'Webhook failed.' });
  }
};
