import React, { memo, useId } from 'react';
// Hooks
import useNearScreen from '@/hooks/useNearScreen';
// Components
import LandmarkStamp from '@/components/passport/LandmarkStamp';
import BinderRings from './art/BinderRings';
import Doodle from './art/Doodle';
import PageFluff from './art/PageFluff';
import PostageStamp from './art/PostageStamp';
import MapScrap from './art/MapScrap';
import Postmark from './art/Postmark';
import Tape from './art/Tape';
import ScrapbookPrints from './ScrapbookPrints';
// Utils
import { posterUrl, postersFor } from '@/utils/map/posterData';
import { formatDay } from '@/utils/functions/dates';
import { stampDate } from '@/utils/passport/passportBook';
import { artTilt } from '@/utils/scrapbook/scrapbook';
import { seenWhen, SCRAPBOOK_PRINTS } from '@/utils/scrapbook/sights';
import { sceneForPlace } from '@/utils/scrapbook/stampScenes';

// The passport stamps stuck on a page
const STAMPS = 4;

const tilt = (id, key, most) => ({ '--turn': `${artTilt(id, key, most).toFixed(2)}deg` });

/**
 * A country's own page of the scrapbook (24 Dec 2026, the user's wishes: "we have page for each
 * country", "when we create a page we add images, stamps, the poster, notes, dates", "the pages can
 * be bigger then the cover"), as a big landscape album page in one of the scrapbook's designs
 * (`design`, utils/scrapbook/scrapbookDesigns.js; styles/scrapbook-country.css): the country's name
 * and when it was first visited, its travel poster big enough to see (the user: "the poster
 * should be somewhere on the scrapbook page so you can see it"), the map's photos of it (fetched
 * once the page nears the screen; ScrapbookPrints), the notes (`note`; while there are none, the
 * landmarks seen there, as a postcard's lines), its passport stamps with a drawn postage stamp
 * (its scene picked for the country, utils/scrapbook/stampScenes.js sceneForPlace) and a
 * postmark, and a scrap of the map. `page` is the scrapbook's page for the country
 * (utils/scrapbook/countryPages.js scrapbookPages). `blank` draws the design with the pictures and
 * names left out, as a new country's page starts (the scrapbook lab's). `flip` lays it out the
 * other way round (scrapbookDesigns.js pageArrangements). `titleAs` the name's heading ("h3"; the
 * lab's "h4"). `examplePhotos` stick in ready-made pictures instead of the map's (the book
 * picker's made-up pages; ScrapbookPrints `examples`).
 */
function ScrapbookCountryPage({ design, page, mapId, note = '', blank = false, flip = false, titleAs = 'h3', examplePhotos = null }) {
  const titleId = useId();
  const [ref, near] = useNearScreen();
  const code = page.countryCode;
  const place = page.name;
  const poster = postersFor(code)[0] || null;
  const sights = page.sights || [];
  const stamps = sights.slice(0, STAMPS);
  const id = `${design.id}:${code}`;
  const [tapeA, tapeB] = design.tapes;
  const since = formatDay(page.enteredOn ? String(page.enteredOn).slice(0, 10) : '');
  const dates = [
    ['First visit', since || 'No date yet'],
    ['Landmarks seen', String(sights.length)],
  ];

  return (
    <article
      ref={ref}
      aria-labelledby={titleId}
      className='scrap-page cpage poster-look'
      data-paper={design.paper}
      data-design={design.id}
      data-blank={blank ? '' : undefined}
      data-flip={flip ? '' : undefined}
      data-country-page={code}
    >
      <BinderRings />
      <PageFluff id={id} paper={design.paper} skip={DESIGN_ART[design.id]} />
      <DesignArt design={design.id} words={blank ? '' : sights.map((sight) => sight.name).join(' · ') || place} />

      <div className='cpage-grid'>
        <header className='cpage-title-area'>
          {design.ribbon ? (
            <p className='cpage-ribbon' aria-hidden='true'>
              {design.ribbon}
            </p>
          ) : null}
          {React.createElement(
            titleAs,
            { id: titleId, className: 'cpage-title' },
            blank ? (
              <>
                <span className='sr-only'>A blank page</span>
                <span className='cpage-blank-line' aria-hidden='true' />
              </>
            ) : (
              place
            ),
          )}
          {design.id === 'journal' || design.id === 'night' ? <Doodle name='swoosh' className='cpage-swoosh' pen={2.2} /> : null}
          <dl className='cpage-dates' style={tilt(id, 'dates', design.id === 'journal' ? 2 : 0)} data-country-page-dates=''>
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
                  <img
                    src={posterUrl(poster.name, 'webp')}
                    alt={`${place}’s travel poster`}
                    loading='lazy'
                    decoding='async'
                    draggable='false'
                    data-country-page-poster={poster.name}
                  />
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
          {blank ? (
            <BlankPrints look={design.look} />
          ) : (
            <ScrapbookPrints
              mapId={mapId}
              sight={{ id: page.id, name: place }}
              country={code}
              near={near}
              look={design.look}
              tapes={design.tapes}
              examples={examplePhotos}
            />
          )}
        </div>

        <div className='cpage-notes-area'>
          <section className='cpage-notes' aria-label={`Notes on ${blank ? 'this page' : place}`} style={tilt(id, 'notes', 1.5)}>
            {design.id === 'night' ? null : <Tape {...tapeB} className='cpage-notes-tape' />}
            <p className='cpage-notes-heading'>{design.notesHeading}</p>
            {blank ? (
              <p className='cpage-notes-text' />
            ) : note ? (
              <p className='cpage-notes-text' data-country-page-note=''>
                {note}
              </p>
            ) : sights.length ? (
              <ul className='cpage-notes-text' data-country-page-sights=''>
                {sights.map((sight) => {
                  const when = seenWhen(sight);
                  return (
                    <li key={sight.landmarkId}>
                      {sight.name}
                      {when ? `, ${when.day}` : ''}
                    </li>
                  );
                })}
              </ul>
            ) : (
              <p className='cpage-notes-text'>No landmarks seen here yet.</p>
            )}
          </section>
        </div>

        <div className='cpage-stamps-area' aria-hidden='true'>
          <PostageStamp doodle={sceneForPlace(code, design.postage)} place={blank ? '' : place} className='cpage-postage' style={tilt(id, 'postage', 6)} />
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
          {blank ? (
            <span className='cpage-map-blank' style={tilt(id, 'map', 4)} />
          ) : (
            <MapScrap code={code} near={near} className='cpage-map' style={tilt(id, 'map', 4)} />
          )}
          <Tape {...tapeA} className='cpage-map-tape' />
        </div>
      </div>
    </article>
  );
}

// A blank page's empty frames, held as its design holds photos
function BlankPrints({ look }) {
  return (
    <ul className='scrap-print-list' aria-hidden='true'>
      {Array.from({ length: SCRAPBOOK_PRINTS }, (_, i) => (
        <li key={i} className='grid'>
          <span className='scrap-print' data-look={look}>
            {look === 'corners' ? <PhotoCorners /> : null}
            <span className='scrap-print-picture' />
            {look === 'kraft' ? <span className='scrap-print-caption' /> : null}
          </span>
        </li>
      ))}
    </ul>
  );
}

// What holds the poster on: two strips of tape, a bulldog clip, or photo corners (white on the
// black album, black on ivory)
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

// The poster's (or a print's) four photo corners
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

// What each design has drawn round its page already (DesignArt), left out of its fluff
const DESIGN_ART = Object.freeze({
  collage: ['rose', 'compass'],
  journal: ['plane', 'sun', 'sparkles', 'swoosh', 'clip'],
  night: ['sparkles', 'star', 'butterfly', 'swoosh'],
  keepsake: ['compass', 'camera', 'mountains'],
});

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
  if (design === 'keepsake') {
    return (
      <span className='cpage-art-layer' aria-hidden='true'>
        <Doodle name='compass' className='cpage-art cpage-art-compass' pen={1.2} />
        <Doodle name='camera' className='cpage-art cpage-art-camera' pen={1.4} />
      </span>
    );
  }
  return (
    <span className='cpage-art-layer' aria-hidden='true'>
      <Doodle name='sparkles' className='cpage-art cpage-art-sparkles' pen={1.6} />
      <Doodle name='star' className='cpage-art cpage-art-star' />
      <Doodle name='butterfly' className='cpage-art cpage-art-butterfly' pen={1.4} />
    </span>
  );
}

export default memo(ScrapbookCountryPage);
