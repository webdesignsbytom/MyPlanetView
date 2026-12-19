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

  // 20 Dec 2026, the user's wish: "style this seen on trips section a bit better in our cool style",
  // and the photos edge to edge with no border
  it('makes each a slim ticket: its photo on the stub, a punched perforation, a World Heritage stamp', async () => {
    getTripSeen.mockResolvedValue({
      landmarks: [
        { id: 'l1', name: 'Ha Long Bay', slug: 'ha-long-bay', isUnesco: true, how: 'photo', photoCount: 3, photo: { id: 'p1', thumbUrl: '/bay.jpg' } },
        { id: 'l2', name: 'Ben Thanh Market', slug: 'ben-thanh', isUnesco: false, how: 'tick', photoCount: 0, photo: null },
      ],
      oneShots: [{ itemKey: 'brown-bear', seenOn: '2015-05-14', datePrecision: 'DAY', countryCode: 'VN', photo: null }],
    });
    const { container } = render(<TripSeen trip={{ id: 't1' }} />);
    await waitFor(() => expect(container.querySelector('[data-trip-seen]')).toBeTruthy());
    const bay = container.querySelector('[data-seen-landmark="ha-long-bay"]');
    expect(bay.tagName).toBe('LI');
    expect(bay.className).toContain('stub-ticket-slim');
    const stub = bay.querySelector('[data-seen-stub]');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.className).toContain('border-dashed');
    expect(stub.querySelectorAll('.stub-ticket-notch')).toHaveLength(2);
    // The photo fills the stub, no frame
    const photo = stub.querySelector('[data-seen-picture="photo"] img');
    expect(photo.className).toContain('object-cover');
    expect(photo.className).not.toContain('border');
    expect(bay.querySelector('[data-seen-name]').textContent).toBe('Ha Long Bay');
    // A World Heritage Site's stamp, hidden from screen readers, its words in the line instead
    const stamp = bay.querySelector('[data-seen-heritage]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.className).toContain('border-double');
    expect(bay.querySelector('.sm\\:sr-only').textContent).toBe(' · World Heritage Site');
    // None for a landmark that isn't one; no photo, its icon as a stamp
    const market = container.querySelector('[data-seen-landmark="ben-thanh"]');
    expect(market.querySelector('[data-seen-heritage]')).toBeNull();
    expect(market.textContent).not.toContain('World Heritage');
    expect(market.querySelector('[data-seen-picture="icon"]')).toBeTruthy();
    // Each group headed by its icon, name and count, then a gold rule
    const landmarks = screen.getByRole('heading', { name: /^Landmarks/ });
    expect(landmarks.textContent).toContain('· 2');
    expect(landmarks.parentElement.querySelector('.atlas-rule')).toBeTruthy();
    expect(screen.getByRole('heading', { name: /^Life’s One Shots/ }).textContent).toContain('· 1');
    expect(container.querySelector('[data-seen-one-shot="brown-bear"]').className).toContain('stub-ticket');
  });

  it('shows nothing when nothing was seen, and asks through a trip’s link', async () => {
    getTripSeen.mockResolvedValue({ landmarks: [], oneShots: [] });
    const { container } = render(<TripSeen trip={{ id: 't1' }} shareCode='ABCD' />);
    await waitFor(() => expect(getTripSeen).toHaveBeenCalledWith({ tripId: 't1', shareCode: 'ABCD' }));
    expect(container.innerHTML).toBe('');
  });
});
