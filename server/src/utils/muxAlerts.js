// Mux refusing a person's video (2 Jan 2027, the browser test run's finding 49: Mux's account was
// full, so it refused every upload, the server threw Mux's reason away, and nothing told an admin;
// on the live site every video would have stopped quietly). The pure rules: what counts as Mux's
// own refusal, Mux's reason in words safe to log and email, and the admins' warning.
// services/system/muxAlerts.js records and sends it.
import { HOUR_MS } from './time.js';

/** At most one warning to the admins in this window, however many uploads Mux refuses. */
export const MUX_ALERT_WINDOW_MS = 6 * HOUR_MS;
/** The window's row in the shared rate_limit table (middleware/dbRateLimit.js rateLimitShared). */
export const MUX_ALERT_KEY = 'alert:mux-refused';
/** Each refusal's audit-log entry (domain system). */
export const MUX_REFUSED_ACTION = 'mux-refused';

/**
 * Mux's own refusal: a StreamApiError (services/stream/streamApi.js) carrying Mux's 4xx or 5xx,
 * or no status at all when Mux never answered. A person's own bad request (a cap, the wrong file
 * type, an expired ticket) is answered before Mux is asked, so it never gets here.
 */
export function isMuxRefusal(err) {
  if (err?.name !== 'StreamApiError') return false;
  if (err.muxStatus == null) return true;
  return Number.isInteger(err.muxStatus) && err.muxStatus >= 400 && err.muxStatus <= 599;
}

const REASON_MAX = 300;
// Mux's words can carry ids (a video's, an upload's, the photo id sent as the passthrough) and, in
// theory, anything the site sent it: none of that goes in the log's entry or an email
const EMAIL_LIKE = /[^\s@<>()[\]"']+@[^\s@<>()[\]"']+/g;
const UUID_LIKE = /\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b/gi;
// Mux's own ids: long runs of letters and digits (e.g. "a4nOgmxGWg6gULfc…"), never a plain word
const TOKEN_LIKE = /\b(?=[A-Za-z0-9_-]*\d)[A-Za-z0-9_-]{16,}\b/g;
// eslint-disable-next-line no-control-regex
const CONTROL = /[\u0000-\u001f\u007f]+/g;

/** Any words of Mux's (or the network's) made safe to keep: no ids or addresses, one line, 300 characters at most. */
export function cleanMuxReason(text) {
  if (typeof text !== 'string') return null;
  const words = text
    .replace(CONTROL, ' ')
    .replace(EMAIL_LIKE, '[address]')
    .replace(UUID_LIKE, '[id]')
    .replace(TOKEN_LIKE, '[id]')
    .replace(/\s+/g, ' ')
    .trim();
  if (!words) return null;
  return words.length > REASON_MAX ? `${words.slice(0, REASON_MAX - 1).trimEnd()}…` : words;
}

/**
 * Mux's reason from its error answer, `{ error: { type, messages } }`: "invalid_parameters:
 * …" (cleaned); null when it gave none.
 */
export function muxReasonFrom(answer) {
  const error = answer?.error;
  if (!error || typeof error !== 'object') return null;
  const messages = (Array.isArray(error.messages) ? error.messages : [error.message]).filter((m) => typeof m === 'string' && m.trim());
  const type = typeof error.type === 'string' ? error.type.trim() : '';
  return cleanMuxReason([type, messages.join(' ')].filter(Boolean).join(': '));
}

// What the person's video needed from Mux, by the controller's label (controllers/videos.js fromMux)
const STEPS = {
  'Start video upload': { key: 'upload', refused: 'Mux refused a new upload', silent: 'Mux didn’t answer when asked for a new upload' },
  'Save video': {
    key: 'save',
    refused: 'Mux refused to check an uploaded video before it was saved',
    silent: 'Mux didn’t answer when asked about an uploaded video before it was saved',
  },
};
const OTHER_STEP = { key: 'other', refused: 'Mux refused a request for a video', silent: 'Mux didn’t answer a request for a video' };

/**
 * One refusal in words, with nothing about the person: `{ step, muxStatus, reason, line }`, the
 * line "Mux refused a new upload (400): invalid_parameters: …".
 */
export function muxRefusalOf(label, err) {
  const step = STEPS[label] ?? OTHER_STEP;
  const muxStatus = Number.isInteger(err?.muxStatus) ? err.muxStatus : null;
  const reason = cleanMuxReason(err?.muxReason) ?? null;
  const what = muxStatus ? `${step.refused} (${muxStatus})` : step.silent;
  return { step: step.key, muxStatus, reason, line: `${what}: ${reason ?? 'Mux gave no reason.'}` };
}

/**
 * The admins' warning: `{ subject, heading, lines }` (the subject without the site's name). Only
 * the refusal's words, what it may mean and what to do: never a person's address, name, map or id.
 */
export function muxAlertWords(refusal, { windowMs = MUX_ALERT_WINDOW_MS } = {}) {
  const hours = Math.round(windowMs / HOUR_MS);
  return {
    subject: 'Mux is refusing videos',
    heading: 'Mux is refusing videos',
    lines: [
      refusal.line,
      'It may mean the Mux account is full (its plan’s limit of videos) or its API key has stopped working.',
      'No one can add videos to the site until it’s sorted: each upload is refused with “That video couldn’t be uploaded. Please try again later.” Photos still upload as normal.',
      'Check the Mux dashboard: its videos and its access tokens (MUX_TOKEN_ID and MUX_TOKEN_SECRET).',
      `This is the only warning for ${hours} hours, however many uploads are refused. Every refusal is in the audit log (search “${MUX_REFUSED_ACTION}”).`,
    ],
  };
}
