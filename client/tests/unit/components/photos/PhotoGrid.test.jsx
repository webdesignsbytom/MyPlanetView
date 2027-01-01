import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { install, observed, reach, uninstall } from '../scrapbook/observer';
import PhotoGrid from '@/components/photos/PhotoGrid';
import PhotoThumb from '@/components/photos/PhotoThumb';
import PhotoThumbFace from '@/components/photos/PhotoThumbFace';
import SortablePhotoGrid from '@/components/photos/SortablePhotoGrid';
import { AuthContext } from '@/auth/AuthContext';
import { UpgradeDialogContext } from '@/hooks/useUpgradeDialog';

vi.mock('@/components/offers/OfferTile', () => ({
  default: ({ offer, href }) => (
    <a data-offer-tile href={href}>
      {offer.title}
    </a>
  ),
}));

vi.mock('@/components/plans/FoundingCardTile', () => ({
  default: ({ founding }) => <a data-house-card='founding' href='/pricing'>{`${founding.left} left`}</a>,
}));
vi.mock('@/components/plans/HouseCardTile', () => ({
  default: ({ cardKey, href, fill }) => (
    <a data-house-card={cardKey} href={href} data-fill={fill ? '' : undefined}>
      {cardKey}
    </a>
  ),
}));

// The box useHouseSlotBox measured for a gallery (none until a test gives one)
const slotBox = vi.hoisted(() => ({ current: undefined }));
vi.mock('@/hooks/useHouseSlotBox', () => ({ default: (list, kind) => (kind ? slotBox.current : undefined) }));

const photosOf = (n) => Array.from({ length: n }, (_, i) => ({ id: `p${i + 1}`, caption: `Photo ${i + 1}`, thumbUrl: `/t/${i + 1}.jpg` }));

describe('PhotoThumbFace', () => {
  it('shows the thumbnail, the hidden mark and a waiting landmark suggestion', () => {
    const { container } = render(
      <PhotoThumbFace photo={{ id: 'a', thumbUrl: '/a.jpg', hidden: true, landmarks: [{ id: 'l', confirmed: false }] }} />,
    );
    const img = container.querySelector('img');
    expect(img.getAttribute('src')).toBe('/a.jpg');
    expect(img.getAttribute('draggable')).toBe('false');
    expect(screen.getByTitle('Hidden from viewers')).toBeTruthy();
    expect(screen.getByText('Landmark?')).toBeTruthy();
  });

  it('says nothing about landmarks once every match is confirmed', () => {
    render(<PhotoThumbFace photo={{ id: 'a', thumbUrl: '/a.jpg', landmarks: [{ id: 'l', confirmed: true }] }} />);
    expect(screen.queryByText('Landmark?')).toBeNull();
    expect(screen.queryByTitle('Hidden from viewers')).toBeNull();
  });

  it('says “Preparing…” for a video Mux is still converting, with no play mark', () => {
    const { container } = render(<PhotoThumbFace photo={{ id: 'v', kind: 'VIDEO', videoState: 'PROCESSING', durationS: 90 }} />);
    expect(screen.getByText('Preparing…')).toBeTruthy();
    expect(container.querySelector('img')).toBeNull();
    expect(screen.queryByText('1:30')).toBeNull();
  });

  it('says a failed video couldn’t be prepared', () => {
    render(<PhotoThumbFace photo={{ id: 'v', kind: 'VIDEO', videoState: 'FAILED' }} />);
    expect(screen.getByText('Couldn’t prepare')).toBeTruthy();
  });

  it('gives a ready video a play mark and its length', () => {
    render(<PhotoThumbFace photo={{ id: 'v', kind: 'VIDEO', videoState: 'READY', thumbUrl: '/v.jpg', durationS: 90 }} />);
    expect(screen.getByText('1:30').getAttribute('aria-hidden')).toBe('true');
  });
});

describe('PhotoThumb', () => {
  it('is a button named after the photo that opens it', () => {
    const onOpen = vi.fn();
    const photo = { id: 'a', caption: 'Eiffel Tower', thumbUrl: '/a.jpg' };
    render(<PhotoThumb photo={photo} onOpen={onOpen} />);
    fireEvent.click(screen.getByLabelText('Open Eiffel Tower'));
    expect(onOpen).toHaveBeenCalledWith(photo);
  });

  it('names a video by its length and state', () => {
    render(<PhotoThumb photo={{ id: 'v', kind: 'VIDEO', durationS: 42, videoState: 'PROCESSING' }} onOpen={() => {}} />);
    expect(screen.getByLabelText('Open Video, 42 seconds, being prepared')).toBeTruthy();
  });

  // 16 Dec 2026, the user's wish: in a country's ticket only the landmarks are prints
  // 21 Dec 2026, the user's wish: every photo's frame white
  it('is a print in a white frame, or with `plain` the photo alone', () => {
    const photo = { id: 'a', caption: 'Eiffel Tower', thumbUrl: '/a.jpg' };
    const { rerender } = render(<PhotoThumb photo={photo} onOpen={() => {}} />);
    const framed = screen.getByLabelText('Open Eiffel Tower');
    expect(framed.className).toContain('border-4');
    expect(framed.className).toContain('border-photo-white');
    expect(framed.className).not.toContain('poster-cream');
    expect(framed.hasAttribute('data-plain-photo')).toBe(false);
    rerender(<PhotoThumb photo={photo} onOpen={() => {}} plain />);
    const plain = screen.getByLabelText('Open Eiffel Tower');
    expect(plain.className).not.toContain('border');
    expect(plain.className).not.toContain('bg-poster-cream');
    expect(plain.hasAttribute('data-plain-photo')).toBe(true);
  });
});

describe('PhotoGrid', () => {
  it('lists the photos and opens one', () => {
    const onOpen = vi.fn();
    const photos = photosOf(2);
    render(<PhotoGrid photos={photos} onOpen={onOpen} />);
    fireEvent.click(screen.getByLabelText('Open Photo 2'));
    expect(onOpen).toHaveBeenCalledWith(photos[1]);
  });

  it('shows its empty text, and none while loading or failed', () => {
    const { rerender } = render(<PhotoGrid photos={[]} emptyText='Nothing here.' />);
    expect(screen.getByText('Nothing here.')).toBeTruthy();
    rerender(<PhotoGrid photos={[]} loading emptyText='Nothing here.' />);
    expect(screen.queryByText('Nothing here.')).toBeNull();
    expect(screen.getByText('Loading photos…')).toBeTruthy();
    // The photos' own loading stamp, the camera in its turning ring, never a plain spinner (19 Dec
    // 2026, the user's wish)
    const loader = document.querySelector('[data-list-loading="photos"]');
    expect(loader.getAttribute('role')).toBe('status');
    expect(loader.querySelector('[data-busy-ring]')).toBeTruthy();
    expect(loader.querySelector('svg')).toBeTruthy();
    rerender(<PhotoGrid photos={[]} error='No photos for you.' emptyText='Nothing here.' />);
    expect(screen.queryByText('Nothing here.')).toBeNull();
    expect(screen.getByText('No photos for you.').getAttribute('role')).toBe('alert');
  });

  // 17 Dec 2026, the user's wish: the photo album's lists load under its own loading page
  it('shows its loading page in its place while the first page loads, and the spinner after', () => {
    const page = <div data-loading-page=''>Loading the photos…</div>;
    const { container, rerender } = render(<PhotoGrid photos={[]} loading loadingPage={page} emptyText='Nothing here.' />);
    expect(container.firstElementChild.hasAttribute('data-loading-page')).toBe(true);
    expect(screen.queryByText('Loading photos…')).toBeNull();
    expect(screen.queryByText('Nothing here.')).toBeNull();
    // More photos on their way: the grid stays, with its small spinner
    rerender(<PhotoGrid photos={photosOf(2)} loading loadingPage={page} />);
    expect(container.querySelector('[data-loading-page]')).toBeNull();
    expect(screen.getByText('Loading photos…')).toBeTruthy();
    // Failed: the error, never the loading page
    rerender(<PhotoGrid photos={[]} error='No photos for you.' loadingPage={page} />);
    expect(container.querySelector('[data-loading-page]')).toBeNull();
    expect(screen.getByText('No photos for you.')).toBeTruthy();
  });

  // 17 Dec 2026, the user's wish: the album's views fill their room when they have no photos
  it('shows its empty page in its place when there are no photos, never while loading or failed', () => {
    const empty = <div data-empty-page=''>No photos yet</div>;
    const { container, rerender } = render(<PhotoGrid photos={[]} emptyPage={empty} emptyText='Nothing here.' />);
    expect(container.firstElementChild.hasAttribute('data-empty-page')).toBe(true);
    expect(screen.queryByText('Nothing here.')).toBeNull();
    rerender(<PhotoGrid photos={[]} loading emptyPage={empty} />);
    expect(container.querySelector('[data-empty-page]')).toBeNull();
    rerender(<PhotoGrid photos={[]} error='No photos for you.' emptyPage={empty} />);
    expect(container.querySelector('[data-empty-page]')).toBeNull();
    expect(screen.getByText('No photos for you.')).toBeTruthy();
    rerender(<PhotoGrid photos={photosOf(2)} emptyPage={empty} />);
    expect(container.querySelector('[data-empty-page]')).toBeNull();
  });

  it('keeps its photos at the top of a taller space', () => {
    const { container } = render(<PhotoGrid photos={photosOf(2)} />);
    expect(container.firstElementChild.className).toContain('content-start');
  });

  it('offers “Show more photos” while there are more', () => {
    const onLoadMore = vi.fn();
    render(<PhotoGrid photos={photosOf(1)} hasMore onLoadMore={onLoadMore} />);
    fireEvent.click(screen.getByText('Show more photos'));
    expect(onLoadMore).toHaveBeenCalled();
  });

  // 15 Dec 2026, the user's wish: the photo album loads the next page as you scroll to its end
  describe('loadOnScroll', () => {
    beforeEach(install);
    afterEach(uninstall);

    it('has no button: the next page loads as the grid’s end comes near', () => {
      const onLoadMore = vi.fn();
      const { container, rerender } = render(<PhotoGrid photos={photosOf(2)} hasMore onLoadMore={onLoadMore} loadOnScroll />);
      expect(screen.queryByText('Show more photos')).toBeNull();
      const marker = container.querySelector('[data-load-more-marker]');
      expect(marker.getAttribute('aria-hidden')).toBe('true');
      reach(marker);
      expect(onLoadMore).toHaveBeenCalledTimes(1);
      // While it loads, the spinner; once all are in, nothing
      rerender(<PhotoGrid photos={photosOf(2)} hasMore loading onLoadMore={onLoadMore} loadOnScroll />);
      expect(container.querySelector('[data-load-more-marker]')).toBeNull();
      expect(screen.getByText('Loading photos…')).toBeTruthy();
      rerender(<PhotoGrid photos={photosOf(4)} hasMore={false} onLoadMore={onLoadMore} loadOnScroll />);
      expect(container.querySelector('[data-load-more-marker]')).toBeNull();
      expect(screen.queryByText('Show more photos')).toBeNull();
      expect(screen.queryByText('Try again')).toBeNull();
    });

    it('after a failure, offers “Try again” instead of trying by itself', () => {
      const onLoadMore = vi.fn();
      const { container } = render(<PhotoGrid photos={photosOf(2)} hasMore error='No answer.' onLoadMore={onLoadMore} loadOnScroll />);
      expect(container.querySelector('[data-load-more-marker]')).toBeNull();
      expect(observed()).toEqual([]);
      fireEvent.click(screen.getByText('Try again'));
      expect(onLoadMore).toHaveBeenCalledTimes(1);
    });

    it('keeps “Show more photos” where the browser can’t tell', () => {
      uninstall();
      const onLoadMore = vi.fn();
      render(<PhotoGrid photos={photosOf(2)} hasMore onLoadMore={onLoadMore} loadOnScroll />);
      fireEvent.click(screen.getByText('Show more photos'));
      expect(onLoadMore).toHaveBeenCalled();
    });
  });

  it('frames its photos unless `plain`', () => {
    const { container, rerender } = render(<PhotoGrid photos={photosOf(2)} onOpen={() => {}} />);
    expect(container.querySelector('[data-plain-photo]')).toBeNull();
    rerender(<PhotoGrid photos={photosOf(2)} onOpen={() => {}} plain />);
    expect(container.querySelectorAll('[data-plain-photo]')).toHaveLength(2);
  });

  // 18 Dec 2026, the user's wish: a country ticket's photos touch, with no gap across or down
  it('sets plain photos with no gap between them, framed ones a little apart', () => {
    const { container, rerender } = render(<PhotoGrid photos={photosOf(2)} onOpen={() => {}} />);
    expect(container.querySelector('ul').className).toContain('gap-2');
    rerender(<PhotoGrid photos={photosOf(2)} onOpen={() => {}} plain />);
    const list = container.querySelector('ul');
    expect(list.className).toContain('gap-0');
    expect(list.className).not.toContain('gap-2');
  });

  it('keeps `plain` while rearranging', { timeout: 20000 }, async () => {
    const { container } = render(<PhotoGrid photos={photosOf(2)} onOpen={() => {}} onMove={vi.fn()} plain />);
    fireEvent.click(screen.getByText('Rearrange photos'));
    await waitFor(() => expect(container.querySelector('[aria-roledescription="movable photo"]')).toBeTruthy(), { timeout: 10000 });
    const tiles = container.querySelectorAll('[aria-roledescription="movable photo"]');
    expect([...tiles].every((t) => t.hasAttribute('data-plain-photo') && !t.className.includes('border'))).toBe(true);
    expect(tiles[0].closest('ul').className).toContain('gap-0');
  });

  it('puts a caption under each photo', () => {
    render(<PhotoGrid photos={photosOf(2)} caption={(p) => `In ${p.id}`} />);
    expect(screen.getByText('In p1')).toBeTruthy();
    expect(screen.getByText('In p2')).toBeTruthy();
  });

  it('puts an offer card after every `every` photos, with the photos around the slot', () => {
    const cardAt = vi.fn((slot) => ({ offer: { title: `Offer ${slot}` }, href: `/go/${slot}` }));
    const { container } = render(<PhotoGrid photos={photosOf(7)} offerSlots={{ every: 3, cardAt }} />);
    const slots = container.querySelectorAll('[data-offer-slot]');
    expect([...slots].map((s) => s.getAttribute('data-offer-slot'))).toEqual(['0', '1']);
    // The card comes straight after the third photo, in reading order
    const items = [...container.querySelectorAll('ul > li')];
    expect(items[3].getAttribute('data-offer-slot')).toBe('0');
    expect(items[7].getAttribute('data-offer-slot')).toBe('1');
    // Slot 0's photos: the third, the fourth, the second, the fifth, the first, the sixth
    expect(cardAt.mock.calls[0][1].map((p) => p.id)).toEqual(['p3', 'p4', 'p2', 'p5', 'p1', 'p6']);
  });

  // 9 Dec 2026, the user's yes: "No ads with Business" under each card, for someone signed in
  it('puts “No ads with Business” under each card, opening the upgrade dialog', () => {
    const cardAt = (slot) => ({ offer: { title: `Offer ${slot}` }, href: `/go/${slot}` });
    const show = vi.fn();
    const { container } = render(
      <AuthContext.Provider value={{ user: { id: 'u1' } }}>
        <UpgradeDialogContext.Provider value={show}>
          <PhotoGrid photos={photosOf(6)} offerSlots={{ every: 3, cardAt }} />
        </UpgradeDialogContext.Provider>
      </AuthContext.Provider>,
    );
    const slot = container.querySelector('[data-offer-slot="0"]');
    expect(slot.querySelector('[data-offer-tile]')).toBeTruthy();
    fireEvent.click(slot.querySelector('[data-no-ads]'));
    expect(show).toHaveBeenCalledWith(expect.objectContaining({ limit: 'ads', account: true }));
    expect(container.querySelectorAll('[data-no-ads]')).toHaveLength(2);
  });

  // 19 Dec 2026, the user's choice: our own card while no travel offer is live, never "No ads"
  it('draws our founding members’ card in its slot, with no “No ads with Business” under it', () => {
    const cardAt = (slot) => (slot === 0 ? { house: 'founding', founding: { places: 250, left: 112 }, placement: 'GALLERY' } : null);
    const { container } = render(
      <AuthContext.Provider value={{ user: { id: 'u1' } }}>
        <UpgradeDialogContext.Provider value={vi.fn()}>
          <PhotoGrid photos={photosOf(6)} offerSlots={{ every: 3, cardAt }} />
        </UpgradeDialogContext.Provider>
      </AuthContext.Provider>,
    );
    const slot = container.querySelector('[data-offer-slot="0"]');
    expect(slot.querySelector('[data-house-card="founding"]').textContent).toBe('112 left');
    expect(slot.querySelector('[data-offer-tile]')).toBeNull();
    expect(container.querySelector('[data-no-ads]')).toBeNull();
    expect(container.querySelectorAll('[data-offer-slot]')).toHaveLength(1);
  });

  // 26 Dec 2026, the user's wish: a variety of our own cards, each to its own page
  it('draws our other own cards in their slot, to their own page, with no “No ads with Business” under them', () => {
    const cardAt = (slot) => (slot === 0 ? { house: 'passport', founding: null, href: '/maps/m1/passport', placement: 'GALLERY' } : null);
    const { container } = render(
      <AuthContext.Provider value={{ user: { id: 'u1' } }}>
        <UpgradeDialogContext.Provider value={vi.fn()}>
          <PhotoGrid photos={photosOf(6)} offerSlots={{ every: 3, cardAt }} />
        </UpgradeDialogContext.Provider>
      </AuthContext.Provider>,
    );
    const card = container.querySelector('[data-offer-slot="0"] [data-house-card="passport"]');
    expect(card.getAttribute('href')).toBe('/maps/m1/passport');
    expect(container.querySelector('[data-house-card="founding"]')).toBeNull();
    expect(container.querySelector('[data-no-ads]')).toBeNull();
  });

  // 29 Dec 2026, the user: no empty ad slots, our own card in any slot no offer fills
  it('draws our own card in any slot, beside the travel offers in theirs', () => {
    const cardAt = (slot) =>
      slot === 1 ? { offer: { title: 'Offer 1' }, href: '/go/1' } : { house: slot === 0 ? 'shopMug' : 'gift', founding: null, href: '/x', audience: 'owner', placement: 'GALLERY' };
    const { container } = render(
      <AuthContext.Provider value={{ user: { id: 'u1' } }}>
        <UpgradeDialogContext.Provider value={vi.fn()}>
          <PhotoGrid photos={photosOf(9)} offerSlots={{ every: 3, cardAt }} />
        </UpgradeDialogContext.Provider>
      </AuthContext.Provider>,
    );
    expect(container.querySelector('[data-offer-slot="0"] [data-house-card="shopMug"]')).not.toBeNull();
    expect(container.querySelector('[data-offer-slot="1"] [data-offer-tile]')).not.toBeNull();
    expect(container.querySelector('[data-offer-slot="2"] [data-house-card="gift"]')).not.toBeNull();
  });

  it('leaves a slot empty when there is no card for it', () => {
    const { container } = render(<PhotoGrid photos={photosOf(3)} offerSlots={{ every: 3, cardAt: () => null }} />);
    expect(container.querySelector('[data-offer-slot]')).toBeNull();
  });

  it('only offers rearranging to editors with two photos or more', () => {
    const { rerender } = render(<PhotoGrid photos={photosOf(2)} />);
    expect(screen.queryByText('Rearrange photos')).toBeNull();
    rerender(<PhotoGrid photos={photosOf(1)} onMove={vi.fn()} />);
    expect(screen.queryByText('Rearrange photos')).toBeNull();
    rerender(<PhotoGrid photos={photosOf(2)} onMove={vi.fn()} />);
    expect(screen.getByText('Rearrange photos')).toBeTruthy();
  });

  it('swaps in the sortable grid while rearranging, never with offer cards', { timeout: 20000 }, async () => {
    const cardAt = () => ({ offer: { title: 'Hotel' }, href: '/go/1' });
    const { container } = render(<PhotoGrid photos={photosOf(3)} onMove={vi.fn()} offerSlots={{ every: 3, cardAt }} />);
    expect(container.querySelector('[data-offer-slot]')).toBeTruthy();
    fireEvent.click(screen.getByText('Rearrange photos'));
    expect(screen.getByText(/Drag a photo to its new place/)).toBeTruthy();
    expect(screen.getByText('Done rearranging')).toBeTruthy();
    expect(container.querySelector('[data-offer-slot]')).toBeNull();
    await waitFor(() => expect(container.querySelector('[aria-roledescription="movable photo"]')).toBeTruthy(), { timeout: 10000 });
    fireEvent.click(screen.getByText('Done rearranging'));
    expect(screen.getByText('Rearrange photos')).toBeTruthy();
  });
});

describe('SortablePhotoGrid', () => {
  it('draws each photo as a movable tile named after it, with spoken instructions', () => {
    const { container } = render(<SortablePhotoGrid photos={photosOf(3)} onMove={vi.fn()} columnsClass='grid-cols-3' />);
    const tiles = container.querySelectorAll('[aria-roledescription="movable photo"]');
    expect(tiles.length).toBe(3);
    expect(tiles[0].getAttribute('aria-label')).toBe('Photo 1');
    expect(container.querySelector('ul').className).toContain('grid-cols-3');
    expect(screen.getByText(/Press Space or Enter to pick up this photo/)).toBeTruthy();
    expect(tiles[0].className).toContain('border-photo-white');
  });

  it('draws the tiles with no frame when `plain`', () => {
    const { container } = render(<SortablePhotoGrid photos={photosOf(2)} onMove={vi.fn()} columnsClass='grid-cols-3' plain />);
    const tiles = container.querySelectorAll('[aria-roledescription="movable photo"]');
    expect([...tiles].every((t) => t.hasAttribute('data-plain-photo') && !t.className.includes('border'))).toBe(true);
    expect(container.querySelector('ul').className).toContain('gap-0');
  });
});

describe('PhotoGrid: under headings (the album by date taken)', () => {
  it('starts a section wherever the heading changes, with no rearranging or offers', () => {
    const photos = [
      { id: 'a', takenAt: '2020-01-14T09:00:00Z', thumbUrl: '/a.jpg' },
      { id: 'b', takenAt: '2020-01-03T09:00:00Z', thumbUrl: '/b.jpg' },
      { id: 'c', takenAt: '2012-03-02T09:00:00Z', thumbUrl: '/c.jpg' },
      { id: 'd', takenAt: null, thumbUrl: '/d.jpg' },
    ];
    const heading = (photo) => (photo.takenAt ? photo.takenAt.slice(0, 7) : 'Date not known');
    const offerSlots = { every: 1, cardAt: () => ({ offer: { title: 'Ad' }, href: '/go/1' }) };
    const { container } = render(<PhotoGrid photos={photos} onOpen={() => {}} onMove={vi.fn()} offerSlots={offerSlots} heading={heading} />);
    const sections = [...container.querySelectorAll('[data-photo-heading]')];
    expect(sections.map((s) => s.getAttribute('data-photo-heading'))).toEqual(['2020-01', '2012-03', 'Date not known']);
    expect(sections.map((s) => s.querySelectorAll('li').length)).toEqual([2, 1, 1]);
    expect(screen.queryByText('Rearrange photos')).toBeNull();
    expect(container.querySelector('[data-offer-tile]')).toBeNull();
  });
});

// 29 Dec 2026, the user's sizes (docs/adverts/PLACEMENTS.md section 3): our advert fills a box of
// whole rows of photos in the country's, trip's and album's galleries
describe('PhotoGrid slotKind', () => {
  const house = (slot) => ({ house: 'gift', founding: null, href: '/gifts', audience: 'owner', placement: 'GALLERY', slot });
  const grid = (props) =>
    render(
      <AuthContext.Provider value={{ user: { id: 'u1' } }}>
        <UpgradeDialogContext.Provider value={vi.fn()}>
          <PhotoGrid photos={photosOf(12)} offerSlots={{ every: 6, cardAt: house }} {...props} />
        </UpgradeDialogContext.Provider>
      </AuthContext.Provider>,
    );

  afterEach(() => {
    slotBox.current = undefined;
  });

  it('gives our advert its box: from the row’s start, part of the row, rows tall, its height, filled', () => {
    slotBox.current = { span: 3, full: false, rows: 4, height: 681 };
    const { container } = grid({ slotKind: 'trip' });
    const slots = container.querySelectorAll('li[data-house-slot="trip"]');
    expect(slots).toHaveLength(2);
    expect(slots[0].getAttribute('data-offer-slot')).toBe('0');
    expect(slots[0].style.gridColumn).toBe('1 / span 3');
    expect(slots[0].style.gridRow).toBe('span 4');
    expect(slots[0].style.height).toBe('681px');
    expect(slots[0].querySelector('[data-house-card="gift"]').hasAttribute('data-fill')).toBe(true);
    expect(slots[0].className).not.toContain('col-span-full');
  });

  // 29 Dec 2026, the user: adverts never one under another
  it('counts the next slot from after the photos beside our advert', () => {
    slotBox.current = { span: 3, full: false, rows: 4, height: 681, cols: 6 };
    const { container } = grid({ slotKind: 'trip', photos: photosOf(40), offerSlots: { every: 12, cardAt: house } });
    const slots = [...container.querySelectorAll('li[data-house-slot="trip"]')];
    // After the 12th photo, then twelve beside it and twelve more: after the 36th
    const items = [...container.querySelectorAll('ul > li')];
    expect(items.indexOf(slots[0])).toBe(12);
    expect(items.indexOf(slots[1])).toBe(37);
  });

  it('takes the whole row without spanning rows where the box is the full row', () => {
    slotBox.current = { span: 3, full: true, rows: 2, height: 440 };
    const { container } = grid({ slotKind: 'country' });
    const slot = container.querySelector('li[data-house-slot="country"]');
    expect(slot.style.gridColumn).toBe('1 / span 3');
    expect(slot.style.gridRow).toBe('');
    expect(slot.style.height).toBe('440px');
  });

  it('shows none where the gallery has none (the album on a phone on its side), and none before it’s measured', () => {
    slotBox.current = null;
    const { container, unmount } = grid({ slotKind: 'album' });
    expect(container.querySelector('[data-offer-slot]')).toBeNull();
    expect(container.querySelectorAll('li')).toHaveLength(12);
    unmount();
    slotBox.current = undefined;
    const again = grid({ slotKind: 'album' });
    expect(again.container.querySelector('[data-offer-slot]')).toBeNull();
  });

  it('keeps a travel offer one cell like a photo', () => {
    slotBox.current = { span: 3, full: false, rows: 4, height: 681 };
    const { container } = grid({ slotKind: 'trip', offerSlots: { every: 6, cardAt: (slot) => ({ offer: { title: `Offer ${slot}` }, href: '/go' }) } });
    expect(container.querySelector('[data-house-slot]')).toBeNull();
    expect(container.querySelectorAll('[data-offer-tile]')).toHaveLength(2);
  });

  it('keeps our advert a banner across the row in a gallery with no box', () => {
    slotBox.current = { span: 3, full: false, rows: 4, height: 681 };
    const { container } = grid({});
    const slot = container.querySelector('li[data-offer-slot="0"]');
    expect(slot.className).toContain('col-span-full');
    expect(slot.hasAttribute('data-house-slot')).toBe(false);
    expect(slot.querySelector('[data-house-card="gift"]').hasAttribute('data-fill')).toBe(false);
  });
});
