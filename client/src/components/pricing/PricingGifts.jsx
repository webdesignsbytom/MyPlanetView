import React from 'react';
// Data
import { DEFAULT_CURRENCY } from '@/utils/constants/plans';
import { giftsFor } from '@/utils/data/pricingData';
// Constants
import { GIFTS_PAGE_URL } from '@/utils/constants/routes';
// Components
import ButtonLink from '@/components/common/ButtonLink';
import { BANNER_STAMP_SIZE, GiftStamp } from './PricingStamps';
import PricingTicketBanner from './PricingTicketBanner';

/**
 * Gifts (docs/API.md "Gifts"): a year of Business or First Class, paid once, to give. A banner
 * across the page in Vs mode's look (19 Dec 2026, the user's wish: a travel ticket style): a navy
 * card (cream in dark mode), its kicker, its h2 ("A year of travel"), the words and the way to
 * the gifts page (in the middle on a phone), with the round "Gift" stamp whole in its own part on the right, behind a dashed
 * line (PricingTicketBanner, the same day: "inside the container ... dashed lines like this example").
 */
function PricingGifts({ currency = DEFAULT_CURRENCY }) {
  const gifts = giftsFor(currency);
  return (
    <PricingTicketBanner
      titleId='pricing-gifts-heading'
      kicker={gifts.kicker}
      title={gifts.title}
      stamp={<GiftStamp className={BANNER_STAMP_SIZE} />}
      data-pricing-gifts=''
    >
      <p className='max-w-prose leading-relaxed'>{gifts.intro}</p>
      {/* In the middle on a phone (20 Dec 2026, the user's wish), under the words at their left from sm */}
      <ButtonLink to={GIFTS_PAGE_URL} className='justify-self-center sm:justify-self-start' data-pricing-gifts-link=''>
        {gifts.cta}
      </ButtonLink>
    </PricingTicketBanner>
  );
}

export default PricingGifts;
