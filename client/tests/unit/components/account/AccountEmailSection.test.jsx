import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import AccountEmailSection from '@/components/account/AccountEmailSection';
import { AuthContext } from '@/auth/AuthContext';

const open = (user, auth = {}) => {
  const value = { user, resendVerificationEmail: vi.fn(), changeEmail: vi.fn(), ...auth };
  render(
    <AuthContext.Provider value={value}>
      <AccountEmailSection />
    </AuthContext.Provider>,
  );
  return value;
};

describe('AccountEmailSection', () => {
  it('says a verified address is verified, with no resend button', () => {
    open({ email: 'sam@example.com', emailVerified: true });
    expect(screen.getByText('Your email address is verified.')).toBeTruthy();
    expect(screen.queryByText('Resend verification email')).toBeNull();
    // The address and its status as a boarding pass's fields, the status a stamp (20 Dec 2026)
    expect(document.querySelector('[data-account-fact="current"] dd').textContent).toBe('sam@example.com');
    expect(document.querySelector('[data-email-status]').getAttribute('data-email-status')).toBe('verified');
    expect(document.querySelector('[data-email-status]').textContent).toBe('Verified');
    // The change-email form is underneath, under its own heading
    expect(screen.getByRole('heading', { level: 3, name: 'Change your email' })).toBeTruthy();
    expect(screen.getByLabelText(/New email address/)).toBeTruthy();
  });

  it('sends the verification email again and says where', async () => {
    const auth = open({ email: 'sam@example.com', emailVerified: false }, { resendVerificationEmail: vi.fn().mockResolvedValue({ ok: true }) });
    expect(screen.getByText(/isn't verified yet/)).toBeTruthy();
    expect(document.querySelector('[data-email-status]').textContent).toBe('Not verified');
    fireEvent.click(screen.getByText('Resend verification email'));
    const alert = await screen.findByText('Verification email sent to sam@example.com.');
    expect(alert.getAttribute('role')).toBe('alert');
    expect(alert.getAttribute('aria-live')).toBe('polite');
    expect(auth.resendVerificationEmail).toHaveBeenCalledTimes(1);
  });

  it('says why when the email couldn’t be sent', async () => {
    open(
      { email: 'sam@example.com', emailVerified: false },
      { resendVerificationEmail: vi.fn().mockResolvedValue({ ok: false, error: 'Too many emails. Try later.' }) },
    );
    fireEvent.click(screen.getByText('Resend verification email'));
    const alert = await screen.findByText('Too many emails. Try later.');
    expect(alert.getAttribute('aria-live')).toBe('assertive');
  });

  it('locks the button while sending', async () => {
    let finish;
    open(
      { email: 'sam@example.com', emailVerified: false },
      { resendVerificationEmail: vi.fn(() => new Promise((resolve) => (finish = resolve))) },
    );
    const button = screen.getByText('Resend verification email');
    fireEvent.click(button);
    expect(button.disabled).toBe(true);
    expect(button.textContent).toContain('Loading...');
    finish({ ok: true });
    await waitFor(() => expect(button.disabled).toBe(false));
  });

  // 2 Jan 2027, the browser test run's finding 43: neither part's old message stays beside
  // something newer in the other
  describe('drops one part’s old message when the other has something newer', () => {
    const SENT = 'Verification email sent to sam@example.com.';
    const unverified = (auth = {}) =>
      open(
        { email: 'sam@example.com', emailVerified: false },
        { resendVerificationEmail: vi.fn().mockResolvedValue({ ok: true }), changeEmail: vi.fn().mockResolvedValue({ ok: true }), ...auth },
      );
    const newEmail = () => document.getElementById('newEmail');
    const sent = async () => {
      fireEvent.click(screen.getByText('Resend verification email'));
      await screen.findByText(SENT);
    };
    const formMessage = () => document.querySelector('form [data-account-alert]');

    it('an edit in the change-email form clears "Verification email sent"', async () => {
      unverified();
      await sent();
      fireEvent.change(newEmail(), { target: { value: 'n' } });
      expect(screen.queryByText(SENT)).toBeNull();
    });

    it('the change-email form’s own error clears it too', async () => {
      unverified();
      fireEvent.change(newEmail(), { target: { value: 'nope' } });
      await sent();
      fireEvent.click(screen.getByText('Change email'));
      await waitFor(() => expect(document.getElementById('newEmail-error').textContent).toBe('Enter a valid email address.'));
      expect(screen.queryByText(SENT)).toBeNull();
    });

    it('and so does the form’s refusal from the server', async () => {
      unverified({ changeEmail: vi.fn().mockResolvedValue({ ok: false, error: 'Try later.' }) });
      fireEvent.change(newEmail(), { target: { value: 'new@example.com' } });
      await sent();
      fireEvent.click(screen.getByText('Change email'));
      await waitFor(() => expect(formMessage().textContent).toContain('Try later.'));
      expect(screen.queryByText(SENT)).toBeNull();
    });

    it('sending a new verification email clears the change-email form’s old message, keeping what’s typed', async () => {
      unverified({ changeEmail: vi.fn().mockResolvedValue({ ok: false, error: 'Try later.' }) });
      fireEvent.change(newEmail(), { target: { value: 'new@example.com' } });
      fireEvent.click(screen.getByText('Change email'));
      await waitFor(() => expect(formMessage().textContent).toContain('Try later.'));
      await sent();
      expect(formMessage()).toBeNull();
      expect(screen.queryByText('Try later.')).toBeNull();
      expect(newEmail().value).toBe('new@example.com');
    });

    it('clears a "done" in the form as well, even when the new email couldn’t be sent', async () => {
      unverified({ resendVerificationEmail: vi.fn().mockResolvedValue({ ok: false, error: 'Too many emails. Try later.' }) });
      fireEvent.change(newEmail(), { target: { value: 'new@example.com' } });
      fireEvent.click(screen.getByText('Change email'));
      await waitFor(() => expect(formMessage().textContent).toContain('your email is now new@example.com'));
      fireEvent.click(screen.getByText('Resend verification email'));
      await screen.findByText('Too many emails. Try later.');
      expect(formMessage()).toBeNull();
    });

    it('otherwise each part keeps its own message', async () => {
      unverified();
      await sent();
      // A click on the form's field alone isn't an edit
      fireEvent.focus(newEmail());
      expect(screen.getByText(SENT)).toBeTruthy();
    });
  });
});
