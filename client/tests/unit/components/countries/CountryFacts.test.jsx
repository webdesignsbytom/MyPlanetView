import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import CountryFacts from '@/components/countries/CountryFacts';
import { FACT_FIELDS } from '@/utils/countries/countryContent';

const facts = {
  wikidata: 'Q142',
  queried: '2026-11-16',
  items: [
    { key: 'currency', text: 'Euro (€)' },
    { key: 'languages', text: 'French' },
    { key: 'plugs', text: 'Types C and E, 230 V' },
    { key: 'driving', text: 'On the right' },
    { key: 'timeZones', text: 'UTC+1, UTC+2 in summer' },
    { key: 'emergency', text: '112' },
    { key: 'callingCode', text: '+33' },
  ],
};

describe('CountryFacts', () => {
  it('lists every practical fact in the fixed order, each under its label', () => {
    const { container } = render(<CountryFacts name='France' facts={facts} />);
    const terms = [...container.querySelectorAll('dt')].map((dt) => dt.textContent);
    const values = [...container.querySelectorAll('dd')].map((dd) => dd.textContent);
    expect(terms).toEqual(FACT_FIELDS.map((field) => field.label));
    expect(values).toEqual(['Euro (€)', 'French', 'Types C and E, 230 V', 'On the right', 'UTC+1, UTC+2 in summer', '112', '+33']);
  });

  it('keeps the order of the fields whatever order the content gives them in', () => {
    const shuffled = { ...facts, items: [...facts.items].reverse() };
    const { container } = render(<CountryFacts name='France' facts={shuffled} />);
    expect(container.querySelector('dd').textContent).toBe('Euro (€)');
  });

  it('credits Wikidata with a link to the country’s item, opening in a new tab, and the day it was read', () => {
    render(<CountryFacts name='France' facts={facts} />);
    const link = screen.getByText('France on Wikidata');
    expect(link.getAttribute('href')).toBe('https://www.wikidata.org/wiki/Q142');
    expect(link.getAttribute('target')).toBe('_blank');
    expect(link.getAttribute('rel')).toBe('noopener noreferrer');
    expect(link.parentElement.textContent).toContain('queried on 16 November 2026');
    expect(link.parentElement.textContent).toContain('check before you travel');
  });

  it('is a card named "Practical facts"', () => {
    const { container } = render(<CountryFacts name='France' facts={facts} />);
    expect(container.querySelector('section').getAttribute('aria-labelledby')).toBe('country-facts-heading');
    expect(container.querySelector('#country-facts-heading').textContent).toBe('Practical facts');
  });

  // 19 Dec 2026, the guides' new look: the things to check before going, on a card, each with its icon
  it('puts the facts on a navy card, each term with its icon', () => {
    const { container } = render(<CountryFacts name='France' facts={facts} />);
    const card = container.querySelector('[data-guide-facts]');
    expect(card.className).toContain('guide-card');
    expect(card.querySelectorAll('[data-guide-fact] dt .guide-ring svg').length).toBe(FACT_FIELDS.length);
    expect(container.querySelector('[data-guide-fact="currency"] dd').textContent).toBe('Euro (€)');
  });

  // 20 Dec 2026, the SEO review: the practical facts link to official travel advice
  it('links the UK government’s and Canada’s travel advice for the country, each in a new tab', () => {
    const advice = { uk: 'https://www.gov.uk/foreign-travel-advice/france', ca: 'https://travel.gc.ca/destinations/france' };
    const { container } = render(<CountryFacts name='France' facts={facts} advice={advice} />);
    const line = container.querySelector('[data-guide-advice]');
    expect(line.textContent).toBe('Official travel advice for France: UK government (FCDO) and Government of Canada.');
    const links = [...line.querySelectorAll('a')];
    expect(links.map((a) => a.getAttribute('href'))).toEqual([advice.uk, advice.ca]);
    for (const a of links) {
      expect(a.getAttribute('target')).toBe('_blank');
      expect(a.getAttribute('rel')).toBe('noopener noreferrer');
    }
    // Inside the facts' card, after their source
    expect(line.closest('[data-guide-facts]')).toBeTruthy();
  });

  it('gives the one link there is, and no line without any', () => {
    const { container, rerender } = render(<CountryFacts name='Canada' facts={facts} advice={{ uk: 'https://www.gov.uk/foreign-travel-advice/canada' }} />);
    expect(container.querySelector('[data-guide-advice]').textContent).toBe('Official travel advice for Canada: UK government (FCDO).');
    rerender(<CountryFacts name='France' facts={facts} />);
    expect(container.querySelector('[data-guide-advice]')).toBeNull();
  });
});
