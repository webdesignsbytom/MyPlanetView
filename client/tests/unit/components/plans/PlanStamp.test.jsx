// The map's plan as a postmark (src/components/plans/PlanStamp.jsx) and its place at the top of
// Settings' "Plan" (src/components/map/MapPlanStampSection.jsx); 19 Dec 2026, the user's wish: "a
// stamp for your plan level. a cool stamp like we have in the stats panel"
import React from 'react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import PlanStamp from '@/components/plans/PlanStamp';
import MapPlanStampSection from '@/components/map/MapPlanStampSection';

describe('PlanStamp', () => {
  it.each([
    ['FREE', 'Economy Class', 'ECONOMY', 1],
    ['REGULAR', 'Business Class', 'BUSINESS', 2],
    ['PREMIUM', 'First Class', 'FIRST', 3],
  ])('draws %s as a postmark: its class, its stars, the ring’s words and waves', (planId, name, word, stars) => {
    const { container } = render(<PlanStamp planId={planId} />);
    const stamp = container.querySelector('[data-plan-stamp]');
    // One picture, named by its class
    expect(stamp.getAttribute('role')).toBe('img');
    expect(stamp.getAttribute('aria-label')).toBe(`Travel class: ${name}`);
    expect(stamp.getAttribute('data-plan-stamp')).toBe(planId);
    expect(stamp.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    expect(container.querySelector('[data-plan-word]').textContent).toBe(word);
    expect(container.querySelectorAll('[data-plan-stars] polygon')).toHaveLength(stars);
    expect([...container.querySelectorAll('textPath')].map((path) => path.textContent)).toEqual(['MY PLANET VIEW', 'TRAVEL CLASS']);
    // Each textPath follows a path of its own stamp
    container.querySelectorAll('textPath').forEach((path) => expect(container.querySelector(path.getAttribute('href'))).not.toBeNull());
    expect(container.querySelectorAll('[data-stamp-waves] path')).toHaveLength(8);
  });

  it('keeps two stamps’ paths apart', () => {
    const { container } = render(
      <>
        <PlanStamp planId='FREE' />
        <PlanStamp planId='PREMIUM' />
      </>,
    );
    const ids = [...container.querySelectorAll('defs path')].map((path) => path.id);
    expect(new Set(ids).size).toBe(4);
  });
});

describe('MapPlanStampSection', () => {
  const open = (map) =>
    render(
      <MemoryRouter>
        <MapPlanStampSection map={map} />
      </MemoryRouter>,
    );

  it('shows the map’s class, why, and the way to the account’s plan', () => {
    const { container, getByRole } = open({ name: 'Our trips', isDefault: true, tier: 'PLAN', plan: { id: 'PREMIUM' }, accountPlan: { id: 'PREMIUM' } });
    expect(container.querySelector('[data-plan-stamp]').getAttribute('data-plan-stamp')).toBe('PREMIUM');
    expect(container.querySelector('h3').textContent).toBe('This map travels First Class');
    expect(container.textContent).toContain('Your main map, so it travels on your First Class plan.');
    const link = getByRole('link', { name: 'Your plan and billing, on your account page' });
    expect(link.getAttribute('href')).toBe('/account#account-plan-heading');
    expect(link.textContent).toBe('Your plan and billing');
  });

  it('a free map on a paid account travels Economy', () => {
    const { container } = open({ name: 'Spare', isDefault: false, tier: 'ECONOMY', plan: { id: 'FREE' }, accountPlan: { id: 'REGULAR' } });
    expect(container.querySelector('[data-plan-stamp]').getAttribute('data-plan-stamp')).toBe('FREE');
    expect(container.textContent).toContain('One of your free maps, so it travels Economy.');
  });

  it('shows nothing without the map’s plan', () => {
    const { container } = open({ name: 'Shared' });
    expect(container.innerHTML).toBe('');
  });
});
