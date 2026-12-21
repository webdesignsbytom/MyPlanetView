// Every photo's frame on the map page is white (21 Dec 2026, the user's report and wish: "Ugh im
// still finding photos with the yellow ish border. The border for all photos is white"), a chosen
// one marked by the album's gold ring outside it, never by a frame of another colour.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import BucketPhotos from '@/components/bucketList/BucketPhotos';
import BucketTickPhotos from '@/components/bucketList/tick/BucketTickPhotos';
import OneShotOwnPhotos from '@/components/oneShots/OneShotOwnPhotos';
import PhotoUploadPreview from '@/components/photos/PhotoUploadPreview';
import AlbumPhotoRow from '@/components/photos/album/AlbumPhotoRow';
import TripCard from '@/components/trips/TripCard';
import OfferTile from '@/components/offers/OfferTile';
import GuidePhoto from '@/components/countries/GuidePhoto';
import LandmarkPhotoPrint from '@/components/map/celebration/LandmarkPhotoPrint';

const PHOTOS = [
  { id: 'p1', thumbUrl: '/1.jpg', displayUrl: '/d1.jpg' },
  { id: 'p2', thumbUrl: '/2.jpg', displayUrl: '/d2.jpg' },
];

// White, with nothing cream, brown or gold in the frame
const expectWhiteFrame = (element) => {
  const classes = element.className.split(' ');
  expect(classes).toContain('border-photo-white');
  expect(element.className).not.toMatch(/border-(poster|atlas|colour)|bg-poster-cream|border-\(--atlas/);
};

describe('the photo frames on the map page', () => {
  it('a done bucket list item’s photos, the one shown ringed in gold', () => {
    render(<BucketPhotos photos={PHOTOS} title='Gondola in Venice' />);
    expectWhiteFrame(screen.getByAltText('Photo 1 of 2: Gondola in Venice'));
    const shown = screen.getByRole('button', { name: 'Show photo 1' });
    const other = screen.getByRole('button', { name: 'Show photo 2' });
    expectWhiteFrame(shown);
    expectWhiteFrame(other);
    expect(shown.className).toContain('ring-atlas-gold-bright');
    expect(other.className).not.toContain('ring-2');
    fireEvent.click(other);
    expect(screen.getByRole('button', { name: 'Show photo 2' }).className).toContain('ring-atlas-gold-bright');
  });

  it('the photos chosen for a bucket list tick', () => {
    const { container } = render(<BucketTickPhotos source={{ mapId: 'm1' }} chosen={PHOTOS} onChange={vi.fn()} />);
    const tiles = container.querySelectorAll('[data-tick-photo]');
    expect(tiles).toHaveLength(2);
    tiles.forEach(expectWhiteFrame);
  });

  it('a One Shot tick’s own photos, the one shown ringed in gold', () => {
    render(<OneShotOwnPhotos photos={PHOTOS} shown={1} onShow={vi.fn()} />);
    const first = screen.getByRole('button', { name: 'Show photo 1' });
    const second = screen.getByRole('button', { name: 'Show photo 2' });
    expectWhiteFrame(first);
    expectWhiteFrame(second);
    expect(second.className).toContain('ring-atlas-gold-bright');
    expect(first.className).not.toContain('ring-atlas-gold-bright');
  });

  it('a photo on its way up, whatever its stage (the seal and cross say how it went)', () => {
    for (const stage of ['sending', 'done', 'failed']) {
      const { container, unmount } = render(
        <ul>
          <PhotoUploadPreview item={{ name: 'beach.jpg', stage, progress: 0.5, preview: '/b.jpg' }} />
        </ul>,
      );
      expectWhiteFrame(container.querySelector('[data-upload-preview]'));
      unmount();
    }
  });

  it('a trip’s cover in the trips list', () => {
    const { container } = render(
      <MemoryRouter>
        <ul>
          <TripCard trip={{ id: 't1', title: 'Italian summer', status: 'COMPLETED', coverThumbUrl: '/c.jpg' }} />
        </ul>
      </MemoryRouter>,
    );
    expectWhiteFrame(container.querySelector('[data-trip-card-photo]'));
  });

  // 22 Dec 2026, the user's pick, "option 8": the list's photo fills its ticket's stub, with no frame
  it('a photo in the album’s list layout has no frame at all', () => {
    const { container } = render(<AlbumPhotoRow photo={{ id: 'p1', caption: 'Sunrise', thumbUrl: '/1.jpg' }} onPress={vi.fn()} />);
    expect(container.querySelector('[data-album-row-photo]').className).not.toMatch(/border/);
  });

  it('a travel offer among a gallery’s photos, framed as they are', () => {
    const { container } = render(<OfferTile offer={{ id: 'o1', title: 'Hotels in Rome', partner: 'Example Stays', kind: 'HOTEL', imageKey: null }} />);
    const tile = container.querySelector('[data-offer-id]');
    expectWhiteFrame(tile);
    expect(tile.className).toContain('bg-photo-white');
  });
});

// The user said yes, the same day, to the pages off the map too
describe('the photo frames off the map page', () => {
  it('a country guide’s framed photo', () => {
    const photo = { avif: '/a.avif', webp: '/a.webp', width: 480, height: 360, author: 'Someone', licence: 'CC BY 4.0', source: 'https://example.org' };
    const { container } = render(<GuidePhoto photo={photo} />);
    expectWhiteFrame(container.querySelector('[data-guide-photo-frame]'));
  });

  it('a landmark’s print (the daily landmark’s, the Wonders page’s), never the atlas look’s cream', () => {
    const { container } = render(<LandmarkPhotoPrint slug='eiffel-tower' photoUrl='/eiffel.jpg' pop={false} />);
    const print = container.querySelector('[data-landmark-photo-print]').className;
    expect(print).toContain('bg-photo-white');
    expect(print).not.toContain('poster-cream');
  });
});
