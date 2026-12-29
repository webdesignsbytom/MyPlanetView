import React, { useMemo } from 'react';
// Icons
import { FaPlaneDeparture } from 'react-icons/fa';
// Hooks
import useOffers from '@/hooks/useOffers';
import useTravelDeskShown from '@/hooks/useTravelDeskShown';
// Api
import { offerClickUrl } from '@/api/offersApi';
// Components
import OfferBrochure from '@/components/offers/OfferBrochure';
import TravelDesk from '@/components/offers/TravelDesk';
// Utils
import { chooseOffers } from '@/utils/offers/chooseOffer';
import { choiceContext, linkForChoice } from '@/utils/offers/offerContext';
import { PARTNER_OFFERS_NOTE } from '@/utils/offers/offerKinds';
import { bestMonthsText } from '@/utils/countries/countryContent';

const SLOTS = 2;

// Half circles punched where the perforation meets the pass's edge, showing the page's ground with
// a gold rim (the pass clips them to halves): left and right of the phone's strip, top and bottom
// of the column from md, as the boarding pass's stub (components/auth/BoardingPassStub.jsx)
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold atlas-navy';

/**
 * A country guide's travel offers (docs/FEATURE-PLAN.md, "Ads: travel affiliate cards"
 * and "Travel Desk"): the Travel Desk button, and two COUNTRY_PAGE cards (this country's
 * offers, of two kinds where it can, else general ones) for every visitor, whatever their
 * plan: the guides are public travel pages, not anyone's album. A boarding pass, navy with a fine
 * gold edge in both modes (19 Dec 2026, the guides' new look: About's banner to the plans; then the
 * user's wish, "more of the ticket style"): the words and its fields (where to, the best months,
 * what the desk has), then a stub behind a punched perforation with the country's code, the
 * Travel Desk and a barcode.
 * The page is pre-rendered, so the words and the button are in the first render and the
 * cards come once the offers arrive (in an effect); nothing here reads storage or the date.
 * Hidden while there is nothing to offer, as every word on it is about the partners: no offer the
 * Travel Desk would show for this country and no card (none until real partners join; 29 Dec 2026,
 * the user's wish, "alot of that stuff needs to be hidden until we actually have real advertisers
 * to use the space"). So the build has no banner, and it comes with the offers.
 * `guide` is `{ code, name, slug, months }`; `named` the name as a sentence says it.
 */
function CountryTravelOffers({ guide, named }) {
  const { offers } = useOffers();
  const cards = useMemo(() => {
    const context = { country: guide.code };
    return chooseOffers(offers, choiceContext('COUNTRY_PAGE', context), `country-page:${guide.code}`, SLOTS).map((choice) => ({
      offer: choice.offer,
      href: offerClickUrl(choice.offer, { placement: 'COUNTRY_PAGE', ...linkForChoice(choice, context) }),
    }));
  }, [offers, guide.code]);
  const deskCountries = useMemo(() => [guide.code], [guide.code]);
  const deskShown = useTravelDeskShown(deskCountries);

  const bestMonths = bestMonthsText(guide.months || [], { short: true });
  const fields = [
    { key: 'to', term: 'Travelling to', value: guide.name },
    ...(bestMonths ? [{ key: 'best', term: 'Best months', value: bestMonths }] : []),
    { key: 'desk', term: 'On the desk', value: 'Stays, tours, flights, insurance' },
  ];

  if (!deskShown && !cards.length) return null;

  return (
    <section
      aria-labelledby='country-offers-heading'
      data-keep-navy=''
      data-guide-plan=''
      className='guide-banner relative grid overflow-hidden rounded-[20px] md:grid-cols-[minmax(0,1fr)_15rem]'
    >
      <div className='grid content-start gap-6 px-6 py-8 sm:px-10 sm:py-10'>
        <div className='grid gap-2'>
          <p className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2.5 text-sm uppercase tracking-xl text-atlas-gold'>
            <FaPlaneDeparture aria-hidden='true' className='text-base' />
            <span>Boarding pass · Ready when you are</span>
          </p>
          <h2 id='country-offers-heading' className='text-3xl font-bold uppercase leading-tight tracking-wide text-atlas-title sm:text-4xl'>
            Plan your trip
          </h2>
          <p className='max-w-prose text-lg leading-relaxed'>
            Places to stay, tours, flights and travel insurance for {named}, from our travel partners: open the Travel Desk when
            you’re ready to book.
          </p>
        </div>
        {/* The pass's fields, each on a dashed box: where to, when best, what the desk has */}
        <dl className='grid gap-3 sm:grid-cols-[repeat(auto-fit,minmax(10rem,1fr))]' data-guide-plan-fields=''>
          {fields.map(({ key, term, value }) => (
            <div key={key} className='guide-plan-field grid content-start gap-1 rounded-lg px-4 py-3' data-guide-plan-field={key}>
              <dt className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>{term}</dt>
              <dd className='font-semibold leading-snug'>{value}</dd>
            </div>
          ))}
        </dl>
        {cards.length ? (
          <ul className='grid gap-4 sm:grid-cols-2'>
            {cards.map((card) => (
              <li key={card.offer.id} className='grid'>
                <OfferBrochure offer={card.offer} href={card.href} placement='COUNTRY_PAGE' />
              </li>
            ))}
          </ul>
        ) : null}
        <p className='text-sm text-atlas-muted'>{PARTNER_OFFERS_NOTE}</p>
      </div>

      {/* The stub, behind a dashed perforation punched where it meets the edge (the notches show
          the page's ground): the country's code as a destination's, the Travel Desk, a barcode.
          A strip along the foot on a phone, a column down the right from md */}
      <div
        className='guide-plan-stub relative grid grid-cols-[auto_minmax(0,1fr)] items-center gap-5 border-t-2 border-dashed px-6 py-6 sm:px-10 md:grid-cols-1 md:content-center md:justify-items-center md:gap-6 md:border-l-2 md:border-t-0 md:px-6'
        data-guide-plan-stub=''
      >
        <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} />
        <span aria-hidden='true' className={`${NOTCH} -right-2.5 -top-2.5 md:-bottom-2.5 md:-left-2.5 md:right-auto md:top-auto`} />
        <p aria-hidden='true' className='grid justify-items-center' data-guide-plan-code=''>
          <span className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>Destination</span>
          <span className='text-5xl font-bold leading-none tracking-wider text-atlas-title'>{guide.code}</span>
        </p>
        <div className='grid justify-self-end md:justify-self-stretch'>
          <TravelDesk countryCodes={deskCountries} guideOnPage={guide} fill />
        </div>
        <span aria-hidden='true' data-barcode='' className='atlas-barcode hidden h-12 w-32 md:block' />
      </div>
    </section>
  );
}

export default CountryTravelOffers;
