// "Recently deleted" in Your maps (docs/API.md "Deleting a map"; 14 Dec 2026, the user's wish: "30
// days is fine"): the owner restores a map, a co-owner keeps it, then it opens.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { useLocation } from 'react-router-dom';
import MapBinSection from '@/components/map/MapBinSection';
import { keepMap, restoreMap } from '@/api/travelApi';
import { binnedMaps, forgetMapLists } from '@/utils/map/mapListCache';
import { withProviders } from './helpers';

vi.mock('@/api/travelApi', () => ({ keepMap: vi.fn(), restoreMap: vi.fn() }));
vi.mock('@/utils/map/mapListCache', () => ({ forgetMapLists: vi.fn(), binnedMaps: { peek: vi.fn(), load: vi.fn() } }));
vi.mock('@/components/plans/ExtraMapDialog', () => ({
  default: ({ reason, onPaid, onClose }) => (
    <div data-extra-map={reason}>
      <button type='button' onClick={onPaid}>
        Paid
      </button>
      <button type='button' onClick={onClose}>
        Not now
      </button>
    </div>
  ),
}));

const OWN = { id: 'b1', name: 'Our travels', daysLeft: 12, ownerName: null, canRestore: true, canKeep: false };
const THEIRS = { id: 'b2', name: 'Sam’s trips', daysLeft: 1, ownerName: 'Sam', canRestore: false, canKeep: true };
const LAST_DAY = { id: 'b3', name: 'Old map', daysLeft: 0, ownerName: null, canRestore: true, canKeep: false };

function Where() {
  return <p data-where={useLocation().pathname} />;
}

const show = (props = {}) => {
  const onOpened = vi.fn();
  const result = render(
    withProviders(
      <>
        <MapBinSection userId='u1' onOpened={onOpened} {...props} />
        <Where />
      </>,
      { route: '/maps/m1' },
    ),
  );
  const row = (id) => result.container.querySelector(`[data-binned-map="${id}"]`);
  return { ...result, onOpened, row, where: () => result.container.querySelector('[data-where]').getAttribute('data-where') };
};

const refusal = (status, message) => Object.assign(new Error('no'), { response: { status }, friendlyMessage: message });

beforeEach(() => {
  vi.clearAllMocks();
  binnedMaps.peek.mockReturnValue(null);
  binnedMaps.load.mockResolvedValue([OWN, THEIRS, LAST_DAY]);
});

describe('MapBinSection', () => {
  it('shows nothing while the bin is empty', async () => {
    binnedMaps.load.mockResolvedValue([]);
    const { container } = show();
    await waitFor(() => expect(binnedMaps.load).toHaveBeenCalledWith('u1'));
    expect(container.querySelector('[data-map-bin]')).toBeNull();
  });

  it('lists each map with its days left, whose it was, and what you can do', async () => {
    const { row } = show();
    expect(await screen.findByText('Recently deleted')).toBeTruthy();
    expect(screen.getByText('Deleted maps are kept 30 days, then deleted for good.')).toBeTruthy();
    expect(row('b1').textContent).toContain('Our travels');
    expect(row('b1').textContent).toContain('12 days left');
    expect(row('b1').querySelector('button').textContent).toBe('Restore');
    expect(row('b2').textContent).toContain('Deleted by Sam · 1 day left');
    expect(row('b2').querySelector('button').textContent).toBe('Keep the map');
    expect(row('b3').textContent).toContain('Its last day');
  });

  it('shows the list from earlier at once', () => {
    binnedMaps.peek.mockReturnValue([OWN]);
    binnedMaps.load.mockReturnValue(new Promise(() => {}));
    show();
    expect(screen.getByText('Our travels')).toBeTruthy();
  });

  it('restores a map, then opens it', async () => {
    restoreMap.mockResolvedValue({ map: { id: 'b1' } });
    const { row, onOpened, where } = show();
    await screen.findByText('Recently deleted');
    fireEvent.click(row('b1').querySelector('button'));
    await waitFor(() => expect(where()).toBe('/maps/b1'));
    expect(restoreMap).toHaveBeenCalledWith('b1');
    expect(keepMap).not.toHaveBeenCalled();
    expect(forgetMapLists).toHaveBeenCalled();
    expect(onOpened).toHaveBeenCalled();
  });

  it('keeps a co-owned map, then opens it', async () => {
    keepMap.mockResolvedValue({ map: { id: 'b2' } });
    const { row, where } = show();
    await screen.findByText('Recently deleted');
    fireEvent.click(row('b2').querySelector('button'));
    await waitFor(() => expect(where()).toBe('/maps/b2'));
    expect(keepMap).toHaveBeenCalledWith('b2');
  });

  it('offers to pay for an extra map when no map slot is free, then restores it', async () => {
    restoreMap.mockRejectedValueOnce(refusal(402, 'Every map is in use.')).mockResolvedValue({ map: { id: 'b1' } });
    const { container, row, where } = show();
    await screen.findByText('Recently deleted');
    fireEvent.click(row('b1').querySelector('button'));
    const dialog = await waitFor(() => {
      const found = container.querySelector('[data-extra-map]');
      expect(found).not.toBeNull();
      return found;
    });
    expect(dialog.getAttribute('data-extra-map')).toBe('restore');
    fireEvent.click(screen.getByText('Paid'));
    await waitFor(() => expect(where()).toBe('/maps/b1'));
    expect(restoreMap).toHaveBeenCalledTimes(2);
  });

  it('says why when it can’t, and stays', async () => {
    keepMap.mockRejectedValue(refusal(400, 'Not now.'));
    const { row, where } = show();
    await screen.findByText('Recently deleted');
    fireEvent.click(row('b2').querySelector('button'));
    expect((await screen.findByRole('alert')).textContent).toBe('Not now.');
    expect(where()).toBe('/maps/m1');
    expect(row('b2').querySelector('button').disabled).toBe(false);
  });

  it('is locked until the email address is verified', async () => {
    const { row } = show({ locked: true });
    await screen.findByText('Recently deleted');
    expect(row('b1').querySelector('button')).toBeNull();
    expect(row('b1').textContent).toContain('Verify your email address to restore a map');
    expect(row('b2').textContent).toContain('Verify your email address to keep a map');
  });
});
