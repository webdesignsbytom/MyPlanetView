import React, { Suspense, lazy, useState } from 'react';
// Hooks
import useScrapbookPhotos from '@/hooks/useScrapbookPhotos';
// Components
import Doodle from './art/Doodle';
import Tape from './art/Tape';
// Utils
import { SCRAPBOOK_PRINTS, printTilt } from '@/utils/scrapbook/sights';
import { formatDay } from '@/utils/functions/dates';
import { hashOf } from '@/utils/passport/passportBook';
import { photoCaption } from '@/utils/photos/photoCaption';

const PhotoAlbumViewer = lazy(() => import('@/components/photos/PhotoAlbumViewer'));

// How each card holds its photos (styles/scrapbook.css .scrap-print[data-look]): polaroids taped
// on kraft, white-edged prints with heart stickers on black card, prints in black photo corners
// on ivory, prints taped at their corners and overlapping on the vintage collage
const TILTED = new Set(['kraft', 'chalk', 'postcard']);
// The collage's prints taped at the other two corners: the 3rd and 5th (24 Dec 2026, the user's wish)
const TAPE_FLIPPED = new Set([2, 4]);

/**
 * A sight's photos stuck on its scrapbook page (the user: "Then your photos", "stuck in
 * images"): the first few as prints, held as its card holds them (`look`, the card: kraft,
 * chalk, corners or postcard; `tapes`, the page's two washi tapes), and "All N photos" for the
 * rest. A print opens the photos full screen (PhotoAlbumViewer), stepping through them all.
 * They're fetched only once the page comes near the screen (`near`); until then, and while they
 * load, the prints' empty frames hold their room. A sight ticked "been here" with no photo
 * says so, in the page's handwriting. With a `country` (a country's own page, 24 Dec 2026),
 * the map's photos of that country; `sight` is then the page (`{ id, name }`), and as how many
 * there are isn't known till they come, the empty frames stand in for a full set till then.
 * `examples` (the book picker's made-up pages) are pictures to stick in instead, `{ id, avif,
 * webp }`, fetching nothing and opening nothing.
 */
function ScrapbookPrints({ mapId, sight, country = null, near, look = 'kraft', tapes = [], examples = null }) {
  const id = country ? sight.id : sight.landmarkId;
  // How many there are: a landmark's stamp says; a country's, null (not known)
  const count = country ? null : sight.photoCount || 0;
  const fetched = useScrapbookPhotos(mapId, country ? null : sight.landmarkId, {
    enabled: !examples && near && (country ? true : count > 0),
    country,
  });
  const { nextCursor, loading, loaded, error, loadMore } = fetched;
  const photos = examples || fetched.photos;
  const [index, setIndex] = useState(null);

  if (count === 0 || (country && loaded && !photos.length)) {
    return (
      <p className='scrap-no-photos' data-sight-prints='none'>
        {country ? `No photos of ${sight.name} on the map yet.` : 'Been here, no photos of it on the map yet.'}
      </p>
    );
  }

  const shown = photos.slice(0, SCRAPBOOK_PRINTS);
  const frames = shown.length ? shown : Array.from({ length: Math.min(count ?? SCRAPBOOK_PRINTS, SCRAPBOOK_PRINTS) }, () => null);
  const more = examples ? false : country ? photos.length > SCRAPBOOK_PRINTS || Boolean(nextCursor) : count > SCRAPBOOK_PRINTS;
  const busy = !examples && !shown.length && !error;

  return (
    <div className='scrap-prints' data-look={look} data-sight-prints={busy ? 'loading' : 'ready'} aria-busy={busy ? 'true' : undefined}>
      {error ? (
        <p role='alert' className='text-sm font-medium text-status-critical'>
          {error}
        </p>
      ) : (
        <ul className='scrap-print-list' data-count={frames.length}>
          {frames.map((photo, i) => {
            const style = { '--tilt': `${TILTED.has(look) ? printTilt(id, i) : 0}deg` };
            const tape = tapes[i % Math.max(tapes.length, 1)] || { tone: 'mustard', pattern: 'plain' };
            const heart = look === 'chalk' && hashOf(`heart:${id}:${i}`) % 3 === 0;
            const caption = look === 'kraft' && photo ? photoCaption(photo) || formatDay(photo.takenAt || '') : '';
            const print = (
              <span className='scrap-print' data-look={look} style={style} data-tape-flip={look === 'postcard' && TAPE_FLIPPED.has(i) ? '' : undefined}>
                {look === 'kraft' || look === 'postcard' ? <Tape {...tape} className='scrap-print-tape' /> : null}
                {look === 'postcard' ? <Tape {...tape} className='scrap-print-tape scrap-print-tape-end' /> : null}
                {look === 'corners' ? <PhotoCorners /> : null}
                <span className='scrap-print-picture'>
                  {photo?.avif ? (
                    <picture className='contents'>
                      <source type='image/avif' srcSet={photo.avif} />
                      <img src={photo.webp} alt='' loading='lazy' decoding='async' draggable={false} />
                    </picture>
                  ) : photo?.thumbUrl ? (
                    <img src={photo.thumbUrl} alt='' loading='lazy' decoding='async' draggable={false} />
                  ) : null}
                </span>
                {look === 'kraft' ? <span className='scrap-print-caption'>{caption}</span> : null}
                {heart ? <Doodle name='hearts' className='scrap-print-heart' /> : null}
              </span>
            );
            return (
              <li key={photo?.id || `frame-${i}`} className='grid'>
                {examples ? (
                  <span aria-hidden='true' className='grid'>
                    {print}
                  </span>
                ) : photo ? (
                  <button
                    type='button'
                    className='scrap-print-button'
                    aria-label={`Open photo ${i + 1}${count ? ` of ${count}` : ''} of ${sight.name}${photoCaption(photo) ? `: ${photoCaption(photo)}` : ''}`}
                    onClick={() => setIndex(i)}
                    data-sight-print={photo.id}
                  >
                    {print}
                  </button>
                ) : (
                  <span aria-hidden='true' className='grid opacity-60'>
                    {print}
                  </span>
                )}
              </li>
            );
          })}
        </ul>
      )}
      {busy && loading ? <span className='sr-only'>Loading the photos of {sight.name}…</span> : null}
      {more && shown.length ? (
        <button type='button' className='scrap-all-photos' onClick={() => setIndex(0)} data-sight-all-photos=''>
          {count ? `All ${count} photos` : 'All the photos'}
        </button>
      ) : null}

      {index !== null && photos.length ? (
        <Suspense fallback={null}>
          <PhotoAlbumViewer
            photos={photos}
            index={Math.min(index, photos.length - 1)}
            onIndex={setIndex}
            hasMore={Boolean(nextCursor)}
            onLoadMore={loadMore}
            onClose={() => setIndex(null)}
          />
        </Suspense>
      ) : null}
    </div>
  );
}

// A print's four black photo corners
function PhotoCorners() {
  return (
    <span className='scrap-corners' aria-hidden='true'>
      <span data-corner='tl' />
      <span data-corner='tr' />
      <span data-corner='bl' />
      <span data-corner='br' />
    </span>
  );
}

export default ScrapbookPrints;
