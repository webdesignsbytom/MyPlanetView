import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import AccountEmailsSection from '@/components/account/AccountEmailsSection';
import { getEmailPreferences, saveEmailPreferences } from '@/api/emailsApi';

vi.mock('@/api/emailsApi', () => ({ getEmailPreferences: vi.fn(), saveEmailPreferences: vi.fn() }));

const box = () => screen.getByLabelText(/On this day/);

describe('AccountEmailsSection', () => {
  beforeEach(() => vi.resetAllMocks());

  it('is locked until the settings arrive, then shows them', async () => {
    let answer;
    getEmailPreferences.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    render(<AccountEmailsSection />);
    expect(box().disabled).toBe(true);
    expect(box().checked).toBe(false);
    answer({ onThisDay: true });
    await waitFor(() => expect(box().disabled).toBe(false));
    expect(box().checked).toBe(true);
    expect(screen.getByText(/always come/)).toBeTruthy();
    // A switch on its row's right, as Settings' (20 Dec 2026), described by its line
    expect(box().getAttribute('role')).toBe('switch');
    expect(box().closest('[data-email-row]').dataset.emailRow).toBe('onThisDay');
    expect(document.getElementById(box().getAttribute('aria-describedby')).textContent).toBe(
      'A photo of yours from this day in an earlier year, at most once a week.',
    );
  });

  it('says so when the settings couldn’t be loaded, and stays locked', async () => {
    getEmailPreferences.mockRejectedValue(new Error('no'));
    render(<AccountEmailsSection />);
    expect(await screen.findByText('Your email settings couldn’t be loaded.')).toBeTruthy();
    expect(box().disabled).toBe(true);
  });

  it('saves a change as it’s made', async () => {
    getEmailPreferences.mockResolvedValue({ onThisDay: true });
    let saved;
    saveEmailPreferences.mockReturnValue(new Promise((resolve) => (saved = resolve)));
    const { container } = render(<AccountEmailsSection />);
    await waitFor(() => expect(box().checked).toBe(true));
    fireEvent.click(box());
    expect(saveEmailPreferences).toHaveBeenCalledWith({ onThisDay: false });
    expect(box().checked).toBe(false);
    const status = container.querySelector('[aria-live="polite"]');
    expect(status.textContent).toBe('Saving…');
    saved({ onThisDay: false });
    await waitFor(() => expect(status.textContent).toBe('Saved.'));
    expect(box().checked).toBe(false);
  });

  it('puts the box back and says why when the save fails', async () => {
    getEmailPreferences.mockResolvedValue({ onThisDay: false });
    saveEmailPreferences.mockRejectedValue(Object.assign(new Error('no'), { friendlyMessage: 'Not now.' }));
    render(<AccountEmailsSection />);
    await waitFor(() => expect(box().disabled).toBe(false));
    fireEvent.click(box());
    const message = await screen.findByText('Not now.');
    expect(message.className).toContain('text-status-critical');
    expect(box().checked).toBe(false);
  });

  it('switches "Welcome home" (the reminder after a trip) on its own', async () => {
    getEmailPreferences.mockResolvedValue({ onThisDay: true, tripShare: true });
    saveEmailPreferences.mockResolvedValue({ onThisDay: true, tripShare: false });
    render(<AccountEmailsSection />);
    const welcome = () => screen.getByLabelText(/Welcome home/);
    await waitFor(() => expect(welcome().checked).toBe(true));
    expect(screen.getByText('The day after a trip ends, a reminder to share it with your friends.')).toBeTruthy();
    fireEvent.click(welcome());
    expect(saveEmailPreferences).toHaveBeenCalledWith({ tripShare: false });
    expect(await screen.findByText('Saved.')).toBeTruthy();
    expect(welcome().checked).toBe(false);
    expect(box().checked).toBe(true);
  });

  it('counts a setting the server leaves out as on, as an account with no profile yet', async () => {
    getEmailPreferences.mockResolvedValue({ onThisDay: false });
    render(<AccountEmailsSection />);
    await waitFor(() => expect(box().disabled).toBe(false));
    expect(box().checked).toBe(false);
    expect(screen.getByLabelText(/Welcome home/).checked).toBe(true);
  });

  it('has special offers off unless the server says yes, and saves a yes', async () => {
    getEmailPreferences.mockResolvedValue({ onThisDay: true, tripShare: true });
    saveEmailPreferences.mockResolvedValue({ onThisDay: true, tripShare: true, offers: true });
    render(<AccountEmailsSection />);
    const offers = () => screen.getByLabelText(/Special offers/);
    await waitFor(() => expect(offers().disabled).toBe(false));
    expect(offers().checked).toBe(false);
    expect(screen.getByText('Special offers and marketing from My Planet View.')).toBeTruthy();
    fireEvent.click(offers());
    expect(saveEmailPreferences).toHaveBeenCalledWith({ offers: true });
    expect(await screen.findByText('Saved.')).toBeTruthy();
    expect(offers().checked).toBe(true);
  });

  it('shows special offers on when they said yes', async () => {
    getEmailPreferences.mockResolvedValue({ onThisDay: false, tripShare: false, offers: true });
    render(<AccountEmailsSection />);
    await waitFor(() => expect(screen.getByLabelText(/Special offers/).checked).toBe(true));
  });

  it('has a fallback wording for a failed save', async () => {
    getEmailPreferences.mockResolvedValue({ onThisDay: true });
    saveEmailPreferences.mockRejectedValue(new Error('no'));
    render(<AccountEmailsSection />);
    await waitFor(() => expect(box().checked).toBe(true));
    fireEvent.click(box());
    expect(await screen.findByText('That couldn’t be saved. Please try again.')).toBeTruthy();
    expect(box().checked).toBe(true);
  });
  it('says none are going while the address bounces, and nothing otherwise (docs/API.md "Bounces")', async () => {
    getEmailPreferences.mockResolvedValue({ onThisDay: true, addressBounced: true });
    const { container, unmount } = render(<AccountEmailsSection />);
    const note = await screen.findByText(/keep coming back undelivered/);
    expect(note.textContent).toMatch(/Check your address under Email, or change it/);
    expect(note.hasAttribute('data-address-bounced')).toBe(true);
    // Above the switches, which still work
    expect(note.compareDocumentPosition(container.querySelector('[data-email-rows]')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(box().disabled).toBe(false);
    unmount();
    getEmailPreferences.mockResolvedValue({ onThisDay: true, addressBounced: false });
    const again = render(<AccountEmailsSection />);
    await waitFor(() => expect(box().disabled).toBe(false));
    expect(again.container.querySelector('[data-address-bounced]')).toBeNull();
  });
});
