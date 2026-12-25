import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  RECEIVE_ONLY_MAILBOXES,
  SITE_MAILBOXES,
  TEMPLATE_MAILBOX,
  contactReceiver,
  fromAddressFor,
  siteEmail,
} from '../src/utils/emailAddresses.js';
import { BusinessUrl } from '../src/utils/constants/siteConstants.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const emailDir = path.join(here, '../src/services/email');
const templates = ['users', 'contact', 'admin'].flatMap((dir) =>
  fs.readdirSync(path.join(emailDir, dir)).filter((f) => f.endsWith('.handlebars')).map((f) => f.replace('.handlebars', ''))
);

describe('the site mailboxes', () => {
  it('are on the site domain', () => {
    expect(BusinessUrl).toBe('myplanetview.me');
    expect(siteEmail('support')).toBe('support@myplanetview.me');
  });

  it('give every template a mailbox, and name no template that has gone', () => {
    expect(templates.length).toBeGreaterThan(0);
    expect(Object.keys(TEMPLATE_MAILBOX).sort()).toEqual([...templates].sort());
  });

  it('send only from mailboxes on the list, never one that only receives', () => {
    for (const mailbox of Object.values(TEMPLATE_MAILBOX)) {
      expect(Object.keys(SITE_MAILBOXES)).toContain(mailbox);
      expect(RECEIVE_ONLY_MAILBOXES).not.toContain(mailbox);
    }
    for (const mailbox of RECEIVE_ONLY_MAILBOXES) expect(Object.keys(SITE_MAILBOXES)).toContain(mailbox);
  });

  it("match the client's public address (hello@)", () => {
    const constants = fs.readFileSync(path.join(here, '../../client/src/utils/constants/constants.js'), 'utf8');
    const [, address] = constants.match(/CompanyEmailAddress = '([^']+)'/);
    expect(address).toBe(siteEmail('hello'));
  });
});

describe('fromAddressFor', () => {
  const SITE_FROM = 'support@myplanetview.me';

  it('sends each kind of email from its own mailbox when EMAIL_FROM is on the site domain', () => {
    expect(fromAddressFor('userVerificationEmail', SITE_FROM)).toBe('account@myplanetview.me');
    expect(fromAddressFor('userPasswordResetEmail', SITE_FROM)).toBe('account@myplanetview.me');
    expect(fromAddressFor('shareEmail', SITE_FROM)).toBe('sharing@myplanetview.me');
    expect(fromAddressFor('onThisDayEmail', SITE_FROM)).toBe('memories@myplanetview.me');
    expect(fromAddressFor('trialEndingEmail', SITE_FROM)).toBe('billing@myplanetview.me');
    expect(fromAddressFor('shopOrderEmail', SITE_FROM)).toBe('orders@myplanetview.me');
    expect(fromAddressFor('contactFormNotification', SITE_FROM)).toBe('support@myplanetview.me');
    expect(fromAddressFor('cronAlertEmail', SITE_FROM)).toBe('admin@myplanetview.me');
  });

  it('reads the domain whatever its case, and ignores the mailbox EMAIL_FROM names', () => {
    expect(fromAddressFor('giftEmail', 'Hello@MyPlanetView.ME')).toBe('billing@myplanetview.me');
  });

  it('sends a template not on the list from support@', () => {
    expect(fromAddressFor('somethingNew', SITE_FROM)).toBe('support@myplanetview.me');
  });

  it('keeps any other EMAIL_FROM as it is (resend.dev while testing, a test address)', () => {
    expect(fromAddressFor('shareEmail', 'onboarding@resend.dev')).toBe('onboarding@resend.dev');
    expect(fromAddressFor('shareEmail', 'hello@example.test')).toBe('hello@example.test');
    expect(fromAddressFor('shareEmail', 'me@myplanetview.me.example')).toBe('me@myplanetview.me.example');
    expect(fromAddressFor('shareEmail', undefined)).toBeUndefined();
  });
});

describe('contactReceiver', () => {
  it('is the setting when there is one', () => {
    expect(contactReceiver('someone@example.test')).toBe('someone@example.test');
  });

  it('is support@ when the setting is empty or missing', () => {
    expect(contactReceiver(undefined)).toBe('support@myplanetview.me');
    expect(contactReceiver('')).toBe('support@myplanetview.me');
    expect(contactReceiver('  ')).toBe('support@myplanetview.me');
  });
});
