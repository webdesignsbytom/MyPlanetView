import React, { useState } from 'react';
// Constants
import { DEV_DESIGN_LAB_PAGE_URL, MAP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { ACTION_DESIGNS, ALBUM_DESIGNS } from '@/utils/designLab/buttonOptions';
import { LOADER_TYPES } from '@/utils/designLab/loaderOptions';
import { CARD_OPTIONS } from '@/components/bucketList/cardOptions/cardOptionList';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import SitePage from '@/components/site/SitePage';
import AlbumChoiceSample from '@/components/designLab/AlbumChoiceSample';
import TicketActionSample from '@/components/designLab/TicketActionSample';
import LoaderSample from '@/components/designLab/LoaderSample';
import CheckboxInput from '@/components/ui/CheckboxInput';

// The bucket list the numbers cards show: 8 things, 2 ticked off
const SAMPLE_PROGRESS = { items: 8, done: 2 };
const NOTHING = () => {};
// The first three sections keep the lab's first width; the numbers cards are as wide as on the
// bucket list's page, which is wider
const FIRST_WIDTH = 'w-full max-w-6xl';

/**
 * Dev server only (/dev/design-lab; 15 Dec 2026, the user's wish: "dont like these button
 * designs. make a new test page with a bunch of different options"; the button lab until 16 Dec
 * 2026, the user's wish: "change the name from button lab to design lab", its old address
 * /dev/button-lab still opening it): the country ticket's photos-by-trip buttons and its row of
 * buttons (Print or download, Make a slideshow, Send a postcard, Travel Desk), each drawn several
 * ways on the ticket's navy, numbered to be picked by number. "As wide as a phone" draws every
 * one at a phone's width. Nothing here is saved. Then "Loading" (16 Dec 2026, the user's wish):
 * every loading look the site has, each running on a loop, with where it's used
 * (utils/designLab/loaderOptions.js). Then the bucket list page's numbers card (16 Dec 2026, the
 * user's wish: "add all those design options to a new section"), each design
 * (components/bucketList/cardOptions/cardOptionList.js) on the page's cream with a sample list,
 * its buttons working as on the page; they follow the window's width, as their layout changes by
 * the screen's, so "As wide as a phone" leaves them be.
 */
function DesignLabPage() {
  const pageHelmet = helmetData[DEV_DESIGN_LAB_PAGE_URL];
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
    <SitePage layout='column' width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'design-lab-heading' }}>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_DESIGN_LAB_PAGE_URL} />
      <header className={`grid gap-3 ${FIRST_WIDTH}`}>
        <h1 id='design-lab-heading' className='font-atlas text-3xl text-atlas-title'>
          Design lab
        </h1>
        <p className='max-w-2xl text-sm'>
          Parts of the site, each drawn a few ways. Pick one of each by its number. The album choices can be pressed; the ticket’s other buttons do nothing here.
        </p>
        <div className='justify-self-start'>
          <CheckboxInput id='design-lab-phone' checked={phone} onChange={(e) => setPhone(e.target.checked)} label='As wide as a phone' />
        </div>
      </header>

      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-albums'>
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

      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-actions'>
        <h2 id='lab-actions' className='font-atlas text-2xl text-atlas-title'>
          The ticket’s buttons
        </h2>
        <ol className='grid gap-8 lg:grid-cols-2'>
          {ACTION_DESIGNS.map((design, i) => sample(i + 1, design, <TicketActionSample design={design.id} />))}
        </ol>
      </section>

      <section className={`grid gap-4 ${FIRST_WIDTH}`} aria-labelledby='lab-loaders'>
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

      <section className='grid gap-4' aria-labelledby='lab-cards'>
        <h2 id='lab-cards' className='font-atlas text-2xl text-atlas-title'>
          The bucket list’s numbers card
        </h2>
        <p className='max-w-2xl text-sm'>
          The card under the bucket list page’s hero, each on the page’s cream with a list of 8 things, 2 ticked off. Their buttons work as on the page. They follow the window’s width: make the window narrow to see them on a phone.
        </p>
        <ol className='grid gap-10'>
          {CARD_OPTIONS.map((option, i) => {
            const Card = option.Card;
            return (
              <li key={option.id} className='grid content-start gap-3' data-lab-card={option.id}>
                <h3 className='text-base font-semibold text-atlas-gold'>
                  {i + 1}. {option.name}
                </h3>
                <p className='text-sm text-atlas-muted'>{option.about}</p>
                {/* The bucket list page's own ground: its cream, in its look */}
                <div className='grid w-full rounded-xl bg-atlas-paper px-4 py-8 sm:px-8' data-bucket-look='paper' data-lab-card-ground=''>
                  <Card progress={SAMPLE_PROGRESS} yours ownMap mapHref={MAP_PAGE_URL} onAdd={NOTHING} onShowList={NOTHING} />
                </div>
              </li>
            );
          })}
        </ol>
      </section>
    </SitePage>
  );
}

export default DesignLabPage;
