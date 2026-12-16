import React, { useState } from 'react';
// Constants
import { DEV_BUTTON_LAB_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { ACTION_DESIGNS, ALBUM_DESIGNS } from '@/utils/buttonLab/buttonOptions';
import { LOADER_TYPES } from '@/utils/buttonLab/loaderOptions';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import SitePage from '@/components/site/SitePage';
import AlbumChoiceSample from '@/components/buttonLab/AlbumChoiceSample';
import TicketActionSample from '@/components/buttonLab/TicketActionSample';
import LoaderSample from '@/components/buttonLab/LoaderSample';
import CheckboxInput from '@/components/ui/CheckboxInput';

/**
 * Dev server only (/dev/button-lab; 15 Dec 2026, the user's wish: "dont like these button
 * designs. make a new test page with a bunch of different options"): the country ticket's
 * photos-by-trip buttons and its row of buttons (Print or download, Make a slideshow, Send a
 * postcard, Travel Desk), each drawn several ways on the ticket's navy, numbered to be picked
 * by number. "As wide as a phone" draws every one at a phone's width. Nothing here is saved.
 * Then "Loading" (16 Dec 2026, the user's wish): every loading look the site has, each running
 * on a loop, with where it's used (utils/buttonLab/loaderOptions.js).
 */
function ButtonLabPage() {
  const pageHelmet = helmetData[DEV_BUTTON_LAB_PAGE_URL];
  const [phone, setPhone] = useState(false);
  // Each album design keeps its own choice, so pressing one doesn't change the others
  const [chosen, setChosen] = useState({});
  const width = phone ? 'max-w-[21rem]' : 'max-w-[36rem]';

  const sample = (number, design, children) => (
    <li key={design.id} className='grid content-start gap-3' data-lab-design={design.id}>
      <h3 className='text-base font-semibold text-atlas-gold'>
        {number}. {design.name}
      </h3>
      <p className='text-sm text-atlas-muted'>{design.about}</p>
      {/* The ticket's own ground: its navy panel, at its content's width */}
      <div className={`atlas-card grid w-full p-5 ${width}`}>{children}</div>
    </li>
  );

  return (
    <SitePage layout='column' width='max-w-6xl' mainProps={{ 'aria-labelledby': 'button-lab-heading' }}>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_BUTTON_LAB_PAGE_URL} />
      <header className='grid gap-3'>
        <h1 id='button-lab-heading' className='font-atlas text-3xl text-atlas-title'>
          Button lab
        </h1>
        <p className='max-w-2xl text-sm'>
          The country ticket’s buttons, each drawn a few ways on the ticket’s navy. Pick one of each by its number. The album choices can be pressed; the other buttons do nothing here.
        </p>
        <div className='justify-self-start'>
          <CheckboxInput id='button-lab-phone' checked={phone} onChange={(e) => setPhone(e.target.checked)} label='As wide as a phone' />
        </div>
      </header>

      <section className='grid gap-4' aria-labelledby='lab-albums'>
        <h2 id='lab-albums' className='font-atlas text-2xl text-atlas-title'>
          Photos by trip
        </h2>
        <ol className='grid gap-8 lg:grid-cols-2'>
          {ALBUM_DESIGNS.map((design, i) =>
            sample(
              i + 1,
              design,
              <AlbumChoiceSample design={design.id} value={chosen[design.id] ?? 'all'} onChange={(key) => setChosen((prev) => ({ ...prev, [design.id]: key }))} />,
            ),
          )}
        </ol>
      </section>

      <section className='grid gap-4' aria-labelledby='lab-actions'>
        <h2 id='lab-actions' className='font-atlas text-2xl text-atlas-title'>
          The ticket’s buttons
        </h2>
        <ol className='grid gap-8 lg:grid-cols-2'>
          {ACTION_DESIGNS.map((design, i) => sample(i + 1, design, <TicketActionSample design={design.id} />))}
        </ol>
      </section>

      <section className='grid gap-4' aria-labelledby='lab-loaders'>
        <h2 id='lab-loaders' className='font-atlas text-2xl text-atlas-title'>
          Loading
        </h2>
        <p className='max-w-2xl text-sm'>Every way the site shows something loading, each running on a loop, with where it’s used.</p>
        <ol className='grid gap-8 lg:grid-cols-2'>
          {LOADER_TYPES.map((type, i) => (
            <li key={type.id} className={`grid content-start gap-3 ${type.wide ? 'lg:col-span-2' : ''}`} data-lab-loader={type.id}>
              <h3 className='text-base font-semibold text-atlas-gold'>
                {i + 1}. {type.name}
              </h3>
              <p className='text-sm text-atlas-muted'>{type.about}</p>
              <LoaderSample type={type.id} />
              <h4 className='text-sm font-semibold'>Where it’s used</h4>
              <ul className='grid list-disc gap-1 pl-5 text-sm' data-lab-used-on=''>
                {type.usedOn.map((place) => (
                  <li key={place}>{place}</li>
                ))}
              </ul>
            </li>
          ))}
        </ol>
      </section>
    </SitePage>
  );
}

export default ButtonLabPage;
