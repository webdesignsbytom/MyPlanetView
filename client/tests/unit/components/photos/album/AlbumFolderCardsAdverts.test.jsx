// Our advert among the album's country and trip cards (29 Dec 2026, the user's wishes: "lets have
// it 2 wide", "i like 2 rows" on a phone, "end of the second row and then every 12";
// docs/adverts/PLACEMENTS.md): src/components/photos/album/AlbumFolderCards.jsx
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import AlbumFolderCards from '@/components/photos/album/AlbumFolderCards';
import useGalleryOffers from '@/hooks/useGalleryOffers';

vi.mock('@/hooks/useGalleryOffers', () => ({
  default: vi.fn(({ every }) => (every ? { every, cardAt: (slot) => ({ house: 'gift', founding: null, href: '/gifts', audience: 'owner', placement: 'GALLERY', slot }) } : null)),
}));
// The box the advert fills (useHouseSlotBox's, measured from the cards' grid)
const slotBox = vi.hoisted(() => ({ current: undefined }));
vi.mock('@/hooks/useHouseSlotBox', () => ({ default: () => slotBox.current }));
vi.mock('@/components/plans/HouseSlotCard', () => ({
  default: ({ card, fill }) => <a data-house-card={card.house} data-fill={fill ? '' : undefined} href={card.href} />,
}));

const folders = Array.from({ length: 25 }, (_, i) => ({ key: `c${i + 1}`, title: `Country ${i + 1}`, line: '3 photos', cover: null }));
const ADVERTS = { every: 12, slotKey: 'map:m1:album', mapId: 'm1' };
const slots = (container) => [...container.querySelectorAll('li[data-offer-slot]')];
const before = (slot) => slot.previousElementSibling.querySelector('[data-photo-folder]').getAttribute('data-photo-folder');

afterEach(() => {
  slotBox.current = undefined;
});

describe('AlbumFolderCards adverts', () => {
  it('puts our advert at the end of the second row, two cards wide, then every 12 cards', () => {
    slotBox.current = { span: 2, full: false, rows: 1, height: 257, cols: 5 };
    const { container } = render(<AlbumFolderCards label='Countries' folders={folders} onOpen={vi.fn()} adverts={ADVERTS} kind='country' />);
    expect(useGalleryOffers).toHaveBeenLastCalledWith(expect.objectContaining({ every: 12, slotKey: 'map:m1:album:country-cards', mapId: 'm1', fill: true }));
    const shown = slots(container);
    expect(shown.map(before)).toEqual(['c8', 'c20']);
    expect(shown[0].getAttribute('data-house-slot')).toBe('cards');
    // Where it falls in the row, not from the row's start
    expect(shown[0].style.gridColumn).toBe('span 2');
    expect(shown[0].style.gridRow).toBe('');
    expect(shown[0].style.height).toBe('257px');
    expect(shown[0].querySelector('[data-house-card="gift"]').hasAttribute('data-fill')).toBe(true);
  });

  it('on a phone, one card wide and two tall, after the third card', () => {
    slotBox.current = { span: 1, full: false, rows: 2, height: 280, cols: 2 };
    const { container } = render(<AlbumFolderCards label='Trips' folders={folders.slice(0, 6)} onOpen={vi.fn()} adverts={ADVERTS} kind='trip' />);
    const [slot] = slots(container);
    expect(before(slot)).toBe('c3');
    expect(slot.style.gridRow).toBe('span 2');
    expect(useGalleryOffers).toHaveBeenLastCalledWith(expect.objectContaining({ slotKey: 'map:m1:album:trip-cards' }));
  });

  it('shows none without the map’s adverts, on a phone on its side, or where there’s no second row', () => {
    slotBox.current = { span: 2, full: false, rows: 1, height: 257, cols: 5 };
    const none = render(<AlbumFolderCards label='Countries' folders={folders} onOpen={vi.fn()} />);
    expect(slots(none.container)).toHaveLength(0);
    none.unmount();
    const few = render(<AlbumFolderCards label='Countries' folders={folders.slice(0, 7)} onOpen={vi.fn()} adverts={ADVERTS} />);
    expect(slots(few.container)).toHaveLength(0);
    few.unmount();
    slotBox.current = null;
    const { container } = render(<AlbumFolderCards label='Countries' folders={folders} onOpen={vi.fn()} adverts={ADVERTS} />);
    expect(slots(container)).toHaveLength(0);
    expect(container.querySelectorAll('[data-photo-folder]')).toHaveLength(25);
  });
});
