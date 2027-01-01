import { beforeEach, describe, expect, it, vi } from 'vitest';

// Resend's notices applied (services/email/bounces.js; docs/API.md "Bounces"), the database mocked
vi.mock('../src/domain/emailBounces.js', () => ({
  findUsersByEmails: vi.fn(),
  markEmailBouncedInDB: vi.fn(),
  turnOffOptionalEmailsInDB: vi.fn(),
}));

const { applyResendNotice } = await import('../src/services/email/bounces.js');
const domain = await import('../src/domain/emailBounces.js');

const NOW = new Date('2026-12-26T02:00:00Z');
const ANN = { id: 'u-ann', email: 'ann@example.com' };
const bounce = (type, to = ['Ann@Example.com']) => ({ type: 'email.bounced', data: { to, bounce: { type } } });

describe('applyResendNotice', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    domain.findUsersByEmails.mockResolvedValue([ANN]);
  });

  it('notes a permanent bounce on the account, with its address as it was', async () => {
    expect(await applyResendNotice(bounce('Permanent'), { now: NOW })).toEqual({ action: 'bounced', userIds: ['u-ann'] });
    expect(domain.findUsersByEmails).toHaveBeenCalledWith(['ann@example.com']);
    expect(domain.markEmailBouncedInDB).toHaveBeenCalledWith('u-ann', 'ann@example.com', NOW);
    expect(domain.turnOffOptionalEmailsInDB).not.toHaveBeenCalled();
  });

  it('switches every email they can stop off on a spam report, kept as "spam-report"', async () => {
    const event = { type: 'email.complained', data: { to: ['ann@example.com'] } };
    expect(await applyResendNotice(event, { now: NOW })).toEqual({ action: 'complained', userIds: ['u-ann'] });
    expect(domain.turnOffOptionalEmailsInDB).toHaveBeenCalledWith('u-ann', { at: NOW, via: 'spam-report' });
    expect(domain.markEmailBouncedInDB).not.toHaveBeenCalled();
  });

  it('does nothing for a bounce that may still get through, or any other notice', async () => {
    for (const event of [bounce('Transient'), bounce('Undetermined'), { type: 'email.delivered', data: { to: ['ann@example.com'] } }]) {
      expect(await applyResendNotice(event, { now: NOW })).toEqual({ action: null, userIds: [] });
    }
    expect(domain.findUsersByEmails).not.toHaveBeenCalled();
  });

  it('changes nothing for an address with no account', async () => {
    domain.findUsersByEmails.mockResolvedValue([]);
    expect(await applyResendNotice(bounce('Permanent', ['support@myplanetview.me']), { now: NOW })).toEqual({ action: 'bounced', userIds: [] });
    expect(domain.markEmailBouncedInDB).not.toHaveBeenCalled();
  });
});
