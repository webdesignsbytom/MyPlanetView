import React, { useMemo } from 'react';
// Hooks
import useOffers from '@/hooks/useOffers';
// Api
import { offerClickUrl } from '@/api/offersApi';
// Components
import OfferBrochure from '@/components/offers/OfferBrochure';
import HouseSlotCard from '@/components/plans/HouseSlotCard';
// Utils
import { offersForPlacement } from '@/utils/offers/chooseOffer';
import { PRINT_OFFERS_NOTE } from '@/utils/offers/offerKinds';
import { houseCardHref } from '@/utils/plans/houseCards';

// At most this many printers side by side
const SHOWN = 2;
// Our own advert in a printer's place until printers join: the shop's, the one drawn to fill a box so far
const OUR_CARD = 'gift';

/**
 * "Print them", under the download (docs/FEATURE-PLAN.md, "Printing", version 1): the
 * print partners' offers (placement PRINT, imported like every travel offer; heaviest
 * first), each a link through /go/ that counts the click. The person uploads the zip's
 * photos on the printer's own site; nothing is sent from here. With no print partner
 * yet, it says any photo printer takes the files. The map poster (MapPosterDialog) gives
 * its own `title`, `lead` (with printers) and `fallback` (without). `ours` ("Print or download"'s;
 * docs/adverts/PLACEMENTS.md, 29 Dec 2026, the user: "the print or download one taking them to our
 * shop"): with no printer yet, our own advert in a brochure's place, for everyone who opens it,
 * paying members too, filled (HouseSlotCard).
 */
function PrintPartnerOffers({
  title = 'Print them',
  lead = 'Open the zip, then upload the photos you want on the printer’s site and order there.',
  fallback = 'Every photo printer’s website takes these files: open the zip and upload the ones you want.',
  ours = false,
}) {
  const { offers, loading } = useOffers();
  const printers = useMemo(
    () =>
      offersForPlacement(offers, 'PRINT')
        .sort((a, b) => (b.weight ?? 1) - (a.weight ?? 1) || (a.id < b.id ? -1 : 1))
        .slice(0, SHOWN),
    [offers],
  );

  return (
    <section className='grid gap-3 border-t-2 border-dashed border-poster-brown/50 pt-4' aria-labelledby='print-them-heading'>
      <h3 id='print-them-heading' className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
        {title}
      </h3>
      {printers.length ? (
        <>
          <p className='text-sm'>{lead}</p>
          <p className='justify-self-start -rotate-1 border-2 border-dashed border-poster-red-deep px-3 py-1.5 text-sm font-semibold text-poster-red-deep'>
            {PRINT_OFFERS_NOTE}
          </p>
          <div className='grid gap-4 sm:grid-cols-2'>
            {printers.map((offer) => (
              <OfferBrochure key={offer.id} offer={offer} placement='PRINT' href={offerClickUrl(offer, { placement: 'PRINT' })} />
            ))}
          </div>
        </>
      ) : loading ? null : (
        <>
          <p className='text-sm'>{fallback}</p>
          {ours ? (
            // A brochure's place: one column of two from sm, the row's height a brochure's
            <div className='grid h-80 gap-4 sm:grid-cols-2' data-print-house-card=''>
              <div className='grid min-h-0'>
                <HouseSlotCard card={{ house: OUR_CARD, audience: 'member', href: houseCardHref(OUR_CARD, { audience: 'member' }), placement: 'PRINT' }} fill />
              </div>
            </div>
          ) : null}
        </>
      )}
    </section>
  );
}

export default PrintPartnerOffers;
