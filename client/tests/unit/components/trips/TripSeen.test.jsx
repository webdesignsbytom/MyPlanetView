import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import TripSeen from '@/components/trips/TripSeen';
import { getTripSeen } from '@/api/travelApi';

vi.mock('@/api/travelApi', () => ({ getTripSeen: vi.fn() }));

describe('TripSeen', () => {
  it('lists the landmarks and One Shots seen on the trip, with a photo of each from it', async () => {
    getTripSeen.mockResolvedValue({
      landmarks: [
        { id: 'l1', name: 'Ha Long Bay', slug: 'ha-long-bay', isUnesco: true, how: 'photo', photoCount: 3, photo: { id: 'p1', thumbUrl: '/bay.jpg' } },
        { id: 'l2', name: 'Hoi An Ancient Town', slug: 'hoi-an-ancient-town', isUnesco: true, how: 'tick', photoCount: 0, photo: null },
      ],
      oneShots: [
        { itemKey: 'brown-bear', seenOn: '2015-05-14', datePrecision: 'DAY', countryCode: 'VN', photo: null },
        { itemKey: 'not-a-real-one', seenOn: null, datePrecision: null, countryCode: null, photo: null },
      ],
    });
    const { container } = render(<TripSeen trip={{ id: 't1' }} />);
    await waitFor(() => expect(container.querySelector('[data-trip-seen]')).toBeTruthy());
    expect(getTripSeen).toHaveBeenCalledWith({ tripId: 't1', shareCode: null });
    expect(screen.getByText('Seen on this trip')).toBeTruthy();
    expect(container.querySelector('[data-seen-landmark="ha-long-bay"]').textContent).toContain('Stamped by 3 photos · World Heritage Site');
    expect(container.querySelector('[data-seen-landmark="ha-long-bay"] img').getAttribute('src')).toBe('/bay.jpg');
    expect(container.querySelector('[data-seen-landmark="hoi-an-ancient-town"]').textContent).toContain('Ticked as been here');
    expect(container.querySelector('[data-seen-one-shot="brown-bear"]').textContent).toContain('Brown bear');
    expect(container.querySelector('[data-seen-one-shot="brown-bear"]').textContent).toContain('Vietnam');
    // An item no longer in the catalogue isn't listed
    expect(container.querySelector('[data-seen-one-shot="not-a-real-one"]')).toBeNull();
  });

  it('shows nothing when nothing was seen, and asks through a trip’s link', async () => {
    getTripSeen.mockResolvedValue({ landmarks: [], oneShots: [] });
    const { container } = render(<TripSeen trip={{ id: 't1' }} shareCode='ABCD' />);
    await waitFor(() => expect(getTripSeen).toHaveBeenCalledWith({ tripId: 't1', shareCode: 'ABCD' }));
    expect(container.innerHTML).toBe('');
  });
});
