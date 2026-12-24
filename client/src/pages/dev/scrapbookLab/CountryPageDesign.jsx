import React, { useId } from 'react';
// Components
import LandmarkStamp from '@/components/passport/LandmarkStamp';
import BinderRings from '@/components/scrapbook/art/BinderRings';
import Doodle from '@/components/scrapbook/art/Doodle';
import MapScrap from '@/components/scrapbook/art/MapScrap';
import Postmark from '@/components/scrapbook/art/Postmark';
import Tape from '@/components/scrapbook/art/Tape';
// Utils
import { countryName } from '@/utils/map/countries';
import { posterUrl, postersFor } from '@/utils/map/posterData';
import { formatDay } from '@/utils/functions/dates';
import { hashOf, stampDate } from '@/utils/passport/passportBook';
import { artTilt } from '@/utils/scrapbook/scrapbook';
import { photoCaption } from '@/utils/photos/photoCaption';

// The photos stuck on a page, and the passport stamps
const PRINTS = 6;
const STAMPS = 4;

const tilt = (id, key, most) => ({ '--turn': `${artTilt(id, key, most).toFixed(2)}deg` });
const day = (value) => (value ? String(value).slice(0, 10) : '');

// The latest day on the page: its last stamp's, or its last photo's
function latestDay(page, photos) {
  const days = [...(page.stamps || []).map((stamp) => day(stamp.stampedOn)), ...photos.map((photo) => day(photo.takenAt))].filter(Boolean);
  return days.length ? days.sort().at(-1) : '';
}

/**
 * Scrapbook lab only (24 Dec 2026, the user's wishes in pageDesigns.js): one country's
 * scrapbook page in one of the lab's designs (`design`, a PAGE_DESIGNS row), as a big
 * landscape album page: the country's name and dates, its travel poster big enough to see, the
 * map's photos of it (`photos`, the first few), the notes (`note`, typed in the lab), its
 * passport stamps with a drawn postage stamp and a postmark, and a scrap of the map. `page` is
 * the passport's page for the country. `blank` draws the design with the pictures and names
 * left out, as a new country's page would start. No tests, as the design lab.
 */
function CountryPageDesign({ design, page, photos = [], note = '', blank = false }) {
  const titleId = useId();
  const code = page.countryCode;
  const place = countryName(code);
  const poster = postersFor(code)[0] || null;
  const stamps = (page.stamps || []).slice(0, STAMPS);
  const id = `${design.id}:${code}`;
  const [tapeA, tapeB] = design.tapes;
  const latest = latestDay(page, photos);
  const dates = [
    ['First visit', formatDay(day(page.enteredOn)) || 'No date yet'],
    ['Latest', formatDay(latest) || 'No date yet'],
    ['Landmarks', String((page.stamps || []).length)],
  ];

  return (
    <article
      aria-labelledby={titleId}
      className='scrap-page cpage poster-look'
      data-paper={design.paper}
      data-design={design.id}
      data-blank={blank ? '' : undefined}
    >
      <BinderRings />
      <DesignArt design={design.id} words={blank ? '' : stamps.map((stamp) => stamp.name).join(' · ') || place} />

      <div className='cpage-grid'>
        <header className='cpage-title-area'>
          {design.ribbon ? (
            <p className='cpage-ribbon' aria-hidden='true'>
              {design.ribbon}
            </p>
          ) : null}
          <h4 id={titleId} className='cpage-title'>
            {blank ? (
              <>
                <span className='sr-only'>A blank page</span>
                <span className='cpage-blank-line' aria-hidden='true' />
              </>
            ) : (
              place
            )}
          </h4>
          {design.id === 'journal' || design.id === 'night' ? <Doodle name='swoosh' className='cpage-swoosh' pen={2.2} /> : null}
          <dl className='cpage-dates' style={tilt(id, 'dates', design.id === 'journal' ? 2 : 0)}>
            {dates.map(([label, words]) => (
              <div key={label}>
                <dt>{label}</dt>
                <dd>{blank ? <span className='cpage-blank-words' /> : words}</dd>
              </div>
            ))}
          </dl>
        </header>

        <div className='cpage-poster-area'>
          <figure className='cpage-poster' style={{ ...tilt(id, 'poster', 3), '--ratio': (poster?.ratio || '2/3').replace('/', ' / ') }}>
            <PosterHolder design={design.id} tapes={design.tapes} />
            <span className='cpage-poster-picture'>
              {poster && !blank ? (
                <picture className='contents'>
                  <source type='image/avif' srcSet={posterUrl(poster.name, 'avif')} />
                  <img src={posterUrl(poster.name, 'webp')} alt={`${place}’s travel poster`} loading='lazy' decoding='async' draggable='false' />
                </picture>
              ) : (
                <span className='cpage-poster-empty' aria-hidden='true'>
                  <Doodle name='mountains' pen={1.2} />
                </span>
              )}
            </span>
          </figure>
        </div>

        <div className='cpage-photos-area'>
          <ul className='cpage-photo-list' aria-label={blank ? 'Room for photos' : `Photos of ${place}`}>
            {Array.from({ length: PRINTS }, (_, i) => {
              const photo = blank ? null : photos[i] || null;
              const look = design.look;
              const caption = look === 'kraft' && photo ? photoCaption(photo) || formatDay(photo.takenAt || '') : '';
              const heart = look === 'chalk' && photo && hashOf(`heart:${code}:${i}`) % 3 === 0;
              return (
                <li key={photo?.id || `frame-${i}`} className='grid' data-empty={photo ? undefined : ''}>
                  <span className='scrap-print' data-look={look} style={{ '--tilt': `${look === 'corners' ? 0 : artTilt(code, `print${i}`, 3).toFixed(2)}deg` }}>
                    {look === 'kraft' || look === 'postcard' ? <Tape {...(i % 2 ? tapeB : tapeA)} className='scrap-print-tape' /> : null}
                    {look === 'postcard' ? <Tape {...(i % 2 ? tapeA : tapeB)} className='scrap-print-tape scrap-print-tape-end' /> : null}
                    {look === 'corners' ? <PhotoCorners /> : null}
                    <span className='scrap-print-picture'>
                      {photo?.thumbUrl ? <img src={photo.thumbUrl} alt={photoCaption(photo) || ''} loading='lazy' decoding='async' draggable={false} /> : null}
                    </span>
                    {look === 'kraft' ? <span className='scrap-print-caption'>{caption}</span> : null}
                    {heart ? <Doodle name='hearts' className='scrap-print-heart' /> : null}
                  </span>
                </li>
              );
            })}
          </ul>
        </div>

        <div className='cpage-notes-area'>
          <section className='cpage-notes' aria-label='Notes' style={tilt(id, 'notes', 1.5)}>
            {design.id === 'journal' || design.id === 'collage' ? <Tape {...tapeB} className='cpage-notes-tape' /> : null}
            <p className='cpage-notes-heading'>{design.notesHeading}</p>
            <p className='cpage-notes-text'>{blank ? '' : note}</p>
          </section>
        </div>

        <div className='cpage-stamps-area' aria-hidden='true'>
          <span className='scrap-postage cpage-postage' style={tilt(id, 'postage', 6)}>
            <span className='scrap-postage-face'>
              <span className='scrap-postage-blank'>
                <Doodle name={design.id === 'night' ? 'star' : design.id === 'journal' ? 'balloon' : 'mountains'} className='w-4/5' pen={1.4} />
              </span>
              <span className='scrap-postage-name'>{blank ? '' : place}</span>
            </span>
          </span>
          {blank ? (
            <>
              <span className='cpage-stamp-blank' />
              <span className='cpage-stamp-blank' />
            </>
          ) : (
            <>
              <Postmark place={place} day={stampDate(page.enteredOn)} className='cpage-postmark' />
              {stamps.map((stamp) => (
                <span key={stamp.landmarkId} className='cpage-landmark-stamp' style={tilt(stamp.landmarkId, 'cpage', 8)}>
                  <LandmarkStamp stamp={stamp} countryCode={code} />
                </span>
              ))}
            </>
          )}
        </div>

        <div className='cpage-map-area' aria-hidden='true'>
          {blank ? <span className='cpage-map-blank' style={tilt(id, 'map', 4)} /> : <MapScrap code={code} className='cpage-map' style={tilt(id, 'map', 4)} />}
          <Tape {...tapeA} className='cpage-map-tape' />
        </div>
      </div>
    </article>
  );
}

// What holds the poster on: two strips of tape, a bulldog clip, white or black photo corners
function PosterHolder({ design, tapes }) {
  if (design === 'collage') {
    return (
      <>
        <Tape {...tapes[0]} className='cpage-poster-tape' />
        <Tape {...tapes[1]} className='cpage-poster-tape cpage-poster-tape-end' />
      </>
    );
  }
  if (design === 'journal') return <Doodle name='clip' className='cpage-clip' />;
  return <PhotoCorners />;
}

// A print's (or the poster's) four photo corners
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

// Each design's drawings round the page, behind everything
function DesignArt({ design, words }) {
  if (design === 'collage') {
    return (
      <span className='scrap-collage' aria-hidden='true'>
        <span className='scrap-collage-script'>{words || 'Travel memories'}</span>
        <Doodle name='rose' className='scrap-collage-rose scrap-collage-rose-top' />
        <Doodle name='rose' className='scrap-collage-rose scrap-collage-rose-bottom' />
        <Doodle name='compass' className='cpage-art cpage-art-compass' pen={1.4} />
      </span>
    );
  }
  if (design === 'journal') {
    return (
      <span className='cpage-art-layer' aria-hidden='true'>
        <Doodle name='plane' className='cpage-art cpage-art-plane' pen={1.6} />
        <Doodle name='sun' className='cpage-art cpage-art-sun' pen={1.6} />
        <Doodle name='sparkles' className='cpage-art cpage-art-sparkles' pen={1.6} />
      </span>
    );
  }
  if (design === 'night') {
    return (
      <span className='cpage-art-layer' aria-hidden='true'>
        <Doodle name='sparkles' className='cpage-art cpage-art-sparkles' pen={1.6} />
        <Doodle name='star' className='cpage-art cpage-art-star' />
        <Doodle name='butterfly' className='cpage-art cpage-art-butterfly' pen={1.4} />
      </span>
    );
  }
  return (
    <span className='cpage-art-layer' aria-hidden='true'>
      <Doodle name='compass' className='cpage-art cpage-art-compass' pen={1.2} />
      <Doodle name='plane' className='cpage-art cpage-art-plane' pen={1.4} />
    </span>
  );
}

export default CountryPageDesign;
