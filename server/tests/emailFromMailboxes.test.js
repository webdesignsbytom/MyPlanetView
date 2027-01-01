import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';

// EMAIL_FROM on the site's own domain, as in production: each email leaves from its own
// mailbox (utils/emailAddresses.js). email.test.js covers any other EMAIL_FROM.
vi.hoisted(() => {
  process.env.RESEND_API_KEY = 're_test_key';
  process.env.EMAIL_FROM = 'support@myplanetview.me';
});

const fake = vi.hoisted(() => ({ sent: [] }));
vi.mock('resend', () => ({
  Resend: class {
    constructor() {
      this.emails = {
        send: async (payload) => {
          fake.sent.push(payload);
          return { data: { id: 'test-id' }, error: null };
        },
      };
    }
  },
}));

const { sendAlertEmail, sendContactEmail, sendUserEmail, sendUserVerificationEmail } = await import('../src/services/email/emailHandler.js');

beforeEach(() => {
  fake.sent.length = 0;
  vi.spyOn(console, 'log').mockImplementation(() => {});
  vi.spyOn(console, 'error').mockImplementation(() => {});
});

afterEach(() => {
  vi.restoreAllMocks();
});

describe('emailHandler with EMAIL_FROM on the site domain', () => {
  it('sends each kind from its own mailbox, under the site name', async () => {
    await sendUserVerificationEmail('jo@example.test', 'Verify', 'userVerificationEmail', { title: 'Verify' });
    await sendUserEmail('jo@example.test', 'Shared', 'shareEmail', { title: 'Shared' });
    await sendAlertEmail('admin@example.test', 'Alert', 'cronAlertEmail', { title: 'Alert' });
    await sendContactEmail('support@myplanetview.me', 'Contact', 'contactFormNotification', { title: 'Contact', email: 'jo@example.test' });

    expect(fake.sent.map((m) => m.from)).toEqual([
      'My Planet View <account@myplanetview.me>',
      'My Planet View <sharing@myplanetview.me>',
      'My Planet View <admin@myplanetview.me>',
      'My Planet View <support@myplanetview.me>',
    ]);
    // A reply to a contact notification still goes to the person who wrote
    expect(fake.sent[3].replyTo).toBe('jo@example.test');
  });
});
