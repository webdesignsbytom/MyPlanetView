import React, { memo, useId } from 'react';
// Hooks
import useModelFacts from '@/hooks/useModelFacts';
import useNearScreen from '@/hooks/useNearScreen';
// Components
import LandmarkStamp from '@/components/passport/LandmarkStamp';
import LandmarkPhotoPrint from '@/components/map/celebration/LandmarkPhotoPrint';
import BinderRings from './art/BinderRings';
import Doodle from './art/Doodle';
import PageFluff from './art/PageFluff';
import MapScrap from './art/MapScrap';
import PostageStamp from './art/PostageStamp';
import Postmark from './art/Postmark';
import Tape from './art/Tape';
import ScrapbookPrints from './ScrapbookPrints';
// Utils
import { countryName } from '@/utils/map/countries';
import { modelForLandmark } from '@/utils/map/celebrationModels';
import { modelPictures } from '@/utils/scrapbook/modelPictures';
import { articleUrl, modelFactRows } from '@/utils/map/landmarkModelInfo';
import { stampDate } from '@/utils/passport/passportBook';
import { artTilt, scrapArt } from '@/utils/scrapbook/scrapbook';
import { momentNoteWords, seenWhen } from '@/utils/scrapbook/sights';
import { sceneForPlace } from '@/utils/scrapbook/stampScenes';
import NewTabHint from '@/components/common/NewTabHint';

const tilt = (id, key, most) => ({ '--turn': `${artTilt(id, key, most).toFixed(2)}deg` });

/**
 * One sight seen, as a scrapbook page on fine card in a ring binder (15 Dec 2026, the user's
 * wishes: "The model as the main image. Some information about it. Then your photos", then
 * "fine quality card pages ... more personal and designed a bit more fun. with some random art
 * work, stuck in images, well laid out infomation areas", with six photos of real scrapbooks).
 * `paper` is the card (utils/scrapbook/scrapbook.js SCRAPBOOK_PAPERS): kraft, with the model as a
 * die-cut sticker, a ticket for when and where, a note card clipped on and polaroids taped
 * under; black card written on in white pen; ivory with the model mounted on patterned papers
 * in photo corners, a luggage tag and the photos in corners; or a vintage postcard collage with
 * roses, the words on a postcard's back and when and where on its address lines. `flip` mirrors
 * the layout. Every card
 * has the same parts in the same order for screen readers: the name, when and where, the model
 * (its Commons photo, credited, while it has none), what its model's card says (Wikipedia's
 * words and its facts), the moments there, the map's photos of it (ScrapbookPrints, fetched as the
 * page nears the screen) and its passport stamp; the doodles, stickers, tape, the map scrap and
 * the postage stamp are drawn round them, the same each visit (scrapArt). `sight` is the
 * passport's stamp with its page's place (utils/scrapbook/sights.js seenSights); `landmark` the
 * landmarks reply's row, once loaded. `examplePhotos` stick in ready-made pictures instead of the
 * map's (the scrapbook lab's made-up pages; ScrapbookPrints `examples`).
 */
function ScrapbookEntry({ sight, landmark, paper = 'kraft', flip = false, mapId, examplePhotos = null }) {
  const titleId = useId();
  const [ref, near] = useNearScreen();
  const id = sight.landmarkId;
  const art = scrapArt(id, paper);
  const model = modelForLandmark(landmark);
  // Its model's country's words only (utils/map/factChunks.js)
  const factsData = useModelFacts(model);
  const facts = model ? factsData?.MODEL_FACTS?.[model.id] || null : null;
  const textLicence = factsData?.TEXT_LICENCE;
  const place = countryName(sight.countryCode);
  const rows = modelFactRows({
    model,
    facts,
    countryName: place,
    landmark: landmark || { name: sight.name, isUnesco: sight.isUnesco },
  });
  const where = rows.find(([label]) => label === 'Where')?.[1] || place;
  const factRows = rows.filter(([label]) => label !== 'Where');
  // The article its words come from, linked in their credit (the licence asks for it); no "Read more
  // on Wikipedia" on a page (25 Dec 2026, the user: "remove read more on wikipedia from anything on
  // the pages")
  const article = facts ? articleUrl(facts.article) : null;
  const when = seenWhen(sight);
  const moments = sight.moments || [];
  const latitude = landmark?.latitude ?? model?.latitude;
  const longitude = landmark?.longitude ?? model?.longitude;
  const postcard = paper === 'postcard';
  const chalk = paper === 'chalk';

  // When and where it was seen
  const seenList = (
    <dl className='scrap-seen-list' data-sight-seen=''>
      <div>
        <dt>Where</dt>
        <dd>{where}</dd>
      </div>
      {when ? (
        <div>
          <dt>{when.label}</dt>
          <dd>{when.day}</dd>
        </div>
      ) : null}
      {sight.photoCount ? (
        <div>
          <dt>Photos</dt>
          <dd>{sight.photoCount}</dd>
        </div>
      ) : null}
    </dl>
  );
  // A decorative stamp, its scene and shade picked for the country (25 Dec 2026, the user:
  // "replace any stamps on the site with these")
  const postage = <PostageStamp code={sight.countryCode} doodle={sceneForPlace(sight.countryCode)} place={place} className='scrap-keep-postage' style={tilt(id, 'postage', 6)} />;
  const postmark = <Postmark place={place} day={stampDate(sight.stampedOn)} className='scrap-keep-postmark' />;

  return (
    <article
      ref={ref}
      aria-labelledby={titleId}
      className='scrap-page poster-look'
      data-paper={paper}
      data-flip={flip ? '' : undefined}
      data-sight-entry={id}
      data-sight-paper={paper}
    >
      <BinderRings />
      <PageFluff id={id} paper={paper} skip={[art.corner, art.model, art.sticker]} />
      {postcard ? <PostcardCollage text={facts?.text || sight.name} /> : <Doodle name={art.corner} className='scrap-corner-doodle' pen={chalk ? 1.6 : 1.5} />}

      <div className='scrap-grid'>
        <header className='scrap-title-area'>
          <h3 id={titleId} className='scrap-title'>
            {sight.name}
          </h3>
          {paper === 'kraft' || chalk ? <Doodle name='swoosh' className='scrap-swoosh' pen={2.2} /> : null}
        </header>

        {/* When and where: a ticket, written in white pen or on a luggage tag (the postcard's on its
            address lines) */}
        {postcard ? null : (
          <div className='scrap-seen-area'>
            <div className='scrap-seen' style={tilt(id, 'seen', paper === 'corners' ? 4 : 2)}>
              {paper === 'corners' ? <TagString /> : null}
              {seenList}
            </div>
            <Stickers kind={art.sticker} dots={art.dots} />
          </div>
        )}

        <div className='scrap-model-area' data-sight-picture={model ? 'model' : 'photo'}>
          {paper === 'corners' ? (
            <span className='scrap-mount' aria-hidden='true' style={tilt(id, 'mount', 3)}>
              <span className='scrap-mount-under' />
              <span className='scrap-mount-paper' data-pattern={art.tape.pattern} data-tone={art.tape.tone}>
                <span className='scrap-corners'>
                  <span data-corner='tl' />
                  <span data-corner='tr' />
                  <span data-corner='bl' />
                  <span data-corner='br' />
                </span>
              </span>
            </span>
          ) : null}
          {postcard ? <Doodle name='rose' className='scrap-model-rose' /> : null}
          <Doodle name={art.model} className='scrap-model-doodle' pen={1.6} />
          {model ? (
            <img
              src={modelPictures(model)[320]}
              alt=''
              width={Math.round(320 * model.aspect)}
              height={320}
              loading='lazy'
              decoding='async'
              draggable='false'
              className='scrap-model'
              data-sight-model={model.id}
            />
          ) : landmark ? (
            <span className='scrap-model-photo'>
              <LandmarkPhotoPrint slug={landmark.slug} pop={false} />
            </span>
          ) : (
            <span className='scrap-model-empty' />
          )}
        </div>

        {/* What its model's card says: a note card clipped on, a box drawn in pen, a typed card or a
            postcard's back (with its stamp and postmark) */}
        <div className='scrap-about-area'>
          <section className='scrap-about' aria-label={`About ${sight.name}`} style={tilt(id, 'about', 1.2)}>
            {paper === 'kraft' ? <Doodle name='clip' className='scrap-clip' /> : null}
            {paper === 'corners' ? <Tape {...art.tape2} className='scrap-about-tape' /> : null}
            <div className='scrap-about-words'>
              <p className='scrap-about-heading'>{postcard ? 'Wish you were here' : 'Good to know'}</p>
              {facts ? <p className='scrap-about-text'>{facts.text}</p> : null}
              {factRows.length ? (
                <dl className='scrap-facts'>
                  {factRows.map(([label, words]) => (
                    <div key={label}>
                      <dt>{label}</dt>
                      <dd>{words}</dd>
                    </div>
                  ))}
                </dl>
              ) : null}
              {facts && textLicence ? (
                <p className='scrap-credit'>
                  Text from Wikipedia’s article{' '}
                  <a href={article} target='_blank' rel='noopener noreferrer'>
                    {facts.article}
                    <NewTabHint />
                  </a>
                  ,{' '}
                  <a href={textLicence[1]} target='_blank' rel='noopener noreferrer'>
                    {textLicence[0]}
                    <NewTabHint />
                  </a>
                </p>
              ) : null}
            </div>
            {postcard ? (
              <span className='scrap-postcard-corner'>
                {postage}
                {postmark}
                <span className='scrap-address'>{seenList}</span>
              </span>
            ) : null}
          </section>
        </div>

        {/* Things stuck on: a scrap of the map with a pin where it stands, the place's stamp */}
        <div className='scrap-keep-area' aria-hidden='true'>
          <MapScrap
            code={sight.countryCode}
            latitude={latitude}
            longitude={longitude}
            near={near}
            className='scrap-keep-map'
            style={tilt(id, 'map', 5)}
          />
          <Tape {...art.tape} className='scrap-keep-tape' />
          {postcard ? null : (
            <>
              {postage}
              {postmark}
            </>
          )}
        </div>

        {moments.length ? (
          <div className='scrap-moments-area'>
            <div className='scrap-moments' data-sight-moments='' style={tilt(id, 'moments', 3)}>
              {paper === 'kraft' || postcard ? <Tape {...art.tape2} className='scrap-moments-tape' /> : null}
              <p className='scrap-moments-heading'>Moments here</p>
              <ul className='scrap-moments-list'>
                {moments.map((moment) => (
                  <li key={moment.id}>{momentNoteWords(moment)}</li>
                ))}
              </ul>
            </div>
          </div>
        ) : null}

        <div className='scrap-photos-area'>
          <ScrapbookPrints mapId={mapId} sight={sight} near={near} look={paper} tapes={[art.tape, art.tape2]} examples={examplePhotos} />
          <div className='scrap-stamp' data-sight-stamp=''>
            <LandmarkStamp stamp={sight} countryCode={sight.countryCode} />
          </div>
        </div>
      </div>
    </article>
  );
}

// The luggage tag's string, through its eyelet and off the tag
function TagString() {
  return (
    <svg viewBox='0 0 80 60' aria-hidden='true' focusable='false' className='scrap-tag-string'>
      <path d='M14 30 C30 8 52 40 78 6' fill='none' strokeWidth='2' strokeLinecap='round' />
      <path d='M14 30 C34 48 56 30 78 52' fill='none' strokeWidth='2' strokeLinecap='round' />
    </svg>
  );
}

// The stickers by the dates: three dot stickers, a gold star, hearts or a paper flower
function Stickers({ kind, dots }) {
  if (kind === 'dots') {
    return (
      <span className='scrap-stickers' data-stickers='dots' aria-hidden='true'>
        {dots.map((tone, i) => (
          <span key={i} className='scrap-dot' data-tone={tone} />
        ))}
      </span>
    );
  }
  return (
    <span className='scrap-stickers' data-stickers={kind} aria-hidden='true'>
      <Doodle name={kind} className='scrap-sticker' />
    </span>
  );
}

// The vintage card's collage behind everything: faded handwriting, a postmark, roses
function PostcardCollage({ text }) {
  return (
    <span className='scrap-collage' aria-hidden='true'>
      <span className='scrap-collage-script'>{text}</span>
      <Doodle name='rose' className='scrap-collage-rose scrap-collage-rose-top' />
      <Doodle name='rose' className='scrap-collage-rose scrap-collage-rose-bottom' />
    </span>
  );
}

export default memo(ScrapbookEntry);
