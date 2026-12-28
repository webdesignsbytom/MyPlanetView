import React, { useId } from 'react';
// Constants
import { DEV_HOUSE_CARD_LAB_PAGE_URL } from '@/utils/constants/routes';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useShopCatalogue from '@/hooks/useShopCatalogue';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import AppPageShell from '@/components/common/AppPageShell';
import HouseSlotCard from '@/components/plans/HouseSlotCard';
import HouseCardScene from '@/components/dev/HouseCardScenes';
// Utils
import { helmetData } from '@/utils/data/helmetData';
import { HOUSE_AUDIENCES, HOUSE_CARDS, houseCardHref, houseCardsByKind } from '@/utils/plans/houseCards';

// A founding offer with places left, so its card shows here
const FOUNDING = Object.freeze({ places: 250, left: 112, currency: 'GBP', prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } });

const AUDIENCE_TITLES = Object.freeze({
  owner: 'The map’s owner, on the free plan',
  member: 'Someone signed in, on another person’s map',
  visitor: 'Someone signed out, on a share link',
});

// The features drawn as scrapbook pages, each for a viewer who's shown it
const SCRAP_CARDS = Object.freeze([['passport', 'owner']]);

// The plans and deals drawn as share cards, each for a viewer who's shown it (the deals aren't an owner's)
const TICKET_CARDS = Object.freeze([
  ['business', 'owner'],
  ['firstClass', 'owner'],
  ['founding', 'owner'],
  ['yearly', 'member'],
  ['trial', 'visitor'],
  ['gift', 'owner'],
  ['passport', 'owner'],
]);

const SECTION_HEADING = 'ground-inset text-xl uppercase tracking-wide text-ground-title sm:text-2xl';

/** Every card an audience may be shown (the founding one and Business's both), as useGalleryOffers hands it out. */
function cardsFor(audience) {
  const keys = Object.values(houseCardsByKind({ audience, founding: FOUNDING })).flat();
  const all = keys.includes('founding') ? [...keys, 'business'] : keys;
  return all.map((house) => ({ house, founding: FOUNDING, audience, href: house === 'founding' ? houseCardHref('founding', { audience }) : houseCardHref(house, { mapId: 'demo', audience }), placement: 'GALLERY' }));
}

/**
 * Our own adverts (utils/plans/houseCards.js; 29 Dec 2026, the user's wish), development only:
 * each as it shows in a gallery, for each audience, at a country panel's width and a wide page's,
 * and the scenes their pictures are photographed from (components/dev/HouseCardScenes.jsx,
 * images/src/tools/house-card-pictures.mjs).
 */
function HouseCardLabPage() {
  const pageHelmet = helmetData[DEV_HOUSE_CARD_LAB_PAGE_URL];
  const { user } = useAuth();
  const { catalogue } = useShopCatalogue(user?.id);
  const headingId = useId();
  const scenesId = useId();
  const versionsId = useId();
  const ticketsId = useId();
  const scrapsId = useId();
  // Business's first version, as its owner sees it on a free map
  const businessCard = { house: 'business', founding: FOUNDING, audience: 'owner', href: houseCardHref('business', { mapId: 'demo', audience: 'owner' }), placement: 'GALLERY' };
  const sceneKeys = ['founding', ...Object.keys(HOUSE_CARDS)];

  return (
    <>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_HOUSE_CARD_LAB_PAGE_URL} />
      <AppPageShell width='max-w-7xl' mainProps={{ 'aria-labelledby': headingId, 'data-house-card-lab': '' }}>
        <div className='grid gap-2'>
          <h1 id={headingId} className='ground-inset font-atlas text-3xl text-ground-title'>
            Our own adverts
          </h1>
          <p className='ground-inset max-w-3xl'>
            What fills the ad slots no partner offer takes: each advert as it shows among the photos, for each kind of viewer, then the scenes their pictures are
            photographed from.
          </p>
        </div>

        <section aria-labelledby={scrapsId} className='grid gap-4' data-house-lab-scraps=''>
          <h2 id={scrapsId} className={SECTION_HEADING}>
            The features, each in its own look
          </h2>
          <p className='ground-inset max-w-3xl'>Each at a country panel’s width on the gallery’s navy, drawn as the part of the site it’s for (the passport as a page of the passport).</p>
          <ul className='grid max-w-[43.25rem] gap-6 rounded-xl bg-atlas-night p-4'>
            {SCRAP_CARDS.map(([house, audience]) => (
              <li key={house} className='grid'>
                <HouseSlotCard card={{ house, founding: FOUNDING, audience, href: houseCardHref(house, { mapId: 'demo', audience }), placement: 'GALLERY' }} />
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby={ticketsId} className='grid gap-4' data-house-lab-tickets=''>
          <h2 id={ticketsId} className={SECTION_HEADING}>
            The plans and deals, as share cards
          </h2>
          <p className='ground-inset max-w-3xl'>Each at a country panel’s width, in the share cards’ three looks in turn, for the viewer who’s shown it.</p>
          <ul className='grid max-w-[41.25rem] gap-6'>
            {TICKET_CARDS.map(([house, audience]) => (
              <li key={house} className='grid'>
                <HouseSlotCard look='ticket' card={{ house, founding: FOUNDING, audience, href: house === 'founding' ? houseCardHref('founding', { audience }) : houseCardHref(house, { mapId: 'demo', audience }), placement: 'GALLERY' }} />
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby={versionsId} className='grid gap-4' data-house-lab-versions=''>
          <h2 id={versionsId} className={SECTION_HEADING}>
            Other versions
          </h2>
          <p className='ground-inset max-w-3xl'>Business’s first version, the navy banner ticket, at a country panel’s width on the gallery’s navy.</p>
          <div className='grid max-w-[44.25rem] rounded-xl bg-atlas-night p-2 sm:p-6'>
            <HouseSlotCard card={businessCard} look='navy' />
          </div>
        </section>

        {HOUSE_AUDIENCES.map((audience) => (
          <section key={audience} aria-label={AUDIENCE_TITLES[audience]} className='grid gap-4' data-house-lab-audience={audience}>
            <h2 className={SECTION_HEADING}>{AUDIENCE_TITLES[audience]}</h2>
            <ul className='grid gap-4 lg:grid-cols-2'>
              {cardsFor(audience).map((card) => (
                <li key={card.house} className='grid content-start'>
                  <HouseSlotCard card={card} />
                </li>
              ))}
            </ul>
          </section>
        ))}

        <section aria-labelledby={scenesId} className='grid gap-4'>
          <h2 id={scenesId} className={SECTION_HEADING}>
            The pictures ({sceneKeys.length})
          </h2>
          <ul className='grid grid-cols-[repeat(auto-fill,480px)] gap-6'>
            {sceneKeys.map((key) => (
              <li key={key} className='grid gap-2'>
                <span className='ground-inset text-sm font-semibold'>{key}</span>
                <HouseCardScene id={key} catalogue={catalogue} />
              </li>
            ))}
          </ul>
        </section>
      </AppPageShell>
    </>
  );
}

export default HouseCardLabPage;
