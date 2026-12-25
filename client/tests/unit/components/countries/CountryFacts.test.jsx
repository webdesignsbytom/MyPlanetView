import React from 'react';
import { describe, expect, it } from 'vitest';
import { render as renderBare, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import CountryFacts from '@/components/countries/CountryFacts';
import { FACT_FIELDS } from '@/utils/countries/countryContent';
import { GUIDE_AUTHOR } from '@/utils/constants/constants';
import { GUIDE_AUTHOR_PAGE_URL } from '@/utils/constants/routes';

// The byline links the About page: a router's link
const render = (ui) => renderBare(ui, { wrapper: MemoryRouter });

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
    // The voltage's number and unit kept on one line (a no-break space between them)
    expect(values).toEqual(['Euro (€)', 'French', 'Types C and E, 230\u00a0V', 'On the right', 'UTC+1, UTC+2 in summer', '112', '+33']);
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
    // Each in a dashed box of its own, the fact under its label at the box's width, never indented
    // (20 Dec 2026, the user's wish); a last one alone the row's width
    for (const box of card.querySelectorAll('[data-guide-fact]')) {
      expect(box.className).toContain('guide-key-box');
      expect(box.querySelector('dd').className).not.toMatch(/(^| )pl-/);
    }
    expect(card.querySelector('[data-guide-fact]:last-child').className).toContain('md:[&:last-child:nth-child(odd)]:col-span-2');
  });

  // 20 Dec 2026: a phone broke "230 V" after the 230
  it('keeps a number and its unit on one line', () => {
    const items = facts.items.map((item) => (item.key === 'plugs' ? { ...item, text: 'Types C and E, 230 V, 50 Hz' } : item));
    const { container } = render(<CountryFacts name='France' facts={{ ...facts, items }} />);
    expect(container.querySelector('[data-guide-fact="plugs"] dd').textContent).toBe('Types C and E, 230\u00a0V, 50\u00a0Hz');
  });

  // 20 Dec 2026, the SEO review: the practical facts link to official travel advice
  it('links the UK government’s and Canada’s travel advice for the country, each in a new tab', () => {
    const advice = { uk: 'https://www.gov.uk/foreign-travel-advice/france', ca: 'https://travel.gc.ca/destinations/france' };
    const { container } = render(<CountryFacts name='France' facts={facts} advice={advice} />);
    const line = container.querySelector('[data-guide-advice]');
    expect(line.textContent).toBe('Official travel advice for France: UK government (FCDO) (opens in a new tab) and Government of Canada (opens in a new tab).');
    const links = [...line.querySelectorAll('a')];
    expect(links.map((a) => a.getAttribute('href'))).toEqual([advice.uk, advice.ca]);
    for (const a of links) {
      expect(a.getAttribute('target')).toBe('_blank');
      expect(a.getAttribute('rel')).toBe('noopener noreferrer');
    }
    // Inside the facts' card, after their source
    expect(line.closest('[data-guide-facts]')).toBeTruthy();
  });

  // 19 Dec 2026, the user's wish: "i write the guides so add my name"; 21 Dec 2026, moved here
  // from under the title (the user's wish), beside what the guide rests on
  it('names who writes and checks the guides, last in the facts’ card, after their sources', () => {
    expect(GUIDE_AUTHOR).toBe('Tom Harrison');
    const advice = { uk: 'https://www.gov.uk/foreign-travel-advice/france' };
    for (const props of [{}, { advice }]) {
      const { container, unmount } = render(<CountryFacts name='France' facts={facts} {...props} />);
      const byline = container.querySelector('[data-guide-facts] [data-guide-byline]');
      expect(byline.textContent).toBe('Written and checked by Tom Harrison.');
      expect(byline.querySelector('.font-semibold').textContent).toBe('Tom Harrison');
      // Linked to the About page's words on them (the SEO review of 26 Dec 2026, section 2.4)
      const link = byline.querySelector('a');
      expect(link.textContent).toBe('Tom Harrison');
      expect(link.getAttribute('href')).toBe(GUIDE_AUTHOR_PAGE_URL);
      expect(GUIDE_AUTHOR_PAGE_URL).toBe('/about#guide-writer');
      expect(byline.nextElementSibling).toBeNull();
      expect(byline.previousElementSibling.matches(props.advice ? '[data-guide-advice]' : 'p')).toBe(true);
      unmount();
    }
  });

  it('gives the one link there is, and no line without any', () => {
    const { container, rerender } = render(<CountryFacts name='Canada' facts={facts} advice={{ uk: 'https://www.gov.uk/foreign-travel-advice/canada' }} />);
    expect(container.querySelector('[data-guide-advice]').textContent).toBe('Official travel advice for Canada: UK government (FCDO) (opens in a new tab).');
    rerender(<CountryFacts name='France' facts={facts} />);
    expect(container.querySelector('[data-guide-advice]')).toBeNull();
  });
});
