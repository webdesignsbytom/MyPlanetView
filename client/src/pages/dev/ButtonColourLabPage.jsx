import React, { useCallback, useEffect, useState } from 'react';
// Constants
import { DEV_BUTTON_COLOUR_LAB_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { BUTTON_COLOUR_KEY, buttonColourOf, nextButtonColour } from '@/utils/buttonColourLab/buttonColours';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import SitePage from '@/components/site/SitePage';
import ColourSwitcher from '@/components/buttonColourLab/ColourSwitcher';
import ColourSwatches from '@/components/buttonColourLab/ColourSwatches';
import LabProfileCard from '@/components/buttonColourLab/LabProfileCard';
import LabBackToMap from '@/components/buttonColourLab/LabBackToMap';
import LabContactCard from '@/components/buttonColourLab/LabContactCard';
import LabMapSwitcher from '@/components/buttonColourLab/LabMapSwitcher';
import LabCountryTicket from '@/components/buttonColourLab/LabCountryTicket';
import LabBucketButtons from '@/components/buttonColourLab/LabBucketButtons';
// Styles
import '@/styles/buttonColourLab.css';

// The colour last shown in this browser (a dev page, drawn in the browser only)
function keptColour() {
  try {
    return buttonColourOf(window.localStorage.getItem(BUTTON_COLOUR_KEY)).id;
  } catch {
    return buttonColourOf(null).id;
  }
}

// A key typed into a field, or one that moves a dropdown's choice, isn't the page's
const typing = (target) => Boolean(target?.closest?.('input, textarea, select, [contenteditable="true"]'));

// One container, under a heading saying where it's from
function Sample({ id, title, from, className = '', children }) {
  return (
    <section aria-labelledby={id} className={`grid content-start gap-3 ${className}`}>
      <div className='grid gap-1'>
        <h2 id={id} className='font-atlas text-xl text-ground-title'>
          {title}
        </h2>
        <p className='text-sm text-ground-muted'>{from}</p>
      </div>
      {children}
    </section>
  );
}

/**
 * Dev server only (/dev/button-colours; 21 Dec 2026, the user's wish: "i hate this red burgandy
 * button. can you make a new dev page and add these containers and a style switiching button so
 * i can try out differnet colors and see what they look like. just copy and paste the originall
 * components i dont want to mess with their code at all. the add experience button from the
 * bucket list page is a hopefull contender. but i need to see options"). Copies of six containers
 * (components/buttonColourLab/: the account page's Profile, the banner back to the map, the
 * contact page's postcard, the map's "Your maps" and a country's ticket, the bucket list's
 * buttons), their main button recoloured by the option chosen (utils/buttonColourLab/
 * buttonColours.js, the colours in styles/buttonColourLab.css); the originals are untouched.
 * The switcher stays at the top of the screen: the dropdown, Previous and Next, and the arrow
 * keys; every colour side by side above the containers, each pressed to show it. The choice is
 * kept in this browser. The map's containers stay navy in dark mode, as on the map.
 */
function ButtonColourLabPage() {
  const pageHelmet = helmetData[DEV_BUTTON_COLOUR_LAB_PAGE_URL];
  const [colourId, setColourId] = useState(keptColour);
  const colour = buttonColourOf(colourId);

  // Kept in this browser whenever it changes
  useEffect(() => {
    try {
      window.localStorage.setItem(BUTTON_COLOUR_KEY, colourId);
    } catch {
      // Storage off: the choice lasts the visit
    }
  }, [colourId]);
  const choose = useCallback((id) => setColourId(id), []);
  // From the latest choice, so keys pressed quickly each move one on
  const step = useCallback((by) => setColourId((id) => nextButtonColour(id, by).id), []);

  // ← and → anywhere but a field or a dropdown
  useEffect(() => {
    const onKey = (e) => {
      if (e.altKey || e.ctrlKey || e.metaKey || typing(e.target)) return;
      if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
        e.preventDefault();
        step(e.key === 'ArrowLeft' ? -1 : 1);
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [step]);

  return (
    <SitePage layout='column' width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'button-colour-lab-heading' }}>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_BUTTON_COLOUR_LAB_PAGE_URL} />
      <header className='grid gap-3'>
        <h1 id='button-colour-lab-heading' className='font-atlas text-3xl text-ground-title'>
          Button colours
        </h1>
        <p className='max-w-3xl text-sm'>
          The site’s main button drawn in other colours, none with the ring inside its edge, on copies of six containers. Choose a colour in the bar, press Previous or Next, use the
          arrow keys, or press one of the samples below. “Add an experience” takes the colour too. Nothing here is saved to the site, and the buttons do nothing.
        </p>
      </header>

      <ColourSwitcher colour={colour} onChoose={choose} onStep={step} />

      <Sample id='lab-every-colour' title='Every colour side by side' from='Press one to show it on the containers below.'>
        <ColourSwatches chosen={colour.id} onChoose={choose} />
      </Sample>

      <div data-button-colour={colour.id} className='grid gap-10 pt-4'>
        <Sample id='lab-sample-bucket' title='Bucket list page: its buttons' from='Under the numbers on /bucket-list.' className='max-w-[80rem]'>
          <LabBucketButtons />
        </Sample>

        <Sample id='lab-sample-profile' title='Account page: Profile' from='The first card on /account.' className='max-w-[58rem]'>
          <LabProfileCard />
        </Sample>

        <div className='grid gap-10 xl:grid-cols-[minmax(0,48rem)_minmax(0,28.5rem)] xl:items-start'>
          <Sample id='lab-sample-contact' title='Contact page' from='The postcard on /contact.'>
            <LabContactCard />
          </Sample>
          <Sample id='lab-sample-switcher' title='Map: Your maps' from='The map page’s map switcher.'>
            <div data-keep-navy='' className='grid'>
              <LabMapSwitcher />
            </div>
          </Sample>
        </div>

        <Sample id='lab-sample-ticket' title='Map: a country’s ticket' from='A country opened on the map page (India, as a sample).'>
          <div data-keep-navy='' className='grid'>
            <LabCountryTicket />
          </div>
        </Sample>

        <Sample id='lab-sample-back-to-map' title='Every page’s banner back to the map' from='At the foot of About, the FAQ, the country guides and more.' className='max-w-[78rem]'>
          <LabBackToMap />
        </Sample>
      </div>
    </SitePage>
  );
}

export default ButtonColourLabPage;
