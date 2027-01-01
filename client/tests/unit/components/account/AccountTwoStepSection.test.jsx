import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, cleanup, fireEvent, render } from '@testing-library/react';
import { AuthContext } from '@/auth/AuthContext';
import AccountTwoStepSection from '@/components/account/AccountTwoStepSection';
import { authValue, signedIn } from '../../pages/renderPage';

// The QR code is drawn by its own component (TwoStepQrCode.test.jsx)
vi.mock('@/components/account/TwoStepQrCode', () => ({ default: ({ uri }) => <p data-qr-for={uri} /> }));
vi.mock('@/utils/functions/saveTextFile', () => ({ saveTextFile: vi.fn() }));
import { saveTextFile } from '@/utils/functions/saveTextFile';

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

const URI = 'otpauth://totp/My%20Planet%20View%3Aa%40b.co?secret=JBSWY3DPEHPK3PXP&issuer=My%20Planet%20View';
const CODES = ['aaaaa-11111', 'bbbbb-22222'];

function section(user, fns = {}) {
  const auth = { ...signedIn(user), ...fns };
  render(
    <AuthContext.Provider value={auth}>
      <AccountTwoStepSection />
    </AuthContext.Provider>,
  );
  return auth;
}

const root = () => document.querySelector('[data-two-step]');
const button = (text) => [...document.querySelectorAll('button')].find((b) => b.textContent === text);
const click = (text) => act(async () => fireEvent.click(button(text)));
const type = (id, value) => fireEvent.change(document.getElementById(id), { target: { value } });
const submit = (selector) => act(async () => fireEvent.submit(document.querySelector(selector)));
const alertText = () => document.querySelector('[role="alert"], [role="status"]')?.textContent ?? '';

describe('AccountTwoStepSection', () => {
  it('when off: says what it is, and sets it up from the password to the app’s first code', async () => {
    const auth = section(
      { twoFactorEnabled: false },
      {
        startTwoStep: vi.fn(async () => ({ ok: true, totpURI: URI, backupCodes: CODES })),
        confirmTwoStep: vi.fn(async () => ({ ok: true })),
      },
    );
    expect(root().dataset.twoStep).toBe('off');
    expect(document.querySelector('[data-account-row="two-step"] h3').textContent).toBe('Two-step sign-in is off');
    // No turning off or new codes while it's off
    expect(button('New backup codes')).toBeUndefined();
    expect(button('Turn off')).toBeUndefined();

    await click('Set it up');
    await submit('[data-two-step-password]');
    expect(auth.startTwoStep).not.toHaveBeenCalled();
    expect(document.body.textContent).toContain('Enter your password.');

    type('twoStepPassword', '12345678');
    await submit('[data-two-step-password]');
    expect(auth.startTwoStep).toHaveBeenCalledWith('12345678');
    // The app's link as a QR code and its key; the backup codes, to save or copy
    expect(document.querySelector('[data-qr-for]').dataset.qrFor).toBe(URI);
    expect(document.querySelector('[data-two-step-key]').textContent).toBe('JBSW Y3DP EHPK 3PXP');
    expect(document.querySelector(`a[href="${URI}"]`)).toBeTruthy();
    expect([...document.querySelectorAll('[data-backup-codes] li')].map((li) => li.textContent)).toEqual(CODES);
    await click('Save as a file');
    expect(saveTextFile).toHaveBeenCalledWith(expect.stringContaining('aaaaa-11111\nbbbbb-22222'), 'my-planet-view-backup-codes.txt');

    type('twoStepCode', '654321');
    await submit('[data-two-step-confirm]');
    expect(auth.confirmTwoStep).toHaveBeenCalledWith('654321');
    expect(document.querySelector('[data-two-step-confirm]')).toBeNull();
    expect(alertText()).toContain('Two-step sign-in is on.');
  });

  it('shows the server’s words when the password or the code is wrong, and cancels back', async () => {
    const auth = section(
      { twoFactorEnabled: false },
      {
        startTwoStep: vi.fn(async () => ({ ok: false, error: 'Invalid password' })),
      },
    );
    await click('Set it up');
    type('twoStepPassword', 'wrong-one');
    await submit('[data-two-step-password]');
    expect(auth.startTwoStep).toHaveBeenCalledTimes(1);
    expect(alertText()).toContain('Invalid password');
    await click('Cancel');
    expect(document.querySelector('[data-two-step-password]')).toBeNull();
    expect(button('Set it up')).toBeTruthy();
  });

  // 2 Jan 2027, the browser test run's finding 43: an old message never stays beside a new error
  it('drops the last try’s message at a field’s error or an edit', async () => {
    section({ twoFactorEnabled: false }, { startTwoStep: vi.fn(async () => ({ ok: false, error: 'Invalid password' })) });
    const ticket = () => document.querySelector('[data-account-alert]');
    await click('Set it up');
    type('twoStepPassword', 'wrong-one');
    await submit('[data-two-step-password]');
    expect(ticket().textContent).toContain('Invalid password');
    type('twoStepPassword', '');
    expect(ticket()).toBeNull();
    await submit('[data-two-step-password]');
    expect(document.getElementById('twoStepPassword-error').textContent).toBe('Enter your password.');
    expect(ticket()).toBeNull();
  });

  it('drops a wrong code’s message once a new code is typed', async () => {
    section(
      { twoFactorEnabled: false },
      {
        startTwoStep: vi.fn(async () => ({ ok: true, totpURI: URI, backupCodes: CODES })),
        confirmTwoStep: vi.fn(async () => ({ ok: false, error: 'Invalid code' })),
      },
    );
    const ticket = () => document.querySelector('[data-account-alert]');
    await click('Set it up');
    type('twoStepPassword', '12345678');
    await submit('[data-two-step-password]');
    type('twoStepCode', '111111');
    await submit('[data-two-step-confirm]');
    expect(ticket().textContent).toContain('Invalid code');
    type('twoStepCode', '22');
    expect(ticket()).toBeNull();
  });

  it('when on for a member: new backup codes and turning it off, each by the password', async () => {
    const auth = section(
      { twoFactorEnabled: true, twoFactorVerified: true },
      {
        renewBackupCodes: vi.fn(async () => ({ ok: true, backupCodes: ['ccccc-33333'] })),
        stopTwoStep: vi.fn(async () => ({ ok: true })),
      },
    );
    expect(root().dataset.twoStep).toBe('on');
    expect(document.querySelector('[data-account-row="two-step"] h3').textContent).toBe('Two-step sign-in is on');
    expect(button('Set it up')).toBeUndefined();

    await click('New backup codes');
    type('twoStepPassword', '12345678');
    await submit('[data-two-step-password]');
    expect(auth.renewBackupCodes).toHaveBeenCalledWith('12345678');
    expect([...document.querySelectorAll('[data-backup-codes] li')].map((li) => li.textContent)).toEqual(['ccccc-33333']);
    await click('Done');
    expect(document.querySelector('[data-backup-codes]')).toBeNull();

    await click('Turn off');
    type('twoStepPassword', '12345678');
    await submit('[data-two-step-password]');
    expect(auth.stopTwoStep).toHaveBeenCalledWith('12345678');
    expect(alertText()).toContain('Two-step sign-in is off.');
  });

  it('when on for staff: no turning it off, and says a developer can reset a lost app', () => {
    section({ role: 'ADMIN', twoFactorEnabled: true, twoFactorVerified: true });
    expect(button('Turn off')).toBeUndefined();
    expect(button('New backup codes')).toBeTruthy();
    expect(document.body.textContent).toContain('Staff accounts keep it on');
  });

  it('when off for staff: says the admin pages need it', () => {
    section({ role: 'DEVELOPER', twoFactorEnabled: false });
    expect(document.body.textContent).toContain('Staff accounts need it for the admin pages.');
  });

  it('copies the backup codes for a password manager', async () => {
    const writeText = vi.fn(async () => {});
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
    section({ twoFactorEnabled: true, twoFactorVerified: true }, { renewBackupCodes: vi.fn(async () => ({ ok: true, backupCodes: CODES })) });
    await click('New backup codes');
    type('twoStepPassword', '12345678');
    await submit('[data-two-step-password]');
    await click('Copy');
    expect(writeText).toHaveBeenCalledWith('aaaaa-11111\nbbbbb-22222');
    expect(button('Copied')).toBeTruthy();
  });

  it('is signed out as nothing at all to do', () => {
    render(
      <AuthContext.Provider value={authValue()}>
        <AccountTwoStepSection />
      </AuthContext.Provider>,
    );
    expect(root().dataset.twoStep).toBe('off');
  });
});
