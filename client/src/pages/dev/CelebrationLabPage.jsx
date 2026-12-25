import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Constants
import { DEV_CELEBRATION_LAB_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { CELEBRATION_LAB_DESIGNS, CELEBRATION_LAB_PLACES } from '@/utils/celebrationLab/celebrationLabOptions';
import { PERIOD_OFF, PERIOD_ON } from '@/utils/layout/tabStyles';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import SitePage from '@/components/site/SitePage';
import Button from '@/components/common/Button';
import BackToTop from '@/components/designLab/BackToTop';
import { LabCelebrationFrame, LabCelebrationScreen } from '@/components/celebrationLab/LabCelebrations';

// One design: its name, what it does, its buttons, and its frame, which plays the first time it
// comes into view, and again on "Play again"
function LabDesign({ design, number, first, code, onFullScreen }) {
  const itemRef = useRef(null);
  const [run, setRun] = useState(0);
  useEffect(() => {
    const item = itemRef.current;
    if (!item) return undefined;
    const seen = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return;
        setRun((was) => was || 1);
        seen.disconnect();
      },
      { threshold: 0.35 }
    );
    seen.observe(item);
    return () => seen.disconnect();
  }, []);
  return (
    <li
      ref={itemRef}
      id={`celebration-${design.id}`}
      className={`grid scroll-mt-6 content-start gap-4 ${first ? '' : 'border-t-2 border-ground-gold pt-16 sm:pt-20'}`}
      data-celebration-lab-design={design.id}
    >
      <div className='grid gap-3 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-end'>
        <div className='grid gap-2'>
          <h2 className='text-2xl font-semibold text-ground-title'>
            {number ? `${number}. ` : ''}
            {design.name}
          </h2>
          <p className='max-w-3xl text-sm text-ground-muted'>{design.about}</p>
        </div>
        <div className='grid grid-flow-col justify-start gap-2'>
          <Button small onClick={() => setRun((was) => was + 1)}>
            Play again
          </Button>
          <Button small quiet onClick={onFullScreen}>
            Full screen
          </Button>
        </div>
      </div>
      <LabCelebrationFrame design={design.id} code={code} run={run} />
    </li>
  );
}

/**
 * Dev server only (/dev/celebration-lab; 24 Dec 2026, the user's wish: "a dev page made where we
 * try a few versions of improved celebration animation when you visit a country"): the screens the
 * map plays (since 25 Dec 2026 only those, renumbered 1 to 5)
 * (utils/celebrationLab/celebrationLabOptions.js, components/celebrationLab/LabCelebrations.jsx),
 * numbered to be picked by number, each in a frame over a dimmed map at the map's own sizes. One
 * country for them all, chosen at the top. No tests (the user's rule for the labs).
 */
function CelebrationLabPage() {
  const pageHelmet = helmetData[DEV_CELEBRATION_LAB_PAGE_URL];
  const [code, setCode] = useState(CELEBRATION_LAB_PLACES[0].code);
  const [screen, setScreen] = useState(null);
  return (
    <SitePage layout='column' width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'celebration-lab-heading' }}>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_CELEBRATION_LAB_PAGE_URL} />
      <header className='grid gap-3'>
        <h1 id='celebration-lab-heading' className='font-atlas text-3xl text-ground-title'>
          Celebration lab
        </h1>
        <p className='max-w-2xl text-sm'>
          The celebrations the map plays, as it plays them now: 1 a country marked visited, 2 a landmark stamped, 3 a One Shot ticked, 4 a bucket list item
          ticked off and 5 a country completed; 6 to 9 are new tries for 3’s opening, with no rings. Each is for the country chosen here and plays as it comes
          into view. “Play again” plays it again, and “Full screen” plays it over the page, as the map does. Pick one by its number.
        </p>
        <div className='grid gap-2 pt-2'>
          <p id='celebration-lab-country' className='text-sm font-semibold text-ground-title'>
            Country
          </p>
          <div role='group' aria-labelledby='celebration-lab-country' className='grid grid-cols-[repeat(auto-fill,minmax(8rem,1fr))] gap-2'>
            {CELEBRATION_LAB_PLACES.map((place) => (
              <button
                key={place.code}
                type='button'
                aria-pressed={code === place.code}
                onClick={() => setCode(place.code)}
                className={`${code === place.code ? PERIOD_ON : PERIOD_OFF} [--btn-size:1rem]`}
              >
                {place.label}
              </button>
            ))}
          </div>
        </div>
        <nav aria-label='Celebrations' className='pt-2'>
          <ul className='grid grid-cols-[repeat(auto-fill,minmax(12rem,1fr))] gap-2'>
            {CELEBRATION_LAB_DESIGNS.map((design) => (
              <li key={design.id} className='grid'>
                <Link to={`${DEV_CELEBRATION_LAB_PAGE_URL}#celebration-${design.id}`} className='btn-paper [--btn-size:1rem]'>
                  {design.number ? `${design.number}. ` : ''}
                  {design.name}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </header>
      <ol className='grid gap-y-16 pt-10 sm:gap-y-20'>
        {CELEBRATION_LAB_DESIGNS.map((design, index) => (
          <LabDesign key={design.id} design={design} number={design.number} first={index === 0} code={code} onFullScreen={() => setScreen(design.id)} />
        ))}
      </ol>
      {screen ? <LabCelebrationScreen key={`${screen}-${code}`} design={screen} code={code} onClose={() => setScreen(null)} /> : null}
      <BackToTop />
    </SitePage>
  );
}

export default CelebrationLabPage;
