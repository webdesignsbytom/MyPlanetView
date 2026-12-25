import React from 'react';
// Components
import Doodle from './art/Doodle';
import PostageStamp from './art/PostageStamp';
import Postmark from './art/Postmark';
// Utils
import { countryName } from '@/utils/map/countries';
import { modelForLandmark } from '@/utils/map/celebrationModels';
import { modelPictures } from '@/utils/scrapbook/modelPictures';
import { sceneForPlace } from '@/utils/scrapbook/stampScenes';
import { stampDate } from '@/utils/passport/passportBook';

// The models stuck on the cover: the first sights seen with one
const COVER_MODELS = 3;

/**
 * The scrapbook page's top, as a scrapbook album's cover (15 Dec 2026, the user's photo of one: a
 * cloth spine, roses, postcards, stamps and a postmark, "Travel memories"): the page's h1
 * ("Scrapbook", `headingId`), `subtitle`, and `children` (the count and the links) on the left,
 * and on the right the little models of the first sights seen (`seen`, in the page's order;
 * `landmarkById` the landmarks reply by id) stuck on as stickers, with the first one's country's
 * stamp and postmark. The art is decorative. `titleAs` the heading it is ("h1"; the scrapbook lab's
 * "h3", under its own h1). `design` the book's (utils/scrapbook/scrapbookDesigns.js; 24 Dec 2026,
 * the user's wish: "4 cover designs and 4 page designs"): the rose collage's vintage card and
 * roses, the kraft journal's brown board, the black album's, or the ivory keepsake's linen with a
 * navy spine; the controls on it (the map picker) take its look too (styles/scrapbook.css
 * [data-scrap-design]).
 */
function ScrapbookCover({ headingId, subtitle, seen = [], landmarkById, children, titleAs = 'h1', design = 'collage' }) {
  const models = [];
  for (const sight of seen) {
    const model = modelForLandmark(landmarkById?.get(sight.landmarkId) || null);
    if (model && !models.some((m) => m.model.id === model.id)) models.push({ model, sight });
    if (models.length === COVER_MODELS) break;
  }
  const first = seen[0] || null;

  return (
    <header className='scrap-cover poster-look' data-scrapbook-cover='' data-design={design} data-scrap-design={design}>
      <span className='scrap-cover-spine' aria-hidden='true'>
        <span>My Planet View</span>
      </span>
      <div className='scrap-cover-face'>
        <span className='scrap-collage' aria-hidden='true'>
          <span className='scrap-collage-script'>{seen.length ? seen.map((sight) => sight.name).join(' · ') : 'Travel memories'}</span>
          <CoverArt design={design} />
        </span>

        <div className='scrap-cover-words'>
          <p className='scrap-cover-ribbon' aria-hidden='true'>
            <span className='scrap-cover-ribbon-tail' data-end='start' />
            <span className='scrap-cover-ribbon-tail' data-end='end' />
            <span className='scrap-cover-ribbon-band'>Travel memories</span>
          </p>
          {React.createElement(titleAs, { id: headingId, className: 'scrap-cover-title' }, 'Scrapbook')}
          {subtitle ? <p className='scrap-cover-subtitle'>{subtitle}</p> : null}
          {children}
        </div>

        <div className='scrap-cover-art' aria-hidden='true'>
          {first ? (
            <span className='scrap-cover-stamps'>
              {/* A decorative stamp, its scene and shade picked for the country (25 Dec 2026, the user:
                  "replace any stamps on the site with these") */}
              <PostageStamp code={first.countryCode} doodle={sceneForPlace(first.countryCode)} place={countryName(first.countryCode)} className='scrap-cover-postage' />
              <Postmark place={countryName(first.countryCode)} day={stampDate(first.stampedOn)} className='scrap-cover-postmark' />
            </span>
          ) : null}
          <span className='scrap-cover-models' data-cover-models={models.length}>
            {models.map(({ model }, i) => (
              <img
                key={model.id}
                src={modelPictures(model)[i === 0 ? 320 : 160]}
                alt=''
                width={Math.round((i === 0 ? 320 : 160) * model.aspect)}
                height={i === 0 ? 320 : 160}
                decoding='async'
                draggable='false'
                className='scrap-model scrap-cover-model'
                data-cover-model={i}
              />
            ))}
          </span>
          <span className='scrap-cover-labels'>
            <span>Journey</span>
            <span>Photographs</span>
          </span>
        </div>
      </div>
    </header>
  );
}

// Each book's drawings on its cover: roses and a compass, a plane and the sun, stars and a
// butterfly, a compass and a camera
function CoverArt({ design }) {
  if (design === 'journal') {
    return (
      <>
        <Doodle name='plane' className='scrap-cover-doodle scrap-cover-doodle-top' pen={1.6} />
        <Doodle name='sun' className='scrap-cover-doodle scrap-cover-doodle-bottom' pen={1.6} />
      </>
    );
  }
  if (design === 'night') {
    return (
      <>
        <Doodle name='sparkles' className='scrap-cover-doodle scrap-cover-doodle-top' pen={1.6} />
        <Doodle name='butterfly' className='scrap-cover-doodle scrap-cover-doodle-bottom' pen={1.4} />
      </>
    );
  }
  if (design === 'keepsake') {
    return (
      <>
        <Doodle name='compass' className='scrap-cover-compass' pen={1.2} />
        <Doodle name='camera' className='scrap-cover-doodle scrap-cover-doodle-bottom' pen={1.4} />
      </>
    );
  }
  return (
    <>
      <Doodle name='rose' className='scrap-collage-rose scrap-cover-rose-top' />
      <Doodle name='rose' className='scrap-collage-rose scrap-cover-rose-bottom' />
      <Doodle name='compass' className='scrap-cover-compass' pen={1.4} />
    </>
  );
}

export default ScrapbookCover;
