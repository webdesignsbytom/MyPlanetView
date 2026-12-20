import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import TripLoading from '@/components/trips/TripLoading';
import { SiteLookContext } from '@/components/site/siteLook';

// 20 Dec 2026, the user's report: "the trips page loads with the boring loading spinner and not
// one of the custom ones we make"
describe('TripLoading', () => {
  const draw = () =>
    render(
      <SiteLookContext.Provider value='atlas'>
        <TripLoading />
      </SiteLookContext.Provider>,
    ).container;

  it('is the album’s loading page, a ring turning round a stamp, saying what’s opening', () => {
    const container = draw();
    const status = container.querySelector('[role="status"]');
    expect(status.textContent).toContain('Opening the trip…');
    expect(status.hasAttribute('data-panel-busy')).toBe(true);
    expect(status.querySelector('[data-busy-ring]')).not.toBeNull();
    // Never the plain spinner
    expect(container.querySelector('.animate-spin:not([data-busy-ring])')).toBeNull();
  });

  it('sits in the gold-edged card the album’s panel has', () => {
    const card = draw().querySelector('[data-trip-loading]');
    expect(card.className).toContain('atlas-card');
    expect(card.className).not.toContain('ticket-edge');
    expect(card.querySelector('[data-panel-busy]')).not.toBeNull();
  });
});
