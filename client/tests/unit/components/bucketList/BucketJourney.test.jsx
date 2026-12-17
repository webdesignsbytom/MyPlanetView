// The bucket list page's numbers card, redesigned (src/components/bucketList/BucketJourney.jsx;
// 16 Dec 2026, the user's wish): the three numbers as stamps, a flight path from Someday to Done,
// "Add an experience" and the ways on.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom';
import BucketJourney from '@/components/bucketList/BucketJourney';

function Elsewhere() {
  const location = useLocation();
  return <p data-elsewhere={location.pathname}>{JSON.stringify(location.state)}</p>;
}

const show = (props = {}) =>
  render(
    <MemoryRouter initialEntries={['/bucket-list']}>
      <Routes>
        <Route
          path='/bucket-list'
          element={<BucketJourney progress={{ items: 8, done: 2 }} yours ownMap mapHref='/map' onAdd={() => {}} onShowList={() => {}} {...props} />}
        />
        <Route path='/map' element={<Elsewhere />} />
      </Routes>
    </MemoryRouter>,
  );

const stat = (id) => document.querySelector(`[data-bucket-stat="${id}"]`);

describe('BucketJourney', () => {
  it('gives the list’s three numbers, each read with its words alone (the stamps have none)', () => {
    show();
    expect(document.querySelector('[data-bucket-stats]').getAttribute('data-bucket-progress')).toBe('2');
    expect(stat('items').textContent).toBe('8 Experiences on your list');
    expect(stat('done').textContent).toBe('2 Completed adventures');
    expect(stat('left').textContent).toBe('6 Still to explore');
    expect(stat('items').querySelector('svg').getAttribute('aria-hidden')).toBe('true');
  });

  it('flies a plane a quarter of the way from Someday to Done, read out as how many are ticked off', () => {
    show();
    const bar = screen.getByRole('progressbar', { name: 'Ticked off' });
    expect(bar.getAttribute('aria-valuenow')).toBe('2');
    expect(bar.getAttribute('aria-valuemax')).toBe('8');
    expect(bar.getAttribute('aria-valuetext')).toBe('2 of 8 ticked off');
    expect(document.querySelector('[data-bucket-flight-path]').getAttribute('data-bucket-flight-path')).toBe('25');
  });

  it('starts the plane at Someday on an empty list', () => {
    show({ progress: { items: 0, done: 0 } });
    expect(document.querySelector('[data-bucket-flight-path]').getAttribute('data-bucket-flight-path')).toBe('0');
    expect(screen.getByRole('progressbar').getAttribute('aria-valuetext')).toBe('0 of 0 ticked off');
  });

  it('adds and shows the list with its own buttons, and the map opens with its panel or the album', () => {
    const onAdd = vi.fn();
    const onShowList = vi.fn();
    const first = show({ onAdd, onShowList });
    fireEvent.click(document.querySelector('[data-bucket-add]'));
    expect(onAdd).toHaveBeenCalledTimes(1);
    expect(document.querySelector('[data-bucket-show-list]').textContent).toBe('Manage list');
    fireEvent.click(document.querySelector('[data-bucket-show-list]'));
    expect(onShowList).toHaveBeenCalledTimes(1);
    fireEvent.click(document.querySelector('[data-bucket-map-link]'));
    expect(JSON.parse(document.querySelector('[data-elsewhere="/map"]').textContent)).toEqual({ openPanel: 'bucket' });
    first.unmount();
    show();
    expect(document.querySelector('[data-bucket-photos-link]').textContent).toBe('My photos');
    fireEvent.click(document.querySelector('[data-bucket-photos-link]'));
    expect(JSON.parse(document.querySelector('[data-elsewhere="/map"]').textContent)).toEqual({ openPanel: 'photos' });
  });

  it('has no "Add an experience" for someone who can’t write the list, and says “the list”', () => {
    show({ onAdd: null, yours: false, ownMap: false });
    expect(document.querySelector('[data-bucket-add]')).toBeNull();
    expect(stat('items').textContent).toBe('8 Experiences on the list');
    expect(document.querySelector('[data-bucket-show-list]').textContent).toBe('See the list');
    expect(document.querySelector('[data-bucket-photos-link]').textContent).toBe('Photos');
  });
});
