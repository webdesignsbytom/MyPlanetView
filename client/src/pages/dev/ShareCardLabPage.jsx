import React, { useEffect, useState } from 'react';
// Constants
import { DEV_SHARE_CARD_LAB_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { DESIGNS, EXTRA_KINDS, MAP_STYLES, drawDesignCard, drawMapStyle } from '@/utils/designLab/shareCardDesigns';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';

// The trip cards' two samples: a short saved name and a long one
const TRIP_SAMPLES = [
  { id: 'trip', name: 'short name' },
  { id: 'tripLong', name: 'long name' },
];

// The first year covers (the four site tickets) were deleted 22 Dec 2026 at the user's word: the
// year cover's layouts are its own section below
const KINDS = [
  { id: 'medal', name: 'Medal card' },
  { id: 'map', name: 'Map card' },
];

// The buttons at the top, one for each section, in the page's order
const SECTIONS = [
  { id: 'map-designs', name: 'Map designs' },
  { id: 'medal', name: 'Medal card' },
  { id: 'map', name: 'Map card' },
  { id: 'map-open', name: 'Map card · new' },
  { id: 'year-layouts', name: 'Year cover' },
  { id: 'trip', name: 'Trip card' },
  ...EXTRA_KINDS.map((kind) => ({ id: `extra-${kind.id}`, name: kind.short })),
];

const goToSection = (id) => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });

function CardPicture({ design, kind, format }) {
  const [src, setSrc] = useState('');
  useEffect(() => {
    let url = '';
    let live = true;
    drawDesignCard({ design, kind, format }).then((blob) => {
      if (!live) return;
      url = URL.createObjectURL(blob);
      setSrc(url);
    });
    return () => {
      live = false;
      if (url) URL.revokeObjectURL(url);
    };
  }, [design, kind, format]);
  return src ? (
    <img src={src} alt='' className='w-full rounded-lg border border-current/20' />
  ) : (
    <div className={`w-full rounded-lg border border-current/20 ${format === 'story' ? 'aspect-[9/16]' : 'aspect-[4/5]'}`} />
  );
}

function MapPicture({ styleId }) {
  const [src, setSrc] = useState('');
  useEffect(() => {
    let url = '';
    let live = true;
    drawMapStyle(styleId).then((blob) => {
      if (!live) return;
      url = URL.createObjectURL(blob);
      setSrc(url);
    });
    return () => {
      live = false;
      if (url) URL.revokeObjectURL(url);
    };
  }, [styleId]);
  return src ? <img src={src} alt='' className='w-full rounded-lg border border-current/20' /> : <div className='aspect-[1000/470] w-full rounded-lg border border-current/20' />;
}

/**
 * Dev server only (22 Dec 2026, the user's wish): new looks for the medal, share and social images,
 * designs side by side for each kind of card, as a post or a story, the other share cards beside
 * the site's own drawing of them, and buttons at the top to go to each section. Drawn by
 * utils/designLab/shareCardDesigns.js. The design lab's rule: no tests.
 */
function ShareCardLabPage() {
  const pageHelmet = helmetData[DEV_SHARE_CARD_LAB_PAGE_URL];
  const [format, setFormat] = useState('post');
  return (
    <>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_SHARE_CARD_LAB_PAGE_URL} />
      <main id='main-content' tabIndex={-1} className='grid gap-10 p-6'>
        <h1 className='font-atlas text-3xl'>Share card lab</h1>
        <nav aria-label='Sections' className='atlas-paperwork grid grid-cols-[repeat(auto-fill,minmax(13rem,1fr))] gap-2'>
          {SECTIONS.map((section) => (
            <button key={section.id} type='button' className='btn-paper [--btn-size:1rem]' onClick={() => goToSection(section.id)}>
              {section.name}
            </button>
          ))}
        </nav>
        <div className='atlas-paperwork flex gap-3'>
          {['post', 'story'].map((id) => (
            <button key={id} type='button' aria-pressed={format === id} className={`${format === id ? 'btn-poster' : 'btn-paper'} [--btn-size:1rem]`} onClick={() => setFormat(id)}>
              {id === 'post' ? 'Post (4:5)' : 'Story (9:16)'}
            </button>
          ))}
        </div>
        <section id='map-designs' className='grid scroll-mt-4 gap-4'>
          <h2 className='font-atlas text-2xl'>Map designs</h2>
          <div className='grid grid-cols-2 gap-6 xl:grid-cols-3'>
            {MAP_STYLES.map((style) => (
              <figure key={style.id} className='grid content-start gap-2'>
                <MapPicture styleId={style.id} />
                <figcaption>
                  <strong>Map · {style.name}</strong>
                  <br />
                  <span className='text-sm opacity-80'>{style.note}</span>
                </figcaption>
              </figure>
            ))}
          </div>
        </section>
        {KINDS.map((kind) => (
          <React.Fragment key={kind.id}>
            <section id={kind.id} className='grid scroll-mt-4 gap-4'>
              <h2 className='font-atlas text-2xl'>{kind.name}</h2>
              <div className='grid grid-cols-2 gap-6 xl:grid-cols-4'>
                {DESIGNS.filter((design) => !design.section && (!design.kinds || design.kinds.includes(kind.id))).map((design) => (
                  <figure key={design.id} className='grid content-start gap-2'>
                    <CardPicture design={design.id} kind={kind.id} format={format} />
                    <figcaption>
                      <strong>{kind.name} · {design.name}</strong>
                      <br />
                      <span className='text-sm opacity-80'>{design.note}</span>
                    </figcaption>
                  </figure>
                ))}
              </div>
            </section>
            {kind.id === 'map' ? (
              <section id='map-open' className='grid scroll-mt-4 gap-4'>
                <h2 className='font-atlas text-2xl'>Map card · bigger map, new sea, site colours, pins</h2>
                <div className='grid grid-cols-2 gap-6 xl:grid-cols-4'>
                  {DESIGNS.filter((design) => design.section === 'mapOpen').map((design) => (
                    <figure key={design.id} className='grid content-start gap-2'>
                      <CardPicture design={design.id} kind='map' format={format} />
                      <figcaption>
                        <strong>Map card · {design.name}</strong>
                        <br />
                        <span className='text-sm opacity-80'>{design.note}</span>
                      </figcaption>
                    </figure>
                  ))}
                </div>
              </section>
            ) : null}
          </React.Fragment>
        ))}
        <section id='year-layouts' className='grid scroll-mt-4 gap-4'>
          <h2 className='font-atlas text-2xl'>Year cover</h2>
          <div className='grid grid-cols-2 gap-6 xl:grid-cols-4'>
            {DESIGNS.filter((design) => design.section === 'yearLayouts').map((design) => (
              <figure key={design.id} className='grid content-start gap-2'>
                <CardPicture design={design.id} kind='yearTrips' format={format} />
                <figcaption>
                  <strong>Year cover · {design.name}</strong>
                  <br />
                  <span className='text-sm opacity-80'>{design.note}</span>
                </figcaption>
              </figure>
            ))}
          </div>
        </section>
        <section id='trip' className='grid scroll-mt-4 gap-4'>
          <h2 className='font-atlas text-2xl'>Trip card · journey layouts</h2>
          <div className='grid grid-cols-2 gap-6 xl:grid-cols-4'>
            {DESIGNS.filter((design) => design.section === 'tripJourney').flatMap((design) =>
              TRIP_SAMPLES.map((sample) => (
                <figure key={`${design.id}-${sample.id}`} className='grid content-start gap-2'>
                  <CardPicture design={design.id} kind={sample.id} format={format} />
                  <figcaption>
                    <strong>
                      Trip card · {design.name} · {sample.name}
                    </strong>
                    <br />
                    <span className='text-sm opacity-80'>{design.note}</span>
                  </figcaption>
                </figure>
              )),
            )}
          </div>
        </section>
        {EXTRA_KINDS.map((kind) => (
          <section key={kind.id} id={`extra-${kind.id}`} className='grid scroll-mt-4 gap-4'>
            <h2 className='font-atlas text-2xl'>{kind.name}</h2>
            <div className='grid grid-cols-2 gap-6 xl:grid-cols-4'>
              {DESIGNS.filter((design) => design.section === 'extra' && (!design.kinds || design.kinds.includes(kind.id))).map((design) => (
                <figure key={design.id} className='grid content-start gap-2'>
                  <CardPicture design={design.id} kind={kind.id} format={format} />
                  <figcaption>
                    <strong>
                      {kind.name} · {design.name}
                    </strong>
                    <br />
                    <span className='text-sm opacity-80'>{design.note}</span>
                  </figcaption>
                </figure>
              ))}
            </div>
          </section>
        ))}
      </main>
    </>
  );
}

export default ShareCardLabPage;
