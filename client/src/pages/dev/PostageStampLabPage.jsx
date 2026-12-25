import React, { useId } from 'react';
// Constants
import { DEV_POSTAGE_STAMP_LAB_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import AppPageShell from '@/components/common/AppPageShell';
import PostageStamp from '@/components/scrapbook/art/PostageStamp';
// Utils
import { PLAIN_COUNTRIES, SPECIAL_PLACES, UK_NATION_PLACES } from '@/utils/map/countries';
import { STAMP_TINTS, stampModelFor, stampTextureFor, stampTintFor } from '@/utils/scrapbook/stampModel';
import { SCENE_CAPTIONS, SCENE_NAMES, sceneLook } from '@/utils/scrapbook/stampScenes';
// Styles
import '@/styles/scrapbook.css';

// Every postage stamp the scrapbook sticks on (25 Dec 2026, the user's wish: "a new dev page with
// stamps one for every country and if we use any other add them as well"): every decorative
// stamp's scene, a country page's (art/PostageStamp.jsx `doodle`; the user: "we need ideas for
// more decorative stamps", then "do all 30", then "do all of them": 64, each in its own shape,
// value, overprint, cancelling or gold), each on one of the deep shades in turn; then the
// landmark pages' and the cover's, each place's own: its most famous landmark model on a deep
// shade picked for it (the user: "replace all the stamps with posters like that"), the mountains
// where it has none. Each with its texture (utils/scrapbook/stampModel.js stampTextureFor). The
// books' own section went (25 Dec 2026, the user: "get rid of this section since its a copy").
// The user's testing area: no tests (CLAUDE.md).

const SECTION_HEADING = 'ground-inset text-xl uppercase tracking-wide text-ground-title sm:text-2xl';
const STAMP_GRID = 'grid grid-cols-[repeat(auto-fill,minmax(7.5rem,1fr))] gap-x-4 gap-y-6';
// The stamps are drawn for the book's card, so they're shown on one, in its ink
const ON_PAPER = { background: 'var(--ivory)', color: 'var(--corner)' };

const PLACE_GROUPS = [
  { key: 'countries', title: 'Countries', places: PLAIN_COUNTRIES },
  { key: 'special', title: 'Special places', places: SPECIAL_PLACES },
  { key: 'nations', title: 'The UK’s nations (on a split map)', places: UK_NATION_PLACES },
];

function StampTile({ stamp, name, note }) {
  return (
    <li className='grid content-start justify-items-center gap-2 text-center'>
      {stamp}
      <span className='grid gap-0.5'>
        <span className='text-sm font-semibold'>{name}</span>
        <span className='text-xs opacity-75'>{note}</span>
      </span>
    </li>
  );
}

function PostageStampLabPage() {
  const pageHelmet = helmetData[DEV_POSTAGE_STAMP_LAB_PAGE_URL];
  const headingId = useId();
  const placesId = useId();
  const scenesId = useId();
  const places = PLACE_GROUPS.flatMap((group) => group.places);
  const withModel = places.filter((place) => stampModelFor(place.code)).length;

  return (
    <>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_POSTAGE_STAMP_LAB_PAGE_URL} />
      <AppPageShell width='max-w-7xl' mainProps={{ 'aria-labelledby': headingId, 'data-postage-stamp-lab': '' }}>
        <div className='grid gap-2'>
          <h1 id={headingId} className='ground-inset font-atlas text-3xl text-ground-title'>
            Postage stamps lab
          </h1>
          <p className='ground-inset max-w-3xl'>
            Every postage stamp the scrapbook sticks on: the decorative stamps on its country pages, and each place’s own on its landmark pages and the cover.
          </p>
        </div>

        <section aria-labelledby={scenesId} className='grid gap-4'>
          <h2 id={scenesId} className={SECTION_HEADING}>
            Decorative stamps: every scene ({SCENE_NAMES.length})
          </h2>
          <p className='ground-inset max-w-3xl'>Each printed in tones of its stamp’s shade; here the shades take turns.</p>
          <div data-scrap-design='keepsake' className='rounded-lg p-6' style={ON_PAPER} data-stamp-scenes=''>
            <ul className={STAMP_GRID}>
              {SCENE_NAMES.map((name, i) => {
                const tint = STAMP_TINTS[i % STAMP_TINTS.length];
                const look = sceneLook(name);
                const extras = [look.shape === 'upright' ? '' : look.shape, look.overprint ? `overprint ${look.overprint}` : '', look.cancelled ? 'cancelled' : '', look.gold ? 'gold' : '']
                  .filter(Boolean)
                  .join(', ');
                return (
                  <StampTile
                    key={name}
                    stamp={<PostageStamp doodle={name} className='w-[5.25rem]' style={{ '--stamp-field': `var(--${tint})` }} />}
                    name={SCENE_CAPTIONS[name]}
                    note={`${name} · ${tint} · ${stampTextureFor(name)}${extras ? ` · ${extras}` : ''}`}
                  />
                );
              })}
            </ul>
          </div>
        </section>

        <section aria-labelledby={placesId} className='grid gap-4'>
          <h2 id={placesId} className={SECTION_HEADING}>
            Landmark pages and the cover: each place’s own
          </h2>
          <p className='ground-inset max-w-3xl'>
            {withModel} of {places.length} places have their most famous landmark model on their stamp, each on a deep shade picked for it
            {withModel < places.length ? '; the rest have the mountains drawn on.' : '.'}
          </p>
          {PLACE_GROUPS.map((group) => (
            <div key={group.key} data-scrap-design='keepsake' className='grid gap-4 rounded-lg p-6' style={ON_PAPER}>
              <h3 className='font-atlas text-lg'>
                {group.title} ({group.places.length})
              </h3>
              <ul className={STAMP_GRID}>
                {group.places.map((place) => {
                  const model = stampModelFor(place.code);
                  return (
                    <StampTile
                      key={place.code}
                      stamp={<PostageStamp code={place.code} place={place.name} className='w-[5.25rem]' />}
                      name={`${place.name} (${place.code})`}
                      note={`${model ? model.name : 'No model: mountains'} · ${stampTintFor(place.code)} · ${stampTextureFor(place.code)}`}
                    />
                  );
                })}
              </ul>
            </div>
          ))}
        </section>
      </AppPageShell>
    </>
  );
}

export default PostageStampLabPage;
