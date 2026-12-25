import React from 'react';
// Constants
import { PRICING_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { pricingPageAdditionalMeta, pricingPageStructuredData } from '@/utils/data/metaData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import CurrencyPicker from '@/components/plans/CurrencyPicker';
import PricingHero from '@/components/pricing/PricingHero';
import PricingPlans from '@/components/pricing/PricingPlans';
import PricingChoose from '@/components/pricing/PricingChoose';
import PricingMembersSay from '@/components/pricing/PricingMembersSay';
import PricingExtraMaps from '@/components/pricing/PricingExtraMaps';
import PricingGifts from '@/components/pricing/PricingGifts';
import PricingPhotoBand from '@/components/pricing/PricingPhotoBand';
import PricingEveryPlan from '@/components/pricing/PricingEveryPlan';
import PricingQuestions from '@/components/pricing/PricingQuestions';
import PricingCta from '@/components/pricing/PricingCta';
// Hooks
import useAccountCurrency from '@/hooks/useAccountCurrency';
// Styles: the page's own, on the cream paper
import '@/styles/pricing.css';

// How wide what's under the top is: from lg to xl all the page but 2rem a side, as every page's
// content (common/PrintsHero UNDER_HERO_WIDTH; 25 Dec 2026, the user: "all the other pages need to match these width changes to the main content on the home page"), then a
// little narrower, in the middle (the others are three quarters from xl; the three plans need more
// room)
export const PRICING_CONTENT_WIDTH = 'w-full justify-self-center lg:w-[calc(100%-4rem)] xl:w-[88%] 2xl:w-4/5';

/**
 * The Pricing page (19 Dec 2026, the user's design "using our colour themes like we do on faq and
 * about page", and "we need some more explaining it so we have perfect seo"): on the cream paper in
 * light mode and the navy leather in dark, as wide as the FAQ's and About's pages: its top across the
 * whole width (PricingHero), then the plans and their comparison, which plan suits whom, what members
 * say, extra maps and gifts as stamped banners one under the other, three photos on prints (20 Dec
 * 2026, the user's wish), what every plan includes, the
 * plans' questions in the FAQ's design, and the closing banner. Public, pre-rendered and indexed: every word is in the first render, from
 * the plan constants (utils/data/pricingData.js). Every price is in one currency (docs/API.md "Prices
 * in your currency"): US dollars in the pre-render, then this browser's or the account's, with the
 * picker above the plans.
 */
function PricingPage() {
  const pageHelmet = helmetData[PRICING_PAGE_URL];
  const { currency, fixed, pick } = useAccountCurrency();

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        title={pageHelmet.title}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={pricingPageAdditionalMeta}
        structuredData={[pricingPageStructuredData]}
        canonicalPath={PRICING_PAGE_URL}
      />

      <PublicPageLayout width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'pricing-title', 'aria-describedby': 'pricing-subtitle' }}>
        <PricingHero />
        <div className={`grid gap-16 pt-6 sm:gap-20 lg:pt-10 ${PRICING_CONTENT_WIDTH}`} data-pricing-content=''>
          <div className='grid gap-6'>
            <CurrencyPicker currency={currency} fixed={fixed} onPick={pick} className='justify-self-end' />
            <PricingPlans currency={currency} />
          </div>
          <PricingChoose />
          <PricingMembersSay />
          <div className='grid gap-6'>
            <PricingExtraMaps currency={currency} />
            <PricingGifts currency={currency} />
          </div>
          <PricingPhotoBand />
          <PricingEveryPlan currency={currency} />
          <PricingQuestions currency={currency} />
          <PricingCta />
        </div>
      </PublicPageLayout>
    </>
  );
}

export default PricingPage;
