// The bucket list page's numbers card, drawn a few ways to pick from on the design lab
// (src/components/bucketList/cardOptions/; 16 Dec 2026, the user's wishes): each design with the
// list's numbers, "Add an experience" and the three ways on, working.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom';
import { CARD_OPTIONS } from '@/components/bucketList/cardOptions/cardOptionList';

function Elsewhere() {
  const location = useLocation();
  return <p data-elsewhere={location.pathname}>{JSON.stringify(location.state)}</p>;
}

// Every design, each in its own box, as the lab draws them
const show = (props = {}) =>
  render(
    <MemoryRouter initialEntries={['/lab']}>
      <Routes>
        <Route
          path='/lab'
          element={CARD_OPTIONS.map((option) => {
            const Card = option.Card;
            return (
              <div key={option.id} data-design={option.id}>
                <Card progress={{ items: 8, done: 2 }} yours ownMap mapHref='/map' onAdd={() => {}} onShowList={() => {}} {...props} />
              </div>
            );
          })}
        />
        <Route path='/map' element={<Elsewhere />} />
      </Routes>
    </MemoryRouter>,
  );

const designs = () => [...document.querySelectorAll('[data-design]')];

describe('CARD_OPTIONS', () => {
  it('lists each design named and described, the one the page shows first', () => {
    expect(CARD_OPTIONS.map((option) => option.id)).toEqual(['stamps', 'board', 'compass', 'tickets']);
    expect(CARD_OPTIONS[0].name).toBe('Stamps and a flight path (now)');
    for (const option of CARD_OPTIONS) {
      expect(option.name.length).toBeGreaterThan(0);
      expect(option.about).toMatch(/\.$/);
    }
    show();
    expect(designs()[0].querySelector('[data-bucket-journey]')).toBeTruthy();
  });

  it('gives every design the list’s three numbers', () => {
    show();
    for (const design of designs()) {
      const numbers = within(design).getByRole('list', { name: 'The list in numbers' });
      expect(numbers.textContent).toContain('Experiences on your list');
      expect(numbers.textContent).toContain('Completed adventures');
      expect(numbers.textContent).toContain('Still to explore');
      for (const count of ['8', '2', '6']) expect(numbers.textContent).toContain(count);
    }
  });

  it('works every design’s buttons: add, the list, and the map with its panel', () => {
    const onAdd = vi.fn();
    const onShowList = vi.fn();
    show({ onAdd, onShowList });
    for (const design of designs()) {
      fireEvent.click(within(design).getByRole('button', { name: 'Add an experience' }));
      fireEvent.click(within(design).getByRole('button', { name: 'Manage list' }));
      expect(within(design).getByRole('link', { name: 'View on map' }).getAttribute('href')).toBe('/map');
      expect(within(design).getByRole('link', { name: 'My photos' }).getAttribute('href')).toBe('/map');
    }
    expect(onAdd).toHaveBeenCalledTimes(4);
    expect(onShowList).toHaveBeenCalledTimes(4);
    fireEvent.click(within(designs()[2]).getByRole('link', { name: 'View on map' }));
    expect(JSON.parse(document.querySelector('[data-elsewhere="/map"]').textContent)).toEqual({ openPanel: 'bucket' });
  });

  it('says how far the list is in the designs that show it', () => {
    show();
    expect(within(designs()[1]).getByText('25% boarded')).toBeTruthy();
    expect(within(designs()[2]).getByRole('progressbar', { name: 'Ticked off' }).getAttribute('aria-valuetext')).toBe('2 of 8 ticked off');
  });

  it('leaves "Add an experience" out of every design for someone who can’t write the list', () => {
    show({ onAdd: null, yours: false });
    expect(screen.queryAllByRole('button', { name: 'Add an experience' })).toEqual([]);
    expect(screen.getAllByRole('button', { name: 'See the list' })).toHaveLength(4);
  });
});
