import React from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import MonthBestList from '@/components/months/MonthBestList';
import MonthMoreList from '@/components/months/MonthMoreList';
import MonthNav from '@/components/months/MonthNav';
import MonthPageHeader from '@/components/months/MonthPageHeader';
import { CompanyName } from '@/utils/constants/constants';

const inRouter = (element) => render(<MemoryRouter>{element}</MemoryRouter>);

const pick = (over = {}) => ({
  code: 'FR',
  slug: 'france',
  name: 'France',
  status: 'checked',
  season: 'Spring: mild days and fewer crowds.',
  festivals: [],
  ...over,
});

describe('MonthBestList', () => {
  it('lists each country with its guide link, season and festivals that month', () => {
    const { container } = inRouter(
      <MonthBestList
        label='May'
        picks={[
          pick({ festivals: [{ name: 'Cannes Film Festival', place: 'Cannes', when: 'mid-May' }, { name: 'Fête de la Nature', when: 'late May' }] }),
          pick({ code: 'ZZ', slug: 'nowhere', name: 'Nowhere', season: null, status: 'draft' }),
        ]}
      />,
    );
    expect(container.querySelector('#month-best-heading').textContent).toBe('At their best in May');
    const france = within(container).getByText('France');
    expect(france.closest('a').getAttribute('href')).toBe('/travel/europe/france');
    expect(container.textContent).toContain('Spring: mild days and fewer crowds.');
    const festivals = container.querySelector('[aria-label="Festivals in France in May"]');
    const lines = [...festivals.querySelectorAll('li')].map((li) => li.textContent);
    expect(lines).toEqual(['Cannes Film Festival, Cannes: mid-May', 'Fête de la Nature: late May']);
  });

  it('makes each country a ticket: its poster on a stub, its name a link over the whole ticket, no Draft tag', () => {
    // 21 Dec 2026, the user's wish: "all the containers need a glow up to match the styles on other pages"
    const { container } = inRouter(
      <MonthBestList label='May' picks={[pick(), pick({ code: 'ZZ', slug: 'nowhere', name: 'Nowhere', status: 'draft', season: null })]} />,
    );
    expect(container.querySelector('section[data-month-best]').getAttribute('aria-labelledby')).toBe('month-best-heading');
    const [france, nowhere] = container.querySelectorAll('li[data-month-country]');
    expect(france.className).toContain('stub-ticket');
    expect(france.querySelector('h3 a').getAttribute('href')).toBe('/travel/europe/france');
    expect(france.querySelector('h3 a').className).toContain('after:absolute');
    // The poster on the stub, hidden from screen readers; a blank card where there's none
    expect(france.querySelector('[data-month-poster="poster"] img')).toBeTruthy();
    expect(france.querySelector('[data-month-poster]').closest('[aria-hidden="true"]')).toBeTruthy();
    expect(nowhere.querySelector('[data-month-poster="none"]')).toBeTruthy();
    expect(nowhere.querySelector('[data-month-poster="none"] img')).toBeNull();
    // Drafts show only on the dev server, untagged (the guides' index's cards, 19 Dec 2026)
    expect(container.textContent).not.toContain('Draft');
    // No festivals: no festival list
    expect(container.querySelector('[aria-label="Festivals in Nowhere in May"]')).toBeNull();
  });
});

describe('MonthMoreList', () => {
  it('lists the good countries with their season line, each a slim ticket with its flag', () => {
    const { container } = inRouter(
      <MonthMoreList kicker='Worth the trip too' title='Also good in May' titleId='month-good-heading' kind='good' picks={[pick({ code: 'IT', slug: 'italy', name: 'Italy', season: 'Warm.' })]} />,
    );
    expect(container.querySelector('#month-good-heading').textContent).toBe('Also good in May');
    expect(container.textContent).toContain('Worth the trip too');
    const link = within(container).getByText('Italy').closest('a');
    expect(link.getAttribute('href')).toBe('/travel/europe/italy');
    expect(container.textContent).toContain('Warm.');
    const ticket = container.querySelector('li[data-month-country="IT"]');
    expect(ticket.className).toContain('stub-ticket-slim');
    expect(ticket.querySelector('[aria-hidden="true"] img').getAttribute('src')).toBe('/flags/it.svg');
  });

  it('names a region with its country under it and its own line, untagged', () => {
    const { container } = inRouter(
      <MonthMoreList
        kicker='Region by region'
        title='Regions at their best'
        titleId='month-regions-heading'
        kind='regions'
        picks={[
          pick({ code: 'US', slug: 'united-states', name: 'United States', region: 'Hawaii', text: 'Dry and sunny.', status: 'draft' }),
          pick({ code: 'US', slug: 'united-states', name: 'United States', region: 'Alaska', text: 'Long days.' }),
        ]}
      />,
    );
    const links = [...container.querySelectorAll('a')].map((a) => [a.textContent, a.getAttribute('href')]);
    expect(links).toEqual([
      ['Hawaii, United States', '/travel/north-america/united-states'],
      ['Alaska, United States', '/travel/north-america/united-states'],
    ]);
    expect(container.textContent).toContain('Dry and sunny.');
    expect(container.textContent).toContain('Long days.');
    expect(container.textContent).not.toContain('Draft');
  });
});

// 1 Jan 2027, the user's wish: "list 20 things max in each section ... then have a show more
// button to load the next 20"
describe('month lists: 20 at a time', () => {
  const many = (count, over = {}) =>
    Array.from({ length: count }, (_, i) => pick({ code: `C${i}`, slug: `place-${i}`, name: `Place ${i}`, region: `Region ${i}`, text: 'Fine.', ...over }));
  const shownNames = (container) => [...container.querySelectorAll('li[data-month-country]:not([hidden]) h3 a')].map((a) => a.textContent);

  it('shows the first 20 countries at their best, keeps the rest in the page, and shows 20 more a press', () => {
    const { container } = inRouter(<MonthBestList label='May' picks={many(45)} />);
    const tickets = container.querySelectorAll('li[data-month-country]');
    // Every ticket stays in the page for its guide's link; those past 20 are only hidden
    expect(tickets).toHaveLength(45);
    expect(shownNames(container)).toHaveLength(20);
    expect(tickets[20].hidden).toBe(true);
    expect(tickets[44].querySelector('h3 a').getAttribute('href')).toBeTruthy();
    const button = within(container).getByText('Show more countries');
    expect(button.getAttribute('aria-label')).toBe('Show more countries at their best in May');
    expect(button.getAttribute('aria-controls')).toBe('month-best-list');
    fireEvent.click(button);
    expect(shownNames(container)).toHaveLength(40);
    // The keyboard's focus goes to the first new one
    expect(document.activeElement.textContent).toBe('Place 20');
    fireEvent.click(within(container).getByText('Show more countries'));
    expect(shownNames(container)).toHaveLength(45);
    expect(document.activeElement.textContent).toBe('Place 40');
    expect(within(container).queryByText('Show more countries')).toBeNull();
  });

  it('has no button when there are 20 or fewer', () => {
    const { container } = inRouter(
      <MonthMoreList kicker='Worth the trip too' title='Also good in May' titleId='month-good-heading' kind='good' picks={many(20)} />,
    );
    expect(shownNames(container)).toHaveLength(20);
    expect(container.querySelector('button')).toBeNull();
  });

  it('does the same for the countries also good and the regions, naming which', () => {
    const good = inRouter(<MonthMoreList kicker='Worth the trip too' title='Also good in May' titleId='month-good-heading' kind='good' picks={many(21)} />);
    const goodButton = within(good.container).getByText('Show more countries');
    expect(goodButton.getAttribute('aria-label')).toBe('Show more countries (Also good in May)');
    expect(goodButton.getAttribute('aria-controls')).toBe('month-good-list');
    expect(shownNames(good.container)).toHaveLength(20);
    fireEvent.click(goodButton);
    expect(shownNames(good.container)).toHaveLength(21);
    expect(document.activeElement.textContent).toBe('Place 20');
    good.unmount();

    const regions = inRouter(
      <MonthMoreList kicker='Region by region' title='Regions at their best in May' titleId='month-regions-heading' kind='regions' picks={many(30)} />,
    );
    expect(shownNames(regions.container)).toHaveLength(20);
    fireEvent.click(within(regions.container).getByText('Show more regions'));
    expect(shownNames(regions.container)).toHaveLength(30);
    expect(within(regions.container).queryByText('Show more regions')).toBeNull();
  });
});

describe('MonthNav', () => {
  const months = [
    { month: 1, slug: 'january' },
    { month: 5, slug: 'may' },
    { month: 12, slug: 'december' },
  ];

  it('links every other month and names the current one without a link', () => {
    const { container } = inRouter(<MonthNav months={months} current={5} />);
    const list = container.querySelector('[aria-label="Where to go, month by month"]');
    const items = [...list.querySelectorAll('li')];
    expect(items.map((li) => li.textContent)).toEqual(['January', 'May', 'December']);
    expect(items[0].querySelector('a').getAttribute('href')).toBe('/where-to-go/january');
    expect(items[2].querySelector('a').getAttribute('href')).toBe('/where-to-go/december');
    expect(items[1].querySelector('a')).toBeNull();
    expect(items[1].querySelector('[aria-current="page"]').textContent).toBe('May');
    expect(container.querySelector('#month-nav-heading').textContent).toBe('Other months');
    // A ticket (21 Dec 2026), the month shown burgundy, the site's chosen look
    expect(container.querySelector('section[data-month-nav]').className).toContain('stub-ticket');
    expect(items[1].querySelector('[aria-current="page"]').className).toContain('guide-ribbon');
    expect(items[0].querySelector('a').className).not.toContain('guide-ribbon');
  });

  // 17 Dec 2026, the user's report: in capitals at the body's size they ran out of their boxes
  it('writes the names small and as written, never in capitals', () => {
    const { container } = inRouter(<MonthNav months={months} current={5} />);
    for (const box of container.querySelectorAll('li > *')) {
      const classes = box.getAttribute('class').split(' ');
      // A size smaller below 360px, where "September" ran under its arrow (24 Dec 2026, the user's wish)
      expect(classes).toEqual(expect.arrayContaining(['text-xs', 'min-[360px]:text-sm']));
      expect(classes).not.toContain('text-sm');
      expect(classes).toContain('whitespace-nowrap');
      expect(classes).not.toContain('uppercase');
    }
  });
});

describe('MonthPageHeader', () => {
  const page = (over = {}) => ({
    month: 5,
    slug: 'may',
    summary: 'Late spring: long days before the summer crowds.',
    lastChecked: '2026-11-16',
    picks: { best: [pick(), pick({ code: 'IT' })], good: [pick({ code: 'ES' })] },
    ...over,
  });
  const words = (text) => text.replace(/\s+/g, ' ');

  it('has the page’s one h1, the summary, the counts and the day it was checked', () => {
    const { container } = inRouter(<MonthPageHeader page={page()} />);
    const h1s = container.querySelectorAll('h1');
    expect(h1s.length).toBe(1);
    // "Where to go" held together, over "in May"
    expect(words(h1s[0].textContent)).toBe('Where to go in May');
    expect(h1s[0].textContent).toContain('to\u00a0go');
    expect(h1s[0].id).toBe('month-title');
    expect(container.querySelector('#month-summary').textContent).toBe('Late spring: long days before the summer crowds.');
    expect(container.textContent).toContain(`${CompanyName} · Month by month`);
    const dds = [...container.querySelectorAll('dd')].map((dd) => dd.textContent);
    expect(dds).toEqual(['2 countries', '1 country', '16 November 2026']);
    expect(container.querySelector('dd.guide-ribbon').textContent).toBe('2 countries');
  });

  it('is the FAQ’s top: three prints under postmarks and the month’s countries’ stamps', () => {
    // 21 Dec 2026, the user's wishes: "a hero like on the faq page", then "put more stamps in the hero"
    const best = ['FR', 'IT', 'JP', 'ES', 'MA'].map((code) => pick({ code }));
    const { container } = inRouter(<MonthPageHeader page={page({ picks: { best, good: [] } })} />);
    const hero = container.querySelector('header[data-month-hero]');
    expect(hero.querySelectorAll('[data-month-print]').length).toBe(3);
    expect([...hero.querySelectorAll('[data-month-postmark]')].map((mark) => mark.getAttribute('data-month-postmark'))).toEqual(['air', 'month']);
    // May (5) starts from the fifth country, round to the first
    expect([...hero.querySelectorAll('[data-month-stamp]')].map((stamp) => stamp.getAttribute('data-month-stamp'))).toEqual(['MA', 'FR', 'IT', 'JP']);
    expect(hero.querySelector('[data-month-prints]').getAttribute('aria-hidden')).toBe('true');
  });

  it('has a trail back to the countries and to itself', () => {
    const { container } = inRouter(<MonthPageHeader page={page()} />);
    const hrefs = [...container.querySelectorAll('nav a')].map((a) => a.getAttribute('href'));
    expect(hrefs).toContain('/travel');
  });

  it('says one country in the singular, leaves out "Also good" with none, and "Not yet" with no check date', () => {
    const { container } = inRouter(<MonthPageHeader page={page({ lastChecked: null, picks: { best: [pick()], good: [] } })} />);
    const dds = [...container.querySelectorAll('dd')].map((dd) => dd.textContent);
    expect(dds).toEqual(['1 country', 'Not yet']);
    expect(container.textContent).not.toContain('Also good');
  });
});
