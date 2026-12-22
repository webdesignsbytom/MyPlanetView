import React from 'react';
// Components
import AboutCta from '@/components/about/AboutCta';
import CountryStartMap from '@/components/countries/CountryStartMap';
import FaqCta from '@/components/faq/FaqCta';
import PricingCta from '@/components/pricing/PricingCta';
import DailyCta from '@/components/daily/DailyCta';
import TripBackToMap from '@/components/trips/TripBackToMap';
import TripsBackToMap from '@/components/trips/TripsBackToMap';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import { PRICING_CONTENT_WIDTH } from '@/pages/pricing/PricingPage';

// The month pages and the daily landmark sit in the site's usual column
const COLUMN_WIDTH = 'w-full justify-self-center max-w-6xl';

/**
 * Dev only: one page's closing banner for the design lab (utils/designLab/ctaOptions.js), drawn by
 * that page's own component at the width it has there. The country banner's three get headings of
 * their own, as one page can't hold the same id three times.
 */
function CtaSample({ type }) {
  switch (type) {
    case 'about':
      return (
        <div className={`grid ${UNDER_HERO_WIDTH}`}>
          <AboutCta />
        </div>
      );
    case 'guide':
      return (
        <div className={`grid ${UNDER_HERO_WIDTH}`}>
          <CountryStartMap named='France' headingId='lab-cta-guide-heading' />
        </div>
      );
    case 'countries':
      return (
        <div className={`grid ${UNDER_HERO_WIDTH}`}>
          <CountryStartMap headingId='lab-cta-countries-heading' />
        </div>
      );
    // Its own component holds its width
    case 'faq':
      return <FaqCta />;
    case 'pricing':
      return (
        <div className={`grid ${PRICING_CONTENT_WIDTH}`}>
          <PricingCta />
        </div>
      );
    case 'month':
      return (
        <div className={`grid ${COLUMN_WIDTH}`}>
          <CountryStartMap headingId='lab-cta-month-heading' />
        </div>
      );
    case 'daily':
      return (
        <div className={`grid ${COLUMN_WIDTH}`}>
          <DailyCta />
        </div>
      );
    // A trip on the mock's demo map, as its page draws it
    case 'trip':
      return (
        <div className={`grid ${COLUMN_WIDTH}`}>
          <TripBackToMap trip={{ title: 'Italian summer', mapId: 'map-home', mapName: 'Charlie & Alex’s travels', canOpenMap: true }} />
        </div>
      );
    // The mock's demo map's trips page, under its tickets
    case 'trips':
      return (
        <div className={`grid ${UNDER_HERO_WIDTH}`}>
          <TripsBackToMap map={{ id: 'map-home', name: 'Charlie & Alex’s travels' }} />
        </div>
      );
    default:
      return null;
  }
}

export default CtaSample;
