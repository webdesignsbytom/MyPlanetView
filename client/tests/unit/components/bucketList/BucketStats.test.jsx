// The bucket list page's numbers card (src/components/bucketList/BucketStats.jsx; 16 Dec 2026, the
// user's design): on the list, done, still to do, and the page's four buttons.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom';
import BucketStats from '@/components/bucketList/BucketStats';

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
          element={<BucketStats progress={{ items: 9, done: 5 }} yours ownMap mapHref='/map' onAdd={() => {}} onShowList={() => {}} {...props} />}
        />
        <Route path='/map' element={<Elsewhere />} />
      </Routes>
    </MemoryRouter>,
  );

const stat = (id) => document.querySelector(`[data-bucket-stat="${id}"]`);

describe('BucketStats', () => {
  it('gives the list’s three numbers, each read with its words', () => {
    show();
    expect(document.querySelector('[data-bucket-stats]').getAttribute('data-bucket-progress')).toBe('5');
    expect(stat('items').textContent).toBe('9 Experiences on your list');
    expect(stat('done').textContent).toBe('5 Completed adventures');
    expect(stat('left').textContent).toBe('4 Still to explore');
  });

  it('adds and shows the list with its own buttons', () => {
    const onAdd = vi.fn();
    const onShowList = vi.fn();
    show({ onAdd, onShowList });
    fireEvent.click(document.querySelector('[data-bucket-add]'));
    expect(onAdd).toHaveBeenCalledTimes(1);
    const manage = document.querySelector('[data-bucket-show-list]');
    expect(manage.textContent).toBe('Manage list');
    fireEvent.click(manage);
    expect(onShowList).toHaveBeenCalledTimes(1);
  });

  it('opens the map with the bucket list’s panel, or with the photo album', () => {
    const first = show();
    const toMap = document.querySelector('[data-bucket-map-link]');
    expect(toMap.textContent).toBe('View on map');
    fireEvent.click(toMap);
    expect(JSON.parse(document.querySelector('[data-elsewhere="/map"]').textContent)).toEqual({ openPanel: 'bucket' });
    first.unmount();

    show();
    const photos = document.querySelector('[data-bucket-photos-link]');
    expect(photos.textContent).toBe('My photos');
    fireEvent.click(photos);
    expect(JSON.parse(document.querySelector('[data-elsewhere="/map"]').textContent)).toEqual({ openPanel: 'photos' });
  });

  it('offers no adding to someone who can’t write the list, and says “the list”', () => {
    show({ yours: false, ownMap: false, onAdd: null });
    expect(document.querySelector('[data-bucket-add]')).toBeNull();
    expect(stat('items').textContent).toBe('9 Experiences on the list');
    expect(document.querySelector('[data-bucket-photos-link]').textContent).toBe('Photos');
    expect(document.querySelector('[data-bucket-show-list]').textContent).toBe('See the list');
  });
});
