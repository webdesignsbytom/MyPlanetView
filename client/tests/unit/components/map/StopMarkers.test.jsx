import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import StopMarkers from '@/components/map/StopMarkers';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { REFERENCE_PX_PER_UNIT } from '@/utils/map/projection';
import { tripStopMarks } from '@/utils/trips/tripStopSpots';

const draw = (stops, { zoom = 1, viewport = null } = {}) => {
  const { container } = render(
    <svg>
      <StopMarkers marks={tripStopMarks(stops)} zoom={zoom} viewport={viewport} />
    </svg>,
  );
  return container.querySelector('svg > g');
};
const marks = (group) => [...group.querySelectorAll('[data-trip-stop-mark]')];

describe('StopMarkers', () => {
  it('draws nothing without stops in known places', () => {
    expect(draw([])).toBeNull();
    expect(draw([{ countryCode: 'ZZ' }])).toBeNull();
  });

  it('pins each stop with its own number, labelled with its place and days, joined by a curved dashed line', () => {
    const group = draw([
      { id: 'a', countryCode: 'FR', placeName: 'Lyon', arriveOn: '2025-07-01', leaveOn: '2025-07-04' },
      { id: 'b', countryCode: 'ZZ' },
      { id: 'c', countryCode: 'IT' },
    ]);
    expect(group.getAttribute('aria-hidden')).toBe('true');
    // The numbers are the stops' own: the third stays 3 though the second is left out
    expect(marks(group).map((g) => g.getAttribute('data-trip-stop-mark'))).toEqual(['1', '3']);
    const fr = COUNTRY_BY_CODE.FR;
    expect(marks(group)[0].getAttribute('transform')).toMatch(new RegExp(`^translate\\(${fr.pinX} ${fr.pinY}\\) scale\\(`));
    const label = group.querySelector('[data-trip-stop-label]');
    expect(label.textContent).toBe('Lyon1–4 Jul');
    expect(label.querySelector('tspan').textContent).toBe('1–4 Jul');
    // One leg, a curve, with its arrow
    const legs = group.querySelectorAll('[data-trip-leg]');
    expect(legs).toHaveLength(1);
    expect(legs[0].querySelector('path').getAttribute('d')).toMatch(/^M[\d.]+ [\d.]+Q/);
  });

  it('draws the pins the same size on screen at any zoom', () => {
    const scaleAt = (zoom) => Number(/scale\(([\d.e-]+)\)/.exec(marks(draw([{ countryCode: 'JP' }], { zoom }))[0].getAttribute('transform'))[1]);
    expect(scaleAt(1)).toBeCloseTo(1 / REFERENCE_PX_PER_UNIT);
    expect(scaleAt(4)).toBeCloseTo(1 / (4 * REFERENCE_PX_PER_UNIT));
  });

  it('steps a pin that would cover another aside, a dot on its spot, none hidden', () => {
    const group = draw([
      { id: 'a', countryCode: 'DE', placeName: 'Somewhere' },
      { id: 'b', countryCode: 'DE', placeName: 'Elsewhere' },
    ]);
    expect(marks(group)).toHaveLength(2);
    const steps = marks(group).map((g) => g.querySelector('g').getAttribute('transform'));
    expect(steps).toEqual([null, 'translate(26 0)']);
    expect(marks(group)[0].querySelector('circle')).toBeNull();
    expect(marks(group)[1].querySelector('circle')).not.toBeNull();
    // No leg between two stops on one spot
    expect(group.querySelectorAll('[data-trip-leg]')).toHaveLength(0);
  });

  it('leaves off a label with no room on the map', () => {
    const fr = COUNTRY_BY_CODE.FR;
    // A view with the pin at its right edge: no room on the right; on the left there is
    const view = { x: fr.pinX - 300, y: fr.pinY - 100, w: 301, h: 200 };
    const viewport = { getView: () => view, subscribeView: () => () => {} };
    const label = draw([{ countryCode: 'FR', placeName: 'Lyon' }], { viewport }).querySelector('[data-trip-stop-label]');
    expect(label.getAttribute('data-trip-stop-label')).toBe('left');
    const tight = { x: fr.pinX - 1, y: fr.pinY - 100, w: 2, h: 200 };
    const none = draw([{ countryCode: 'FR', placeName: 'Lyon' }], { viewport: { getView: () => tight, subscribeView: () => () => {} } });
    expect(none.querySelector('[data-trip-stop-label]')).toBeNull();
  });
});
