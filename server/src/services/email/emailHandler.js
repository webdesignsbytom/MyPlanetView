import 'dotenv/config';
import crypto from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
// Constants
import { BusinessName } from '../../utils/constants/siteConstants.js';
import { emailRef } from '../../utils/emailRef.js';
import { fromAddressFor } from '../../utils/emailAddresses.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

// Email goes out through Resend (resend.com). It needs RESEND_API_KEY and EMAIL_FROM. With
// EMAIL_FROM on the site's domain (support@myplanetview.me), each email leaves from its own
// mailbox there (account@, sharing@, billing@...: utils/emailAddresses.js). Any other address
// (Resend's test sender, before the domain is verified there) is used for every email as it is.
const RESEND_API_KEY = process.env.RESEND_API_KEY;
const EMAIL_FROM = process.env.EMAIL_FROM;
const canSend = Boolean(RESEND_API_KEY && EMAIL_FROM);

// Production refuses to start without them, so a deploy can't quietly drop every email.
// Locally the server starts anyway, and each email is logged instead of sent.
if (process.env.NODE_ENV === 'production' && !canSend) {
  throw new Error('RESEND_API_KEY and EMAIL_FROM must be set to send email');
}

// Each kind of email and the folder its templates live in
const EMAIL_PROFILES = {
  userAdmin: { templatesDir: 'users' }, // share invites
  userVerify: { templatesDir: 'users' },
  userReset: { templatesDir: 'users' },
  userChangeEmail: { templatesDir: 'users' }, // to the current address before an email change
  memories: { templatesDir: 'users' }, // "On this day" (docs/API.md "Emails"), with an unsubscribe link
  billing: { templatesDir: 'users' }, // about the account's own plan: a free trial ending (docs/API.md "Free trials")
  contact: { templatesDir: 'contact' },
  alerts: { templatesDir: 'admin' }, // to the site's admins: a daily job went wrong
};

// The Resend SDK and Handlebars load on the first email, not at start-up: most requests
// send none, and both slow a cold start.
let clientPromise = null;
const getClient = () =>
  (clientPromise ??= import('resend')
    .then(({ Resend }) => new Resend(RESEND_API_KEY))
    .catch((err) => {
      clientPromise = null;
      throw err;
    }));

let handlebarsPromise = null;
const getHandlebars = () =>
  (handlebarsPromise ??= import('handlebars')
    .then((mod) => mod.default ?? mod)
    .catch((err) => {
      handlebarsPromise = null;
      throw err;
    }));

// Compiled templates, by file. Template names come from the code, never from a request.
const TEMPLATE_NAME = /^[A-Za-z0-9-]+$/;
const templateCache = new Map();

async function renderTemplate(templatesDir, template, context) {
  if (!TEMPLATE_NAME.test(template)) throw new Error(`Bad template name: "${template}"`);
  const file = path.join(__dirname, templatesDir, `${template}.handlebars`);
  let compiled = templateCache.get(file);
  if (!compiled) {
    const Handlebars = await getHandlebars();
    compiled = Handlebars.compile(await fs.readFile(file, 'utf8'));
    templateCache.set(file, compiled);
  }
  return compiled(context);
}

// The links a person acts on, logged when running locally without Resend (to verify a
// test account, say)
const ACTION_LINKS = ['confirmationUrl', 'resetUrl', 'actionUrl'];

function logInsteadOfSending(profileKey, recipient, subject, context) {
  console.log(`[email:${profileKey}] not sent (no RESEND_API_KEY / EMAIL_FROM): "${subject}" to ${emailRef(recipient)}`);
  for (const key of ACTION_LINKS) {
    if (context[key]) console.log(`  ${key}: ${context[key]}`);
  }
}

const MAX_SEND_ATTEMPTS = 3;
const RETRY_DELAY_MS = [1000, 3000]; // wait before attempt 2, then attempt 3

// Retry what may pass a moment later: network failures, Resend's rate limit and its own
// errors. Never a quota, address, key or validation error.
const isRetryable = (error) =>
  error.statusCode == null || error.statusCode >= 500 || error.name === 'rate_limit_exceeded';

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// Send one email. Never throws: returns true once Resend accepts it, false otherwise. A
// `report` object, when given, is told why it wasn't sent (`report.error`: Resend's error name,
// such as daily_quota_exceeded), so a run of many can stop at the quota.
async function sendEmail(profileKey, recipient, subject, template, context = {}, { replyTo, headers, report } = {}) {
  let html;
  try {
    const profile = EMAIL_PROFILES[profileKey];
    if (!profile) throw new Error(`Unknown email profile: "${profileKey}"`);
    if (!recipient) throw new Error('No recipient');
    html = await renderTemplate(profile.templatesDir, template, context);
  } catch (err) {
    console.error(`[email:${profileKey}] failed to send "${template}" to ${emailRef(recipient)}:`, err);
    if (report) report.error = 'not_rendered';
    return false;
  }

  if (!canSend) {
    logInsteadOfSending(profileKey, recipient, subject, context);
    return false;
  }

  const payload = {
    from: `${BusinessName} <${fromAddressFor(template, EMAIL_FROM)}>`,
    to: recipient,
    subject,
    html,
    ...(replyTo ? { replyTo } : {}),
    // List-Unsubscribe and its one-click partner, on emails people can stop (docs/API.md "Emails")
    ...(headers ? { headers } : {}),
  };
  // One key for every attempt, so a retry after a lost reply can't send the email twice
  const idempotencyKey = `${profileKey}-${template}-${crypto.randomUUID()}`;

  for (let attempt = 1; attempt <= MAX_SEND_ATTEMPTS; attempt++) {
    let error;
    try {
      ({ error } = await (await getClient()).emails.send(payload, { idempotencyKey }));
    } catch (err) {
      error = { name: 'application_error', statusCode: null, message: err?.message || String(err) };
    }

    if (!error) {
      console.log(`[email:${profileKey}] sent "${template}" to ${emailRef(recipient)}`);
      return true;
    }

    const willRetry = attempt < MAX_SEND_ATTEMPTS && isRetryable(error);
    console.error(
      `[email:${profileKey}] failed to send "${template}" to ${emailRef(recipient)}` +
        ` (attempt ${attempt}/${MAX_SEND_ATTEMPTS}${willRetry ? ', retrying...' : ''}):`,
      `${error.name} ${error.statusCode ?? ''} ${error.message}`.trim()
    );
    if (!willRetry) {
      if (report) report.error = error.name || 'application_error';
      return false;
    }
    await sleep(RETRY_DELAY_MS[attempt - 1]);
  }

  return false;
}

// Per-profile send wrappers (the rest of the server only uses these)
export const sendUserEmail = (recipient, subject, template, context) =>
  sendEmail('userAdmin', recipient, subject, template, context);

export const sendUserVerificationEmail = (recipient, subject, template, context) =>
  sendEmail('userVerify', recipient, subject, template, context);

export const sendUserPasswordResetEmail = (recipient, subject, template, context) =>
  sendEmail('userReset', recipient, subject, template, context);

export const sendUserChangeEmailConfirmation = (recipient, subject, template, context) =>
  sendEmail('userChangeEmail', recipient, subject, template, context);

// "On this day" and "Welcome home" (docs/API.md "Emails"): `headers` carries List-Unsubscribe;
// `report` hears why one wasn't sent (sendEmail)
export const sendMemoryEmail = (recipient, subject, template, context, { headers, report } = {}) =>
  sendEmail('memories', recipient, subject, template, context, { headers, report });

// About the account's own plan: its free trial ending (services/billing/trials.js). No
// unsubscribe link: it's about the account itself, two emails a trial. `report` as above.
export const sendBillingEmail = (recipient, subject, template, context, { report } = {}) =>
  sendEmail('billing', recipient, subject, template, context, { report });

// To an admin: a daily job went wrong (services/system/cronRuns.js)
export const sendAlertEmail = (recipient, subject, template, context = {}) =>
  sendEmail('alerts', recipient, subject, template, context);

// Replying to a contact-form notification goes to the person who sent the form
export const sendContactEmail = (recipient, subject, template, context = {}) =>
  sendEmail('contact', recipient, subject, template, context, {
    replyTo: typeof context.email === 'string' && context.email.includes('@') ? context.email : undefined,
  });
