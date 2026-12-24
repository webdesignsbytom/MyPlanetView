import React from 'react';
import { Link } from 'react-router-dom';
// Context
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useShownCurrency from '@/hooks/useShownCurrency';
import useFoundingCard from '@/hooks/useFoundingCard';
// Constants
import { MAP_PAGE_URL, PRICING_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { PLANS, formatPrice, planPrice } from '@/utils/constants/plans';
// Data
import { homePlans } from '@/utils/data/homeData';
// Utils
import { FARE_CLASSES } from '@/utils/plans/fareClasses';
import { FOUNDING_NAME } from '@/utils/plans/foundingPlaces';
import { HOME_PLAN_IDS, planPoints, planPriceWords } from '@/utils/home/homePlans';
// Components
import ButtonLink from '@/components/common/ButtonLink';
import PlaneArrow from '@/components/common/PlaneArrow';
import PricingFoundingOffer from '@/components/pricing/PricingFoundingOffer';
import HomeHeading from './HomeHeading';
// Styles
import '@/styles/stubTicket.css';

// A punched notch where the tear line meets the ticket's edge, showing the page's ground
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold atlas-leather';

/**
 * The plans, as three tickets (21 Dec 2026, the user's plan: "Start free. Keep everything when
 * you're ready."): each its fare class, name and price (a paid plan's yearly price as its month,
 * in the visitor's currency once the page is in the browser: US dollars in the first render, as
 * the pre-rendered page), a tear line punched at both ends, then what it gives. Side by side from
 * lg. Then the way to start (or to the map, signed in) and the Pricing page.
 * While founding members' places are left (GET /billing/founding, asked after the first render, as
 * the page is pre-rendered), the Pricing page's own banner over the tickets, and the paid ones'
 * founding prices with the usual one struck through (21 Dec 2026, the user's wish).
 */
function HomePlans() {
  const { user } = useAuth();
  const currency = useShownCurrency();
  // The offer while places are left, else null (asked once a visit, shared with the galleries' card)
  const founding = useFoundingCard(true);

  return (
    <section aria-labelledby='home-plans-heading' data-home-plans='' className='grid justify-items-center gap-10'>
      <div className='ground-inset grid max-w-3xl justify-items-center gap-5 text-center'>
        <HomeHeading id='home-plans-heading' kicker={homePlans.kicker} title={homePlans.title} centred />
        <p className='text-lg leading-relaxed'>{homePlans.intro}</p>
      </div>
      {founding ? (
        <div className='grid w-full'>
          <PricingFoundingOffer offer={founding} />
        </div>
      ) : null}
      {/* Side by side from lg, sharing their two rows (subgrid), so the tear lines are level */}
      <ul className='grid w-full gap-6 lg:grid-cols-3 lg:gap-y-0'>
        {HOME_PLAN_IDS.map((planId) => {
          const price = planPriceWords(planId, currency, founding);
          return (
            <li
              key={planId}
              className='stub-ticket relative grid grid-rows-[auto_minmax(0,1fr)] overflow-hidden lg:row-span-2 lg:grid-rows-subgrid'
              data-home-plan={planId}
            >
              <div className='grid content-start gap-2 px-6 pb-6 pt-7 sm:px-8'>
                <p className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>Fare class {FARE_CLASSES[planId]}</p>
                <h3 className='text-2xl font-bold uppercase tracking-wide'>{PLANS[planId].name}</h3>
                {/* The usual price struck through first, so a long line wraps rather than running off */}
                <p className='text-lg font-bold'>
                  {price.usual ? (
                    <>
                      <s className='text-base font-normal opacity-70' aria-hidden='true'>
                        {price.usual}
                      </s>{' '}
                    </>
                  ) : null}
                  <span data-home-plan-price=''>{price.main}</span>
                </p>
                <p className='text-sm opacity-80'>{price.note}</p>
                {price.usual ? (
                  <p className='text-sm font-semibold text-atlas-gold' data-home-founding-price={planId}>
                    {FOUNDING_NAME}
                    <span className='sr-only'>
                      , usually {formatPrice(planPrice(planId, 'MONTH', currency), currency)} a month or {formatPrice(planPrice(planId, 'YEAR', currency), currency)} a
                      year
                    </span>
                  </p>
                ) : null}
              </div>
              <div className='relative border-t-2 border-dashed border-atlas-gold-muted px-6 py-6 sm:px-8'>
                <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} />
                <span aria-hidden='true' className={`${NOTCH} -right-2.5 -top-2.5`} />
                <ul className='grid gap-2'>
                  {planPoints(planId).map((point) => (
                    <li key={point} className='grid grid-cols-[auto_minmax(0,1fr)] gap-3'>
                      <span aria-hidden='true' className='font-bold text-atlas-gold'>
                        ✓
                      </span>
                      <span>{point}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </li>
          );
        })}
      </ul>
      <div className='grid justify-items-center gap-3 sm:grid-cols-[auto_auto]' data-home-plans-buttons=''>
        <ButtonLink to={user ? MAP_PAGE_URL : SIGN_UP_PAGE_URL}>{user ? homePlans.linkSignedIn : homePlans.link}</ButtonLink>
        {/* The plane arrow after its words too, as on the burgundy button beside it (24 Dec 2026, the user's wish) */}
        <Link to={PRICING_PAGE_URL} className='btn-paper grid-flow-col gap-2 [--btn-size:1rem]'>
          <span>{homePlans.secondLink}</span>
          <PlaneArrow />
        </Link>
      </div>
    </section>
  );
}

export default HomePlans;
