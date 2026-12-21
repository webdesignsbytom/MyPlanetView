import React from 'react';
// Data
import { DEFAULT_CURRENCY } from '@/utils/constants/plans';
import { extraMapsFor } from '@/utils/data/pricingData';
// Components
import { BANNER_STAMP_SIZE, ExtraMapsStamp } from './PricingStamps';
import PricingTicketBanner from './PricingTicketBanner';

/**
 * More than one map: what an extra map costs on each plan, and an example. A banner across the
 * page in Vs mode's look (19 Dec 2026, the user's wish: a travel ticket style, and no column
 * left empty beside a drawing): a navy card (cream in dark mode), its kicker, its h2 ("Create
 * extra maps"), the words, each plan's price as a ticket's field, and the example, with the
 * round "Extra maps" stamp whole in its own part on the right, behind a dashed line
 * (PricingTicketBanner, the same day: "inside the container ... dashed lines like this example").
 */
/**
 * The intro with its free maps ("3 maps free") as a gold label (21 Dec 2026, the user's wish: "needs
 * to be highlighted or something so it stands out"): bold navy words on the gold, kept on one line,
 * the same in light and dark mode (the raw atlas colours, which don't flip).
 */
function IntroWords({ intro, highlight }) {
  const at = intro.indexOf(highlight);
  if (at < 0) return intro;
  return (
    <>
      {intro.slice(0, at)}
      <strong
        data-free-maps=''
        className='ml-0.5 whitespace-nowrap rounded-md bg-(--atlas-gold) px-2 py-0.5 text-lg font-bold text-(--atlas-deep) shadow-lift-sm'
      >
        {highlight}
      </strong>
      {intro.slice(at + highlight.length)}
    </>
  );
}

function PricingExtraMaps({ currency = DEFAULT_CURRENCY }) {
  const extraMaps = extraMapsFor(currency);
  return (
    <PricingTicketBanner
      titleId='pricing-extra-maps-heading'
      kicker={extraMaps.kicker}
      title={extraMaps.title}
      stamp={<ExtraMapsStamp className={BANNER_STAMP_SIZE} />}
      data-pricing-extra-maps=''
    >
      <p className='max-w-prose leading-loose'>
        <IntroWords intro={extraMaps.intro} highlight={extraMaps.highlight} />
      </p>
      <dl className='grid w-full gap-3 md:grid-cols-2'>
        {extraMaps.prices.map((row) => (
          // On the plans' tickets' field paper (styles/pricing.css .pricing-fields; 20 Dec 2026, the
          // user's wish: "these should be a lighter colour"), cream on the navy, navy in dark mode
          <div key={row.plans} data-extra-map-price='' className='pricing-fields grid content-start gap-1 px-4 py-3'>
            <dt className='text-2xs uppercase tracking-xl'>On {row.plans}</dt>
            <dd className='text-sm'>
              <span className='font-semibold'>{row.month} a month</span> or {row.year} a year for each extra map
              {row.note ? <span className='block opacity-80'>{row.note}.</span> : null}
            </dd>
          </div>
        ))}
      </dl>
      <p className='max-w-prose text-sm leading-relaxed opacity-90'>{extraMaps.example}</p>
    </PricingTicketBanner>
  );
}

export default PricingExtraMaps;
