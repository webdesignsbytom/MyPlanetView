// @vitest-environment node
// Each country guide's official travel advice (20 Dec 2026, the SEO review): the UK's and Canada's
// pages, from their own lists (scripts/generate-travel-advice.mjs), carried in each guide's data.
import { describe, expect, it } from 'vitest';
import { TRAVEL_ADVICE, TRAVEL_ADVICE_CHECKED } from '@/content/countries/travelAdvice.generated';
import { loadCountryPage } from '@/utils/countries/countryPages';
import { countryGuideContent } from '../../../scripts/country-pages.mjs';

const UK = /^https:\/\/www\.gov\.uk\/foreign-travel-advice\/[a-z-]+$/;
const CA = /^https:\/\/travel\.gc\.ca\/destinations\/[a-z-]+$/;

describe('the guides’ official travel advice', () => {
  const guides = countryGuideContent({ includeDrafts: true });

  it('gives every guide the advice of at least one of the two governments, on their own sites', () => {
    expect(TRAVEL_ADVICE_CHECKED).toMatch(/^\d{4}-\d{2}-\d{2}$/);
    for (const page of guides) {
      const advice = TRAVEL_ADVICE[page.code];
      expect(advice, page.code).toBeTruthy();
      expect(Object.keys(advice).every((key) => key === 'uk' || key === 'ca'), page.code).toBe(true);
      if (advice.uk) expect(advice.uk, page.code).toMatch(UK);
      if (advice.ca) expect(advice.ca, page.code).toMatch(CA);
    }
  });

  it('never sends a country to its own government, and covers a place with no page of its own by its country’s', () => {
    expect(TRAVEL_ADVICE.GB.uk).toBeUndefined();
    expect(TRAVEL_ADVICE.CA.ca).toBeUndefined();
    expect(TRAVEL_ADVICE.FR).toEqual({ uk: 'https://www.gov.uk/foreign-travel-advice/france', ca: 'https://travel.gc.ca/destinations/france' });
    expect(TRAVEL_ADVICE.IC).toEqual(TRAVEL_ADVICE.ES);
    expect(TRAVEL_ADVICE.PR.uk).toBe('https://www.gov.uk/foreign-travel-advice/usa');
  });

  it('carries each guide’s advice in its page data', async () => {
    const france = await loadCountryPage('france');
    expect(france.travelAdvice).toEqual(TRAVEL_ADVICE.FR);
  });
});
