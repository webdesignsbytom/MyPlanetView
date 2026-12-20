// Ticking a thing off from the bucket list's own page (src/components/bucketList/BucketPageTick.jsx;
// 20 Dec 2026, the user's wish): the map's own dialog once the map's details are in, the loading
// stamp in its place until then, or what went wrong. The whole flow is in
// tests/unit/pages/bucketList/BucketListPage.test.jsx.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import BucketPageTick from '@/components/bucketList/BucketPageTick';

vi.mock('@/components/bucketList/BucketTickDialog', () => ({
  default: ({ item, trips, uploader, visitStatusOf }) => (
    <div role='dialog' aria-label={`Tick it off: ${item.title}`} data-trips={trips.map((t) => t.id).join(',')} data-uploader={uploader ? uploader.mapId : 'none'}>
      <span data-status-is={visitStatusOf('IS') ?? 'none'} data-status-fr={visitStatusOf('FR') ?? 'none'} />
    </div>
  ),
}));

const ITEM = { id: 'b3', title: 'See the Northern Lights', countryCode: 'IS', done: false };
const MAP = {
  id: 'm1',
  role: 'EDITOR',
  splitUk: false,
  travellers: [],
  visits: [
    { countryCode: 'IS', status: 'WANT_TO_GO' },
    { countryCode: 'FR', status: 'VISITED' },
  ],
  uploadRules: { photosPerCountry: 30 },
  locked: false,
};
const show = (mapData, props = {}) =>
  render(<BucketPageTick item={ITEM} mapId='m1' mapData={{ map: null, trips: null, error: null, reload: () => {}, ...mapData }} onTick={vi.fn()} onTicked={vi.fn()} onClose={vi.fn()} {...props} />);

describe('BucketPageTick', () => {
  it('shows the loading stamp in the dialog’s place until the map’s details are in, and closes', () => {
    const onClose = vi.fn();
    show({}, { onClose });
    const dialog = screen.getByRole('dialog', { name: 'Tick it off' });
    expect(dialog.querySelector('[data-bucket-tick-loading]').getAttribute('role')).toBe('status');
    expect(dialog.textContent).toContain('Opening…');
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onClose).toHaveBeenCalled();
  });

  it('says what went wrong when they couldn’t be read', () => {
    show({ error: 'The map could not be loaded just now.' });
    expect(screen.getByRole('dialog', { name: 'Tick it off' }).textContent).toContain('The map could not be loaded just now.');
  });

  it('gives the map’s dialog its own trips, an uploader, and a wished-for place as not been to', () => {
    show({ map: MAP, trips: [{ id: 't1' }, { id: 't2', linked: true }] });
    const dialog = screen.getByRole('dialog', { name: 'Tick it off: See the Northern Lights' });
    // A group trip on someone else's map is never one of this map's own
    expect(dialog.getAttribute('data-trips')).toBe('t1');
    expect(dialog.getAttribute('data-uploader')).toBe('m1');
    expect(dialog.querySelector('[data-status-is]').getAttribute('data-status-is')).toBe('none');
    expect(dialog.querySelector('[data-status-fr]').getAttribute('data-status-fr')).toBe('VISITED');
  });

  it('gives no uploader on a map its plan has locked', () => {
    show({ map: { ...MAP, locked: true }, trips: [] });
    expect(screen.getByRole('dialog').getAttribute('data-uploader')).toBe('none');
  });
});
