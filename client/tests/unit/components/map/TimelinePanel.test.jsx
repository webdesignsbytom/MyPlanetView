import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import TimelinePanel from '@/components/map/TimelinePanel';
import useMomentPage from '@/hooks/useMomentPage';
import { withProviders } from './helpers';

vi.mock('@/hooks/useMomentPage', () => ({ default: vi.fn() }));

const MOMENTS = [
  { id: 'm1', kind: 'ENGAGEMENT', title: 'Engaged', happenedOn: '2019-06-01', datePrecision: 'DAY', countryCode: 'FR', travellerIds: ['t1', 't2'] },
  { id: 'm2', kind: 'NOTE', title: 'A hidden one', happenedOn: '2021-02-01', datePrecision: 'MONTH', countryCode: 'JP', travellerIds: ['t2'], hidden: true },
  { id: 'm3', kind: 'NOTE', title: 'Undated', happenedOn: null, datePrecision: null, countryCode: 'PE', travellerIds: [] },
];
const TRIPS = [
  { id: 'tr1', title: 'Italian summer', startDate: '2019-06-01', endDate: '2019-06-20', status: 'COMPLETED', travellerIds: ['t1'] },
  { id: 'tr2', title: 'Stag do', startDate: '2022-05-01', endDate: null, status: 'PLANNED', linked: true, organiserMapName: 'Tom’s map', canOpen: false },
];
const list = (overrides = {}) => ({ moments: MOMENTS, nextCursor: null, loading: false, error: null, loadMore: vi.fn(), ...overrides });
const open = (props = {}) => {
  const onShowCountry = vi.fn();
  const result = render(withProviders(<TimelinePanel momentSource={{ mapId: 'map-1' }} trips={TRIPS} onShowCountry={onShowCountry} onClose={() => {}} {...props} />));
  const years = () => [...result.container.querySelectorAll('section h3')].map((h) => h.textContent);
  const items = () => [...result.container.querySelectorAll('ol > li')].map((li) => li.querySelector('span span').textContent);
  return { ...result, onShowCountry, years, items };
};

describe('TimelinePanel', () => {
  beforeEach(() => useMomentPage.mockReturnValue(list()));

  // 17 Dec 2026, the user's wish: every moment at once (up to 600), kept for the visit, so the
  // trips and moments come in together
  // 17 Dec 2026, the user's wish: filled as the tips' box is, as every dashed box on the map page
  it('fills every row as the tips’ box is, a row that opens something showing it by its edge alone', () => {
    const { container } = open();
    const rows = [...container.querySelectorAll('ol > li > *')];
    expect(rows.length).toBeGreaterThan(0);
    for (const row of rows) {
      expect(row.classList.contains('paper-aged')).toBe(true);
      expect(row.className).not.toMatch(/hover:bg-/);
    }
  });

  it('asks for every one of the map’s moments at once, kept for the visit', () => {
    open();
    expect(useMomentPage).toHaveBeenCalledWith({ mapId: 'map-1', limit: 60, pages: 10, showFor: Infinity });
  });

  it('puts moments and trips in date order under each year, a trip before its first day’s moments, undated last', () => {
    const { years, items } = open();
    expect(years()).toEqual(['2019', '2021', '2022', 'Undated']);
    expect(items()).toEqual(['Italian summer', 'Engaged', 'A hidden one', 'Stag do', 'Undated']);
    expect(screen.getByText('Hidden from viewers')).toBeTruthy();
  });

  it('opens a moment’s country, and a trip’s page when it can be opened', () => {
    const { container, onShowCountry } = open();
    fireEvent.click(screen.getByText('Engaged'));
    expect(onShowCountry).toHaveBeenCalledWith('FR');
    expect(container.querySelector('a').getAttribute('href')).toBe('/trips/tr1');
    // A group trip the viewer isn't on is no link
    expect(screen.getByText('Stag do').closest('a')).toBeNull();
    expect(container.textContent).toContain('Group trip from Tom’s map');
  });

  it('links no trip through a share link', () => {
    const { container } = open({ shareCode: 'ABCD-EFGH-JKMN' });
    expect(container.querySelector('a')).toBeNull();
  });

  it('tells one traveller’s story, without the group trips', () => {
    const { container, items } = open({ travellers: [{ id: 't1', name: 'Charlie' }, { id: 't2', name: 'Alex' }] });
    fireEvent.change(container.querySelector('select#timeline-traveller'), { target: { value: 't1' } });
    expect(items()).toEqual(['Italian summer', 'Engaged']);
    fireEvent.change(container.querySelector('select#timeline-traveller'), { target: { value: 't2' } });
    expect(items()).toEqual(['Engaged', 'A hidden one']);
  });

  it('says when one traveller has nothing yet', () => {
    useMomentPage.mockReturnValue(list({ moments: [] }));
    const { container } = open({ trips: [], travellers: [{ id: 't1', name: 'Charlie' }, { id: 't2', name: 'Alex' }] });
    fireEvent.change(container.querySelector('select'), { target: { value: 't2' } });
    expect(screen.getByText('Nothing for them yet.')).toBeTruthy();
  });

  it('holds back the trips after the last moment loaded while more are to come', () => {
    const page = list({ moments: MOMENTS.slice(0, 1), nextCursor: 'c2' });
    useMomentPage.mockReturnValue(page);
    const { items } = open();
    expect(items()).toEqual(['Italian summer', 'Engaged']);
    fireEvent.click(screen.getByText('Show more of the story'));
    expect(page.loadMore).toHaveBeenCalled();
  });

  // 17 Dec 2026, the user's wish: it opened with the trips alone, then the moments slotted in
  it('shows only its loading page while the moments are on their way, never the trips alone', () => {
    useMomentPage.mockReturnValue(list({ moments: [], loading: true }));
    const { container, items } = open({ travellers: [{ id: 't1', name: 'Charlie' }, { id: 't2', name: 'Alex' }] });
    const busy = container.querySelector('[data-panel-busy]');
    expect(busy.getAttribute('role')).toBe('status');
    expect(busy.textContent).toContain('Opening the timeline…');
    expect(items()).toEqual([]);
    expect(screen.queryByText('Italian summer')).toBeNull();
    expect(container.querySelector('select')).toBeNull();
  });

  // 21 Dec 2026, the user's wish: no plain spinner outside a button, so a slim row of the
  // loading stamp under what it has (the timeline's clock)
  it('keeps what it shows while more of the story loads, with a slim loading row under it', () => {
    useMomentPage.mockReturnValue(list({ moments: MOMENTS.slice(0, 1), nextCursor: 'c2', loading: true }));
    const { container, items } = open();
    expect(container.querySelector('[data-panel-busy][data-shape="page"]')).toBeNull();
    expect(items()).toEqual(['Italian summer', 'Engaged']);
    const more = container.querySelector('[data-panel-busy][data-shape="row"]');
    expect(more.getAttribute('role')).toBe('status');
    expect(more.textContent).toContain('Loading more of the story…');
    expect(container.querySelector('.animate-spin')).toBeNull();
  });

  it('says why the moments couldn’t be loaded', () => {
    useMomentPage.mockReturnValue(list({ moments: [], error: 'Offline.' }));
    open({ trips: [] });
    expect(screen.getByRole('alert').textContent).toBe('Offline.');
  });

  it('shows an empty passport page, with an editor’s ways in', () => {
    useMomentPage.mockReturnValue(list({ moments: [] }));
    const onOpenTool = vi.fn();
    open({ trips: [], canEdit: true, onOpenTool });
    expect(screen.getByText('Your story starts here')).toBeTruthy();
    fireEvent.click(screen.getByText('Choose a country'));
    fireEvent.click(screen.getByText('Go to Trips'));
    expect(onOpenTool.mock.calls).toEqual([['countries'], ['trips']]);
  });

  it('tells a viewer nothing is here yet', () => {
    useMomentPage.mockReturnValue(list({ moments: [] }));
    open({ trips: [] });
    expect(screen.getByText('Nothing here yet')).toBeTruthy();
    expect(screen.queryByText('Choose a country')).toBeNull();
  });
});
