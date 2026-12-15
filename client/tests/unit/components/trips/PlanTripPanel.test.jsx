import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useParams } from 'react-router-dom';
import PlanTripPanel from '@/components/trips/PlanTripPanel';
import { createStop } from '@/api/travelApi';

vi.mock('@/api/travelApi', () => ({ createStop: vi.fn() }));

// The map's own person (a solo map's one) and someone else on it
const TRAVELLERS = [
  { id: 'a', name: 'Maya', ownsMap: true },
  { id: 'b', name: 'Lena' },
];

function TripPage() {
  const { tripId } = useParams();
  return <p>Trip page {tripId}</p>;
}

const show = (props = {}) => {
  const handlers = { onCreate: vi.fn(), onClose: vi.fn(), ...props };
  const view = render(
    <MemoryRouter initialEntries={['/map']}>
      <Routes>
        <Route path='/map' element={<PlanTripPanel travellers={TRAVELLERS} {...props} {...handlers} />} />
        <Route path='/trips/:tripId' element={<TripPage />} />
      </Routes>
    </MemoryRouter>,
  );
  return { ...view, ...handlers };
};

describe('PlanTripPanel', () => {
  beforeEach(() => vi.clearAllMocks());

  // 15 Dec 2026, the user's wish: "the plan a trip section should open in a new container so we
  // can fit stuff in better"
  it('is a roomy panel of its own titled “Plan a trip”, its form empty', () => {
    const { container } = show();
    expect(container.querySelector('h2').textContent).toBe('Plan a trip');
    expect(container.querySelector('[data-plan-trip]')).toBeTruthy();
    expect(screen.getByLabelText(/^Title/).value).toBe('');
    expect(screen.getByText(/Its stops, photos and moments go on the trip’s own page/)).toBeTruthy();
  });

  it('creates a trip with the map’s own people on it, and opens its page', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'new-trip' });
    show({ onCreate });
    // The map's own person isn't offered (they're obviously going); the others are
    expect(screen.queryByText('Maya')).toBeNull();
    expect(screen.getByText('Lena').closest('button').getAttribute('aria-pressed')).toBe('true');
    fireEvent.change(screen.getByLabelText(/^Title/), { target: { value: 'Lisbon' } });
    fireEvent.click(screen.getByText('Create'));
    expect(await screen.findByText('Trip page new-trip')).toBeTruthy();
    expect(onCreate).toHaveBeenCalledWith(expect.objectContaining({ title: 'Lisbon', travellerIds: ['a', 'b'] }));
    expect(createStop).not.toHaveBeenCalled();
  });

  it('goes back with Cancel, as with its close stamp', () => {
    const { onClose } = show();
    fireEvent.click(screen.getByText('Cancel'));
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByLabelText('Close Plan a trip'));
    expect(onClose).toHaveBeenCalledTimes(2);
  });

  it('opens from a place’s ticket titled “Trip to <place>”, and gives it that first stop', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'fr-trip' });
    createStop.mockResolvedValue({ trip: {} });
    show({ planCountry: 'FR', onCreate });
    expect(screen.getByLabelText(/^Title/).value).toBe('Trip to France');
    expect(
      screen.getByText('A trip to France: it starts with France as its first stop, and you can add more on the trip’s page.'),
    ).toBeTruthy();
    fireEvent.click(screen.getByText('Create'));
    expect(await screen.findByText('Trip page fr-trip')).toBeTruthy();
    expect(onCreate).toHaveBeenCalledWith(expect.objectContaining({ title: 'Trip to France' }));
    expect(createStop).toHaveBeenCalledWith('fr-trip', { countryCode: 'FR' });
  });

  it('gives a region’s trip its country as the stop, with the region’s name as the place', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'bali-trip' });
    createStop.mockResolvedValue({ trip: {} });
    show({ planCountry: 'XB', onCreate });
    expect(screen.getByLabelText(/^Title/).value).toBe('Trip to Bali');
    fireEvent.click(screen.getByText('Create'));
    await waitFor(() => expect(createStop).toHaveBeenCalledWith('bali-trip', { countryCode: 'ID', placeName: 'Bali' }));
  });

  it('still opens the new trip when its first stop fails', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'trip-x' });
    createStop.mockRejectedValue(new Error('offline'));
    show({ planCountry: 'JP', onCreate });
    fireEvent.click(screen.getByText('Create'));
    expect(await screen.findByText('Trip page trip-x')).toBeTruthy();
  });
});
