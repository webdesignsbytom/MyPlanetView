import React, { useEffect, useRef, useState } from 'react';
// Constants
import { DEV_PICTURE_LAB_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { PICTURE_SECTIONS } from '@/utils/designLab/pictureSamples';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';

const goToSection = (id) => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });

// One picture, drawn when it comes near the screen (the posters and videos are big to draw)
function Picture({ item }) {
  const [state, setState] = useState({ src: '', error: '' });
  const boxRef = useRef(null);
  useEffect(() => {
    let url = '';
    let live = true;
    const box = boxRef.current;
    const draw = () =>
      item
        .draw()
        .then((blob) => {
          if (!live) return;
          url = URL.createObjectURL(blob);
          setState({ src: url, error: '' });
        })
        .catch((err) => {
          if (live) setState({ src: '', error: err?.message || 'It couldn’t be drawn.' });
        });
    const observer = typeof IntersectionObserver === 'undefined' ? null : new IntersectionObserver((entries) => {
      if (!entries.some((entry) => entry.isIntersecting)) return;
      observer.disconnect();
      draw();
    }, { rootMargin: '600px' });
    if (observer && box) observer.observe(box);
    else draw();
    return () => {
      live = false;
      observer?.disconnect();
      if (url) URL.revokeObjectURL(url);
    };
  }, [item]);
  if (state.src) return <img src={state.src} alt='' className='w-full rounded-lg border border-current/20' />;
  return (
    <div ref={boxRef} className='grid w-full place-items-center rounded-lg border border-current/20 p-3 text-center text-sm' style={{ aspectRatio: item.ratio }}>
      {state.error ? <span className='text-status-critical'>{state.error}</span> : null}
    </div>
  );
}

/**
 * Dev server only (24 Dec 2026, the user's wish: "find all of those and create a new dev page with
 * them on"): every picture the site draws for people to keep or post that isn't a share card (the
 * map poster and wallpapers, postcards, the year's stories, the travel videos' frames, the compare
 * map), as the site draws it today, with buttons at the top to go to each section. Drawn by
 * utils/designLab/pictureSamples.js. The design lab's rule: no tests.
 */
function PictureLabPage() {
  const pageHelmet = helmetData[DEV_PICTURE_LAB_PAGE_URL];
  return (
    <>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_PICTURE_LAB_PAGE_URL} />
      <main id='main-content' tabIndex={-1} className='grid gap-10 p-6'>
        <h1 className='font-atlas text-3xl'>Picture lab</h1>
        <nav aria-label='Sections' className='atlas-paperwork grid grid-cols-[repeat(auto-fill,minmax(13rem,1fr))] gap-2'>
          {PICTURE_SECTIONS.map((section) => (
            <button key={section.id} type='button' className='btn-paper [--btn-size:1rem]' onClick={() => goToSection(section.id)}>
              {section.name}
            </button>
          ))}
        </nav>
        {PICTURE_SECTIONS.map((section) => (
          <section key={section.id} id={section.id} className='grid scroll-mt-4 gap-4'>
            <div className='grid gap-1'>
              <h2 className='font-atlas text-2xl'>{section.name}</h2>
              <p className='text-sm opacity-80'>{section.note}</p>
            </div>
            <div className={`grid gap-6 ${section.items.some((item) => item.ratio === '9/16' || item.ratio === '1290/2796') ? 'grid-cols-2 lg:grid-cols-3 xl:grid-cols-4' : 'grid-cols-1 lg:grid-cols-2 xl:grid-cols-3'}`}>
              {section.items.map((item) => (
                <figure key={item.id} className='grid content-start gap-2'>
                  <Picture item={item} />
                  <figcaption>
                    <strong>{item.name}</strong>
                    {item.note ? (
                      <>
                        <br />
                        <span className='text-sm opacity-80'>{item.note}</span>
                      </>
                    ) : null}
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

export default PictureLabPage;
