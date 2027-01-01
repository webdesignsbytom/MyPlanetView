// Mux refusing a person's video (2 Jan 2027, the browser test run's finding 49: Mux's account was
// full, so it refused every upload, and nothing told an admin; on the live site every video would
// have stopped quietly). Every refusal goes in the server's log and the audit log (domain system,
// action mux-refused: Mux's status and reason, nothing about the person), and the first in each
// 6-hour window is emailed to the admins too. The window is a row in the shared rate_limit table,
// counted in one statement, so Vercel's many instances can't each send one; the daily clean-up
// removes it once it has passed. Run after the reply (runAfterResponse). Never throws.
import { createAppEvent } from '../../event/events.js';
import { DOMAINS } from '../../utils/responses/responses.js';
import { MUX_ALERT_KEY, MUX_ALERT_WINDOW_MS, MUX_REFUSED_ACTION, isMuxRefusal, muxAlertWords, muxRefusalOf } from '../../utils/muxAlerts.js';
import { clearSharedLimit, rateLimitShared } from '../../middleware/dbRateLimit.js';
import { findAlertRecipients } from '../../domain/admin.js';
import { sendAlertEmail } from '../email/emailHandler.js';
import { FRONTEND_ORIGINS } from '../../utils/config.js';
import { BusinessName, FrontendUrl, LogoUrl } from '../../utils/constants/siteConstants.js';
import { formatDayTime } from '../../utils/dates.js';

const siteOrigin = () => FRONTEND_ORIGINS[0] ?? FrontendUrl;

/** The email to each admin; true when at least one went. */
async function warnAdmins(refusal, now) {
  const recipients = await findAlertRecipients();
  const words = muxAlertWords(refusal);
  const context = {
    title: words.heading,
    heading: words.heading,
    when: `${formatDayTime(now)} UTC`,
    lines: words.lines,
    adminUrl: `${siteOrigin()}/admin/events`,
    businessName: BusinessName,
    logoUrl: LogoUrl,
    year: now.getUTCFullYear(),
  };
  const sent = await Promise.all(recipients.map((to) => sendAlertEmail(to, `${BusinessName}: ${words.subject}`, 'muxAlertEmail', context)));
  return sent.some(Boolean);
}

/**
 * Report `err`, thrown while asking Mux for what a person's video needed (`label`, the
 * controller's: 'Start video upload' or 'Save video'). Anything but Mux's own refusal is ignored.
 * -> `{ reported, warned }`
 */
export async function reportMuxRefusal(label, err, now = new Date()) {
  if (!isMuxRefusal(err)) return { reported: false, warned: false };
  const refusal = muxRefusalOf(label, err);
  console.error(`[mux] ${refusal.line}`);

  let warned = false;
  try {
    // Fails open: a database that can't count sends the warning (a repeat beats none)
    const window = await rateLimitShared({ key: MUX_ALERT_KEY, windowMs: MUX_ALERT_WINDOW_MS, max: 1 });
    if (window.ok) {
      warned = await warnAdmins(refusal, now);
      // No email went (no admins found, or Resend failed): the next refusal tries again
      if (!warned) await clearSharedLimit(MUX_ALERT_KEY);
    }
  } catch (alertErr) {
    console.error('[mux] admins not told:', alertErr?.message ?? alertErr);
    await clearSharedLimit(MUX_ALERT_KEY);
  }

  try {
    await createAppEvent({
      level: 'ERROR',
      domain: DOMAINS.system,
      action: MUX_REFUSED_ACTION,
      message: refusal.line,
      statusCode: 502,
      metadata: { step: refusal.step, muxStatus: refusal.muxStatus, reason: refusal.reason, adminsWarned: warned },
    });
  } catch (eventErr) {
    console.error('[mux] refusal not recorded:', eventErr?.message ?? eventErr);
  }
  return { reported: true, warned };
}
