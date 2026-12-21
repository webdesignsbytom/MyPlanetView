import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import TripsPanel from '@/components/trips/TripsPanel';

const TRIPS = [
  { id: 't1', title: 'Italian summer', status: 'COMPLETED', startDate: '2025-07-01', endDate: '2025-07-10', stopCount: 2, photoCount: 4 },
  { id: 't2', title: 'Stag do', status: 'PLANNED', linked: true, canOpen: true, organiserMapName: 'Tom’s map' },
];
const show = (props = {}) => {
  const handlers = { onPlan: vi.fn(), onClose: vi.fn(), ...props };
  const view = render(
    <MemoryRouter initialEntries={['/map']}>
      <TripsPanel trips={TRIPS} canEdit {...props} {...handlers} />
    </MemoryRouter>,
  );
  return { ...view, ...handlers };
};

describe('TripsPanel', () => {
  beforeEach(() => vi.clearAllMocks());

  it('lists the map’s trips, the group trips marked, with “Plan a new trip” for an editor', () => {
    const { container } = show();
    expect(container.querySelector('h2').textContent).toBe('Trips');
    expect(container.querySelectorAll('li').length).toBe(2);
    expect(screen.getByText('From Tom’s map')).toBeTruthy();
    expect(screen.getByText('Plan a new trip')).toBeTruthy();
    expect(container.querySelector('a[href="/trips/t1"]')).toBeTruthy();
  });

  // 24 Nov 2026, the user's wish: half the panel's gap between the two buttons
  // Named "Flight log", where it goes (15 Dec 2026, the user's wish)
  it('keeps “Plan a new trip” and “Flight log” together, closer than the rest', () => {
    const { container } = show({ onFlights: vi.fn() });
    const actions = container.querySelector('[data-trip-actions]');
    expect(actions.className).toBe('grid gap-2');
    expect([...actions.children].map((b) => b.textContent)).toEqual(['Plan a new trip', 'Flight log']);
    expect(actions.parentElement.className).toContain('gap-4');
  });

  // 21 Dec 2026, the user's wish: "add a see page button on the modal as well to go from the map to
  // the full page"
  it('has a link to the map’s trips page, after the editors’ buttons, drawn as one of them', () => {
    const { container } = show({ onFlights: vi.fn(), pageHref: '/maps/m1/trips' });
    const actions = container.querySelector('[data-trip-actions]');
    expect([...actions.children].map((b) => b.textContent)).toEqual(['Plan a new trip', 'Flight log', 'See the trips page']);
    const link = actions.querySelector('a[data-trips-page-link]');
    expect(link.getAttribute('href')).toBe('/maps/m1/trips');
    expect(link.className).toContain('btn-paper');
  });

  it('gives a viewer the trips page alone, and nothing without trips or an address', () => {
    const { container, unmount } = show({ canEdit: false, pageHref: '/maps/m1/trips' });
    expect([...container.querySelector('[data-trip-actions]').children].map((b) => b.textContent)).toEqual(['See the trips page']);
    unmount();
    const empty = show({ trips: [], pageHref: '/maps/m1/trips' });
    expect(empty.container.querySelector('[data-trips-page-link]')).toBeNull();
    empty.unmount();
    expect(show({ canEdit: false }).container.querySelector('[data-trip-actions]')).toBeNull();
  });

  it('keeps an unverified editor’s note beside the trips page link', () => {
    const { container } = show({ canEdit: false, locked: true, pageHref: '/maps/m1/trips' });
    expect(container.querySelector('[data-trips-page-link]')).toBeTruthy();
    expect(screen.getByText('Verify your email address to plan a trip. The link is in the email we sent you.')).toBeTruthy();
  });

  it('shows no plan button to a viewer, and no links on a share link', () => {
    const { container } = show({ canEdit: false, noLinks: true });
    expect(screen.queryByText('Plan a new trip')).toBeNull();
    expect(container.querySelector('a')).toBeNull();
  });

  it('closes with its close stamp', () => {
    const { onClose } = show();
    fireEvent.click(screen.getByLabelText('Close Trips'));
    expect(onClose).toHaveBeenCalled();
  });

  it('says why an unverified editor cannot plan one', () => {
    show({ canEdit: false, locked: true });
    expect(screen.getByText('Verify your email address to plan a trip. The link is in the email we sent you.')).toBeTruthy();
    expect(screen.queryByText('Plan a new trip')).toBeNull();
  });

  it('opens an empty passport page with no trips: what a trip does, and a plan button for an editor', () => {
    show({ trips: [] });
    expect(screen.getByText('Where to next?')).toBeTruthy();
    expect(screen.getByText('Add its stops: countries, landmarks and places, with dates.')).toBeTruthy();
    expect(screen.getByText('Plan a new trip')).toBeTruthy();
  });

  // 15 Dec 2026, the user's wish: planning a trip opens a panel of its own, never a form here
  it('opens the planning panel from “Plan a new trip”, with no form of its own', () => {
    const { onPlan } = show();
    expect(screen.queryByLabelText(/^Title/)).toBeNull();
    fireEvent.click(screen.getByText('Plan a new trip'));
    expect(onPlan).toHaveBeenCalledTimes(1);
    expect(screen.queryByLabelText(/^Title/)).toBeNull();
  });

  it('tells a viewer of an empty map that trips will show up here', () => {
    show({ trips: [], canEdit: false });
    expect(screen.getByText('No trips yet')).toBeTruthy();
    expect(screen.getByText('When trips are added to this map, they show up here.')).toBeTruthy();
    expect(screen.queryByText('Plan a new trip')).toBeNull();
  });

  it('takes a group trip off the map for its owner', async () => {
    const onRemoveLinked = vi.fn().mockResolvedValue();
    show({ onRemoveLinked });
    // Only the group trip offers it
    expect(screen.queryByLabelText('Take Italian summer off this map')).toBeNull();
    fireEvent.click(screen.getByLabelText('Take Stag do off this map'));
    expect(onRemoveLinked).toHaveBeenCalledWith('t2');
    await waitFor(() => expect(screen.getByLabelText('Take Stag do off this map').disabled).toBe(false));
  });

  it('says why a group trip could not be taken off', async () => {
    const onRemoveLinked = vi.fn().mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Not allowed.' }));
    show({ onRemoveLinked });
    fireEvent.click(screen.getByLabelText('Take Stag do off this map'));
    expect((await screen.findByRole('alert')).textContent).toBe('Not allowed.');
  });
});
