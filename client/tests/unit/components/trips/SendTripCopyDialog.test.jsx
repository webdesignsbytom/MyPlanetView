import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import SendTripCopyDialog from '@/components/trips/SendTripCopyDialog';
import { deleteTripOffer, getTripOffers, sendTripOffer } from '@/api/tripOffersApi';

vi.mock('@/api/tripOffersApi', () => ({ deleteTripOffer: vi.fn(), getTripOffers: vi.fn(), sendTripOffer: vi.fn() }));

const trip = { id: 'trip-1', title: 'Rome with Jo', companions: ['Jo', 'Kit'] };
const sent = (over = {}) => ({ id: 'o1', email: 'kit@example.com', name: 'Kit', state: 'WAITING', ...over });
const field = (mark) => document.querySelector(`[${mark}]`);

beforeEach(() => {
  vi.clearAllMocks();
  getTripOffers.mockResolvedValue({ offers: [sent(), sent({ id: 'o2', email: 'sam@example.com', name: null, state: 'NOT_ACCEPTED' })], photos: 3, moments: 1 });
});

describe('SendTripCopyDialog', () => {
  it('says what goes, and lists who it was sent to and where each stands', async () => {
    render(<SendTripCopyDialog trip={trip} onClose={() => {}} />);
    await waitFor(() => expect(field('data-send-trip-list')).toBeTruthy());
    expect(document.querySelector('[data-send-trip-copy] p').textContent).toContain('3 photos, 1 trip and 1 moment');
    const rows = [...document.querySelectorAll('[data-send-trip-offer]')];
    expect(rows.map((r) => r.getAttribute('data-send-trip-offer'))).toEqual(['WAITING', 'NOT_ACCEPTED']);
    expect(rows[0].textContent).toContain('Kit (kit@example.com)');
    expect(rows[1].textContent).toContain('Not accepted');
    // Only a waiting one can be taken back
    expect(rows[1].querySelector('button')).toBeNull();
  });

  it('a companion fills in the name; Send sends the address and name', async () => {
    sendTripOffer.mockResolvedValue({ offer: sent({ id: 'o3', email: 'jo@example.com', name: 'Jo' }) });
    render(<SendTripCopyDialog trip={trip} onClose={() => {}} />);
    await waitFor(() => expect(field('data-send-trip-list')).toBeTruthy());
    fireEvent.click(screen.getByText('Jo'));
    expect(field('data-send-trip-name').value).toBe('Jo');
    fireEvent.change(field('data-send-trip-email'), { target: { value: 'jo@example.com' } });
    fireEvent.click(screen.getByText('Send'));
    await waitFor(() => expect(sendTripOffer).toHaveBeenCalledWith('trip-1', { email: 'jo@example.com', name: 'Jo' }));
    expect(await screen.findByText(/Sent to jo@example.com/)).toBeTruthy();
    expect(document.querySelectorAll('[data-send-trip-offer]')).toHaveLength(3);
  });

  it('takes a waiting one back', async () => {
    deleteTripOffer.mockResolvedValue({ message: 'Taken back.' });
    render(<SendTripCopyDialog trip={trip} onClose={() => {}} />);
    await waitFor(() => expect(field('data-send-trip-list')).toBeTruthy());
    fireEvent.click(document.querySelector('[data-send-trip-offer="WAITING"] button'));
    await waitFor(() => expect(document.querySelectorAll('[data-send-trip-offer]')).toHaveLength(1));
    expect(deleteTripOffer).toHaveBeenCalledWith('trip-1', 'o1');
  });

  it('shows a refusal', async () => {
    sendTripOffer.mockRejectedValue(Object.assign(new Error('no'), { friendlyMessage: 'That’s your own address: send it to someone who was there.' }));
    render(<SendTripCopyDialog trip={{ ...trip, companions: [] }} onClose={() => {}} />);
    await waitFor(() => expect(field('data-send-trip-list')).toBeTruthy());
    expect(field('data-send-trip-companions')).toBeNull();
    fireEvent.change(field('data-send-trip-email'), { target: { value: 'me@example.com' } });
    fireEvent.click(screen.getByText('Send'));
    expect(await screen.findByText('That’s your own address: send it to someone who was there.')).toBeTruthy();
  });
});
