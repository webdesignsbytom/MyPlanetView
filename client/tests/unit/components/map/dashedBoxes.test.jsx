import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import StatTile from '@/components/map/StatTile';
import TripCard from '@/components/trips/TripCard';
import CountryCollections from '@/components/achievements/CountryCollections';
import PanelEmptyState from '@/components/map/PanelEmptyState';

// Every dashed box on the map page is filled as the tips' box is (paper-aged: the atlas's raised
// navy, darker at its edges; 17 Dec 2026, the user's wish: "anything on the map page inside the
// dashed border boxes have the same thing. like stats, timeline")
const filled = (el) => el.classList.contains('paper-aged');

describe('the map page’s dashed boxes', () => {
  it('fills a statistic’s tile, but not the passport’s back page, which keeps its own paper', () => {
    const { container, rerender } = render(<dl><StatTile label='Countries' value={12} /></dl>);
    const tile = () => container.querySelector('[data-stat-tile]');
    expect(filled(tile())).toBe(true);
    rerender(<dl><StatTile label='Countries' value={12} large /></dl>);
    expect(filled(tile())).toBe(false);
  });

  it('fills a trip’s card, and a card that opens its trip shows it by its edge alone', () => {
    const trip = { id: 'trip-1', title: 'Italian summer', status: 'PLANNED', stopCount: 0, photoCount: 0 };
    const { container } = render(<MemoryRouter><ul><TripCard trip={trip} /></ul></MemoryRouter>);
    const link = container.querySelector('a');
    expect(filled(link)).toBe(true);
    expect(link.className).not.toMatch(/hover:bg-/);
    expect(link.className).toContain('hover:border-solid');
  });

  it('fills each country collection’s row', () => {
    const badges = [
      { key: 'collect-MT-bronze', group: 'collections', place: 'MT', tier: 'bronze', have: 1, need: 1, earnedAt: '2026-11-24' },
      { key: 'collect-MT-silver', group: 'collections', place: 'MT', tier: 'silver', have: 1, need: 2, earnedAt: null },
    ];
    const { container } = render(<CountryCollections badges={badges} />);
    expect(filled(container.querySelector('[data-collection="MT"]'))).toBe(true);
  });

  it('fills an empty panel’s page', () => {
    const { container } = render(<PanelEmptyState title='Nothing yet' />);
    const page = container.querySelector('[data-shape]');
    expect(filled(page)).toBe(true);
    expect(page.className).not.toContain('bg-paper-cream');
  });
});
