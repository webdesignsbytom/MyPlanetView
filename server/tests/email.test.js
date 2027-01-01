import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';

// Settings so the handler sends (to the fake client below) instead of only logging
vi.hoisted(() => {
  process.env.RESEND_API_KEY = 're_test_key';
  process.env.EMAIL_FROM = 'hello@example.test';
});

// Fake Resend client: records each send and answers with the next queued result
// (success when the queue is empty). The real templates still render.
const fake = vi.hoisted(() => ({ sent: [], results: [] }));
vi.mock('resend', () => ({
  Resend: class {
    constructor() {
      this.emails = {
        send: async (payload, options) => {
          fake.sent.push({ ...payload, options });
          return fake.results.shift() ?? { data: { id: 'test-id' }, error: null };
        },
      };
    }
  },
}));

const { sendBillingEmail, sendContactEmail, sendUserChangeEmailConfirmation, sendUserEmail } = await import('../src/services/email/emailHandler.js');
const { trialRefusedEmail } = await import('../src/services/billing/trialCards.js');

const CONTACT = {
  title: 'New Contact Form Received',
  name: 'Ada Lovelace',
  email: 'ada@example.test',
  message: 'Hello from the contact form',
  businessName: 'Test Co',
  // As the app passes them (siteConstants.js): the bare host to show, the full address to link
  businessUrl: 'example.test',
  businessSiteUrl: 'https://example.test',
  year: 2026,
};

const failure = (name, statusCode) => ({ data: null, error: { name, statusCode, message: name } });

beforeEach(() => {
  fake.sent.length = 0;
  fake.results.length = 0;
  vi.spyOn(console, 'log').mockImplementation(() => {});
  vi.spyOn(console, 'error').mockImplementation(() => {});
});

afterEach(() => {
  vi.restoreAllMocks();
});

describe('emailHandler: real templates, faked Resend', () => {
  it('renders contactFormNotification.handlebars and sends it from EMAIL_FROM', async () => {
    const ok = await sendContactEmail('admin@example.test', 'New Contact Form Received', 'contactFormNotification', CONTACT);

    expect(ok).toBe(true);
    expect(fake.sent).toHaveLength(1);
    const [sent] = fake.sent;
    expect(sent.to).toBe('admin@example.test');
    expect(sent.from).toMatch(/<hello@example\.test>$/);
    expect(sent.subject).toBe('New Contact Form Received');
    expect(sent.html).toContain('Ada Lovelace');
    expect(sent.html).toContain('ada@example.test');
    expect(sent.html).toContain('Hello from the contact form');
    expect(sent.html).toContain('Test Co');
    // The footer links the site with its scheme (a bare host is a relative link in a mail client)
    expect(sent.html).toContain('href="https://example.test">example.test</a>');
    expect(sent.html).not.toContain('Attached picture');
  });

  it('names an attached picture with a link to the admin page, never the picture itself', async () => {
    await sendContactEmail('admin@example.test', 'x', 'contactFormNotification', {
      ...CONTACT,
      hasImage: true,
      adminUrl: 'https://example.test/admin/contact-forms',
    });
    const [sent] = fake.sent;
    expect(sent.html).toContain('Attached picture');
    expect(sent.html).toContain('href="https://example.test/admin/contact-forms"');
    // The picture is in the private bucket: no link to it, and no <img> of it
    expect(sent.html).not.toMatch(/<img[^>]*contact/i);
  });

  it('sets reply-to on a contact notification to the person who sent the form', async () => {
    await sendContactEmail('admin@example.test', 'x', 'contactFormNotification', CONTACT);
    expect(fake.sent[0].replyTo).toBe('ada@example.test');
  });

  it('omits the image block when no image was attached (handlebars {{#if}})', async () => {
    await sendContactEmail('admin@example.test', 'x', 'contactFormNotification', { ...CONTACT, message: 'no image attached' });
    expect(fake.sent[0].html).not.toContain('<img');
  });

  // 26 Dec 2026: one free trial per card (services/billing/trialCards.js)
  it('renders trialRefusedEmail.handlebars: nothing charged, the plan unchanged, a link to the plans', async () => {
    const email = trialRefusedEmail({ name: 'Hannah' });
    expect(await sendBillingEmail('hannah@example.test', email.subject, 'trialRefusedEmail', email.context)).toBe(true);
    const [sent] = fake.sent;
    expect(sent.subject).toBe('Your free trial wasn’t started');
    expect(sent.html).toContain('Hello Hannah,');
    expect(sent.html).toMatch(/wasn’t\s+started and nothing was charged/);
    expect(sent.html).toContain('Business or First Class');
    expect(sent.html).toMatch(/href=["'][^"']*\/account#account-plan-heading["']/);
  });

  it('returns false (does not throw) for a template that does not exist', async () => {
    const ok = await sendContactEmail('admin@example.test', 'x', 'does-not-exist', {});
    expect(ok).toBe(false);
    expect(fake.sent).toHaveLength(0);
  });

  it('returns false without sending when there is no recipient', async () => {
    const ok = await sendContactEmail(undefined, 'x', 'contactFormNotification', CONTACT);
    expect(ok).toBe(false);
    expect(fake.sent).toHaveLength(0);
  });

  // Waits the real one-second retry delay
  it('retries a Resend server error with the same idempotency key, then succeeds', async () => {
    fake.results.push(failure('internal_server_error', 500));
    const ok = await sendUserEmail('friend@example.test', 'Shared', 'shareEmail', { title: 'Shared', email: 'friend@example.test' });

    expect(ok).toBe(true);
    expect(fake.sent).toHaveLength(2);
    expect(fake.sent[0].options.idempotencyKey).toBeTruthy();
    expect(fake.sent[1].options.idempotencyKey).toBe(fake.sent[0].options.idempotencyKey);
  });

  // Audit 2 (22 Dec 2026), S1: never an email address in a log, sent or failed
  it('logs a reference for the address, never the address, when it sends or fails', async () => {
    const logged = () =>
      [...console.log.mock.calls, ...console.error.mock.calls].map((args) => args.map(String).join(' ')).join('\n');
    await sendUserEmail('friend@example.test', 'x', 'shareEmail', {});
    fake.results.push(failure('validation_error', 422));
    await sendUserEmail('friend@example.test', 'x', 'shareEmail', {});
    await sendUserEmail('friend@example.test', 'x', 'does-not-exist', {});
    expect(logged()).toMatch(/sent "shareEmail" to email#[0-9a-f]{12}/);
    expect(logged()).toMatch(/failed to send "shareEmail" to email#[0-9a-f]{12}/);
    expect(logged()).toMatch(/failed to send "does-not-exist" to email#[0-9a-f]{12}/);
    expect(logged()).not.toContain('@');
  });

  it('does not retry a validation error or a used-up quota', async () => {
    fake.results.push(failure('validation_error', 422));
    expect(await sendUserEmail('friend@example.test', 'x', 'shareEmail', {})).toBe(false);
    expect(fake.sent).toHaveLength(1);

    fake.sent.length = 0;
    fake.results.push(failure('daily_quota_exceeded', 429));
    expect(await sendUserEmail('friend@example.test', 'x', 'shareEmail', {})).toBe(false);
    expect(fake.sent).toHaveLength(1);
  });

  it('renders the change-email confirmation for the current address, with both addresses and the link', async () => {
    const ok = await sendUserChangeEmailConfirmation('old@example.test', 'Confirm your new email address', 'userChangeEmailConfirmation', {
      title: 'Confirm your new email address',
      email: 'old@example.test',
      newEmail: 'new@example.test',
      confirmationUrl: 'https://example.test/verify-email-address/u1/tok?change=confirm',
      expiryTime: '15 Nov 2026, 10:00',
      businessName: 'Test Co',
      businessUrl: 'https://example.test',
      year: 2026,
    });

    expect(ok).toBe(true);
    const [sent] = fake.sent;
    expect(sent.to).toBe('old@example.test');
    expect(sent.html).toContain('old@example.test');
    expect(sent.html).toContain('new@example.test');
    // Handlebars escapes the link's & and = as entities
    expect(sent.html).toContain('https://example.test/verify-email-address/u1/tok?change&#x3D;confirm');
    expect(sent.html).toContain('15 Nov 2026, 10:00');
  });

  it('escapes a hostile name in the share email body', async () => {
    await sendUserEmail('friend@example.test', 'x', 'shareEmail', { sharerName: '<b>Boss</b>', resourceKind: 'a map' });
    expect(fake.sent[0].html).toContain('&lt;b&gt;Boss&lt;/b&gt; shared a map with you');
    expect(fake.sent[0].html).not.toContain('<b>Boss</b>');
  });
});
