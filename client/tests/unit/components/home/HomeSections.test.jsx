import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import HomeSections from '@/components/home/HomeSections';
import HomeQuotes from '@/components/home/HomeQuotes';
import { MAP_PAGE_URL, PRICING_PAGE_URL, SIGN_UP_PAGE_URL, FAQ_PAGE_URL, DAILY_LANDMARK_PAGE_URL } from '@/utils/constants/routes';
import { homeQuestions } from '@/utils/data/homeData';
import { HAS_CHECKED_COUNTRY_PAGES } from '@/utils/countries/countryPages';
import { authValue, renderPage, signedIn } from '../../pages/renderPage';
import { getFoundingOffer } from '@/api/plansApi';
import { forgetFoundingOffer } from '@/utils/plans/houseCards';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';

// The founding members' offer (GET /billing/founding), asked after the first render: none unless a
// test says
vi.mock('@/api/plansApi', () => ({ getFoundingOffer: vi.fn() }));
const FOUNDING = { places: 250, left: 113, prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };

// Everything under the home page's hero (21 Dec 2026, the user's wish: the home page "made for
// perfect seo", showing off the site's features with lots of pictures, the plans and a few
// questions; docs/business/SELLING-POINTS.md "The home page")
const open = (auth = authValue()) => renderPage(<HomeSections />, { auth });
const sections = () => document.querySelector('[data-home-sections]');
const h2s = () => [...sections().querySelectorAll('h2')].map((h2) => h2.textContent.trim());
const linkTo = (text) => [...sections().querySelectorAll('a')].find((a) => a.textContent.trim().startsWith(text));

describe('HomeSections', () => {
  beforeEach(() => {
    forgetFoundingOffer();
    getFoundingOffer.mockResolvedValue({ founding: null });
  });

  it('says what the site is, then each feature, the free map, the plans, the questions and the way to start', () => {
    open();
    expect(h2s()).toEqual([
      'A travel photo album for everyone',
      'However you travel',
      'Your travel album, organised by your map',
      'Share it privately, with the people you choose',
      'Your map is free',
      'Plan your next adventure',
      'The moments you only get once',
      'Collect the world as you go',
      'Turn your travels into keepsakes',
      'Start free. Keep everything when you are ready.',
      'Questions, answered',
      'Start your travel album today',
    ]);
    // What the site is, with the contact page's passport office stamp under its heading (the
    // user's wish, 21 Dec 2026), in the ground's gold
    const introduction = sections().querySelector('[data-home-introduction]');
    expect(introduction.querySelector('[data-home-stamp] [data-passport-office-stamp]').getAttribute('class')).toContain('text-ground-gold');
    // Who it's for, straight after it (1 Jan 2027, the user's wish: "we just need the cards and a
    // short title"): the title alone, no kicker, then a card for each kind of map, each one of the
    // home page's tickets with a half circle punched half way down each side
    const audience = sections().querySelector('[data-home-audience]');
    expect(introduction.nextElementSibling).toBe(audience);
    expect(audience.tagName).toBe('SECTION');
    expect(document.getElementById(audience.getAttribute('aria-labelledby')).textContent).toBe('However you travel');
    expect(audience.querySelector('header').children).toHaveLength(2);
    const cards = [...audience.querySelectorAll('[data-home-audience-card]')];
    expect(cards.map((card) => card.getAttribute('data-home-audience-card'))).toEqual(['solo', 'couple', 'family']);
    expect(cards.map((card) => card.querySelector('h3').textContent)).toEqual(['Just you', 'The two of you', 'Your family']);
    for (const card of cards) {
      expect(card.className).toContain('stub-ticket');
      expect(card.querySelectorAll('[data-ticket-notch]')).toHaveLength(2);
      expect(card.querySelector('svg')).not.toBeNull();
      expect(card.querySelector('[data-home-audience-words]').className).toContain('text-[calc(1em-1px)]');
    }
    expect(audience.querySelector('ul').className).toContain('md:grid-cols-3');
    // Every feature's points in a ticket (21 Dec 2026, the user's wishes), tilted up a little on
    // its right, a half circle punched half way down each side
    const tickets = [...sections().querySelectorAll('[data-home-points-ticket]')];
    expect(tickets.map((ticket) => ticket.closest('[data-home-feature]').getAttribute('data-home-feature'))).toEqual(['album', 'share', 'plan', 'moments', 'keepsakes']);
    for (const ticket of tickets) {
      expect(ticket.className).toContain('stub-ticket');
      expect(ticket.className).toContain('-rotate-1');
      expect(ticket.querySelectorAll('[data-ticket-notch]')).toHaveLength(2);
      expect(ticket.querySelectorAll('[data-home-point]').length).toBeGreaterThanOrEqual(3);
      // The words 1px under the page's size at every width (25 Dec 2026, the user: "make the text
      // in these containers on the home page 1px smaller for all page sizes")
      for (const point of ticket.querySelectorAll('[data-home-point]')) {
        expect(point.querySelector('[data-home-point-words]').className).toBe('text-[calc(1em-1px)]');
      }
    }
    // On the site's own ground, light and dark (styles/index.css atlas-page)
    expect(sections().className).toContain('atlas-page');
    expect(sections().className).toContain('atlas-paperwork');
    // Each feature has its own section, named by its heading
    for (const id of ['album', 'share', 'plan', 'moments', 'collect', 'keepsakes']) {
      const feature = sections().querySelector(`[data-home-feature="${id}"]`);
      expect(feature.tagName, id).toBe('SECTION');
      expect(document.getElementById(feature.getAttribute('aria-labelledby')).tagName, id).toBe('H2');
    }
  });

  it('shows pictures of the site, each saying what it shows, loaded as they near the screen', () => {
    open();
    const pictures = [...sections().querySelectorAll('[data-home-shot] img')];
    // Two beside each of five rows, six in the collecting gallery
    expect(pictures).toHaveLength(16);
    for (const img of pictures) {
      expect(img.getAttribute('alt').length).toBeGreaterThan(10);
      expect(img.getAttribute('loading')).toBe('lazy');
      expect(img.closest('picture').querySelector('source[type="image/avif"]')).not.toBeNull();
    }
    // Each row's postmark is a drawing, hidden from screen readers
    const marks = [...sections().querySelectorAll('[data-home-postmark]')];
    expect(marks).toHaveLength(4);
    for (const mark of marks) expect(mark.closest('[aria-hidden="true"]')).not.toBeNull();
    // on the bigger print's outer top corner, mirrored on a flipped row; the album's further right
    // and up, off its buttons, and only the album's (24 Dec 2026, the user's wish)
    const placeOf = (row) => sections().querySelector(`[data-home-postmark="${row}"]`).closest('[aria-hidden="true"]').getAttribute('class');
    expect(placeOf('album')).toContain('right-[4%] -top-10 rotate-12');
    // and the share row's further left and up (the same day, the user's wish)
    expect(placeOf('share')).toContain('left-[4%] -top-10 -rotate-12');
    // and the keepsakes' further up and right (the same day)
    expect(placeOf('keepsakes')).toContain('right-[4%] -top-10 rotate-12');
    for (const row of ['moments']) {
      expect(placeOf(row)).toMatch(/(right|left)-\[10%\] -top-6 -?rotate-12/);
    }
    // The share row's postmark is yellow (the same day, the user's wish)
    expect(sections().querySelector('[data-home-postmark="share"]').getAttribute('class')).toContain('postmark-yellow');
    // and the city stamps and the second postmark the user placed, each on its own row
    const cities = [...sections().querySelectorAll('[data-home-city-stamp]')];
    expect(cities.map((city) => [city.closest('[data-home-shots]').dataset.homeShots, city.dataset.homeCityStamp])).toEqual([
      ['share', 'NEW YORK'],
      ['plan', 'MARRAKESH'],
      ['plan', 'LA HABANA'],
      ['keepsakes', 'ROME'],
    ]);
    for (const city of cities) expect(city.textContent).toContain(city.dataset.homeCityStamp);
    const airMail = sections().querySelector('[data-home-extra-postmark="keepsakes-2"]');
    expect(airMail.getAttribute('class')).toContain('postmark-orange');
    expect(airMail.closest('[aria-hidden="true"]')).not.toBeNull();
    // and a country stamp where the pictures show a country (22 Dec 2026, the user's wish: "a
    // combination of these country stamps and the little stamps"): France on the album's, Kenya's
    // safari on the moments'
    const stamps = [...sections().querySelectorAll('[data-home-country-stamp]')];
    expect(stamps.map((stamp) => [stamp.closest('[data-home-shots]').dataset.homeShots, stamp.dataset.homeCountryStamp])).toEqual([
      ['album', 'FR'],
      ['moments', 'KE'],
    ]);
    for (const stamp of stamps) expect(stamp.getAttribute('aria-hidden')).toBe('true');
    // The gallery's captions say what each is
    expect(sections().querySelectorAll('[data-home-gallery] figcaption')).toHaveLength(6);
    // A print never stretches when a neighbour's caption is longer (21 Dec 2026, the user's report:
    // the flight log's picture left a gap at its foot)
    for (const figure of sections().querySelectorAll('[data-home-shot]')) expect(figure.className).toContain('content-start');
  });

  // 24 Dec 2026, the user's wishes: not a map (the planning row shows one), Thailand's celebration,
  // and the banner only as tall as its words
  // 24 Dec 2026, the user's wishes: a row of four travel photos between the members' words and the
  // questions, half the sections' gap either side of it
  it('lays the travel photos between the members’ words and the questions, closer than the sections', () => {
    open();
    const band = sections().querySelector('[data-home-row-band]');
    // (the members' words first, when there are any: none have loaded here)
    const kids = [...band.children].slice(-2);
    expect(kids[0].hasAttribute('data-home-row-prints')).toBe(true);
    expect(kids[1].hasAttribute('data-home-questions')).toBe(true);
    expect(band.getAttribute('class')).toContain('gap-10 sm:gap-12 lg:gap-14');
    expect(band.parentElement.getAttribute('class')).toContain('gap-20 sm:gap-24 lg:gap-28');
  });

  // 25 Dec 2026, the user: "on lg to xl screen sizes we need the home page content to take up all
  // the space available"
  it('takes the page’s whole width up to xl, then three quarters of it', () => {
    open();
    const width = sections().querySelector('[data-home-width]');
    expect(width.contains(sections().querySelector('[data-home-introduction]'))).toBe(true);
    const classes = width.className.split(' ');
    // All but 2rem a side there (the user: "add just a little more x padding"), the width every
    // page's content now has (common/PrintsHero UNDER_HERO_WIDTH; "all the other pages need to match")
    expect(classes).toEqual(expect.arrayContaining(['w-full', 'justify-self-center', 'lg:w-[calc(100%-4rem)]', 'xl:w-3/4']));
    expect(classes).not.toContain('lg:w-3/4');
    expect(width.className).toBe(`grid gap-20 sm:gap-24 lg:gap-28 ${UNDER_HERO_WIDTH}`);
  });

  it('shows Thailand’s celebration on the free banner, cropped to its words’ height', () => {
    open();
    const photo = sections().querySelector('[data-home-free-photo]');
    expect(photo.getAttribute('data-home-free-photo')).toBe('celebrate');
    expect(photo.getAttribute('data-photo-fits')).toBe('true');
    expect(photo.querySelector('img').getAttribute('class')).toContain('lg:absolute');
    // Every other page's banner keeps its photo's own height
    expect(sections().querySelector('[data-home-cta-photo]').hasAttribute('data-photo-fits')).toBe(false);
  });

  it('points to sign up signed out, to the plans and to today’s game', () => {
    open();
    expect(linkTo('Start your free map').getAttribute('href')).toBe(SIGN_UP_PAGE_URL);
    expect(linkTo('Compare plans').getAttribute('href')).toBe(PRICING_PAGE_URL);
    expect(linkTo('Compare the plans').getAttribute('href')).toBe(PRICING_PAGE_URL);
    // The plans' two buttons each end in the plane arrow (24 Dec 2026, the user's wish)
    const planButtons = [...sections().querySelectorAll('[data-home-plans-buttons] a')];
    expect(planButtons).toHaveLength(2);
    for (const link of planButtons) expect(link.lastElementChild.getAttribute('data-plane-arrow')).toBe('right');
    expect(linkTo('Guess today’s landmark').getAttribute('href')).toBe(DAILY_LANDMARK_PAGE_URL);
    expect(linkTo('Read the full FAQ').getAttribute('href')).toBe(FAQ_PAGE_URL);
    // Nothing points at the map before signing in
    expect([...sections().querySelectorAll('a')].some((a) => a.getAttribute('href') === MAP_PAGE_URL)).toBe(false);
  });

  // 23 Dec 2026, the user's wishes: one unbroken underline under the words and the arrow, and the
  // guides' link centred on a phone
  it('underlines each feature link and its arrow in one piece, the guides’ link centred on a phone', () => {
    open();
    const links = [...sections().querySelectorAll('[data-home-text-link]')];
    expect(links.length).toBeGreaterThan(0);
    for (const link of links) {
      // Inline words, not a grid of two pieces with a gap between their underlines
      expect(link.className).not.toMatch(/\b(inline-grid|grid|gap-\d)\b/);
      expect(link.className).toContain('underline');
      // The plane arrow (24 Dec 2026, the user's wish) over spaces the underline runs under
      const arrow = link.querySelector('[data-inline-plane-arrow]');
      expect(arrow.getAttribute('aria-hidden')).toBe('true');
      expect(arrow.textContent).toBe('\u00A0\u2003\u2009');
      expect(arrow.querySelector('svg[data-plane-arrow="right"]')).toBeTruthy();
      expect(link.lastChild).toBe(arrow);
    }
    const game = linkTo('Guess today’s landmark');
    expect(game.className).toContain('text-center');
    // Shown once a country guide is checked
    const guides = linkTo('Browse the country guides');
    expect(Boolean(guides)).toBe(HAS_CHECKED_COUNTRY_PAGES);
    if (HAS_CHECKED_COUNTRY_PAGES) {
      expect(guides.className.split(' ')).toEqual(expect.arrayContaining(['justify-self-center', 'text-center', 'sm:justify-self-start', 'sm:text-left']));
    }
  });

  it('opens the map signed in, and says so at the foot', () => {
    open(signedIn());
    expect(linkTo('Open map').getAttribute('href')).toBe(MAP_PAGE_URL);
    expect(linkTo('Open your map').getAttribute('href')).toBe(MAP_PAGE_URL);
    expect(h2s().at(-1)).toBe('Back to your travels');
    expect(linkTo('Start your free map')).toBeUndefined();
  });

  it('gives the plans as three tickets, each its fare class and price', async () => {
    open();
    const plans = [...sections().querySelectorAll('[data-home-plan]')];
    expect(plans.map((plan) => plan.getAttribute('data-home-plan'))).toEqual(['FREE', 'REGULAR', 'PREMIUM']);
    expect(plans.map((plan) => plan.querySelector('h3').textContent)).toEqual(['Economy', 'Business', 'First Class']);
    expect(plans[1].textContent).toContain('Fare class J');
    // The tests' browser has pounds picked, which shows once the page is in the browser
    await waitFor(() => expect(plans[1].querySelector('[data-home-plan-price]').textContent).toBe('£4.00 a month, paid yearly'));
    expect(plans[2].querySelector('[data-home-plan-price]').textContent).toBe('£5.34 a month, paid yearly');
    expect(plans[0].querySelector('[data-home-plan-price]').textContent).toBe('Free for good');
  });

  // 21 Dec 2026, the user's wish: "this section should have the banner for founders offer while its available"
  it('puts the Pricing page’s founders’ banner over the plans while places are left, with their founding prices', async () => {
    getFoundingOffer.mockResolvedValue({ founding: FOUNDING });
    open();
    const plans = sections().querySelector('[data-home-plans]');
    const banner = await waitFor(() => {
      const found = plans.querySelector('[data-founding-offer]');
      expect(found).not.toBeNull();
      return found;
    });
    expect(banner.getAttribute('data-founding-offer')).toBe('113');
    expect(banner.textContent).toContain('113 of 250 places left');
    // Over the tickets
    expect(banner.compareDocumentPosition(plans.querySelector('[data-home-plan]')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    // The paid tickets' founding prices, the usual one struck through and said to screen readers
    await waitFor(() => expect(plans.querySelector('[data-home-plan="REGULAR"] [data-home-plan-price]').textContent).toBe('£3.00 a month, paid yearly'));
    const business = plans.querySelector('[data-home-plan="REGULAR"]');
    expect(business.querySelector('s').textContent).toBe('£4.00');
    expect(business.querySelector('s').getAttribute('aria-hidden')).toBe('true');
    expect(business.textContent).toContain('or £4.49 paid monthly');
    expect(business.querySelector('[data-home-founding-price]').textContent).toBe('Founding members’ price, usually £5.99 a month or £47.99 a year');
    expect(plans.querySelector('[data-home-plan="PREMIUM"] [data-home-plan-price]').textContent).toBe('£4.00 a month, paid yearly');
    // Economy stays free, with nothing struck through
    expect(plans.querySelector('[data-home-plan="FREE"] s')).toBeNull();
  });

  it('shows no banner, and the usual prices, once the places are gone', async () => {
    getFoundingOffer.mockResolvedValue({ founding: { ...FOUNDING, left: 0 } });
    open();
    await waitFor(() => expect(getFoundingOffer).toHaveBeenCalled());
    await waitFor(() => expect(sections().querySelector('[data-home-plan="REGULAR"] [data-home-plan-price]').textContent).toBe('£4.00 a month, paid yearly'));
    expect(sections().querySelector('[data-founding-offer]')).toBeNull();
    expect(sections().querySelector('[data-home-plans] s')).toBeNull();
  });

  it('asks a few questions, every answer in the page, one open at a time', () => {
    open();
    const card = sections().querySelector('[data-home-questions]');
    const buttons = [...card.querySelectorAll('button[aria-expanded]')];
    expect(buttons.map((button) => button.textContent.trim())).toEqual(homeQuestions.items.map((item) => item.question));
    expect(buttons.every((button) => button.getAttribute('aria-expanded') === 'false')).toBe(true);
    // Closed answers are still in the page, for crawlers
    for (const { answer } of homeQuestions.items) expect(card.textContent).toContain(answer);
    // Each with its own id, starting `faq-`
    expect([...card.querySelectorAll('article')].map((item) => item.id)).toEqual(homeQuestions.items.map((item) => `faq-home-${item.id}`));
    fireEvent.click(buttons[0]);
    expect(buttons[0].getAttribute('aria-expanded')).toBe('true');
    fireEvent.click(buttons[2]);
    expect(buttons[2].getAttribute('aria-expanded')).toBe('true');
    expect(buttons[0].getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(buttons[2]);
    expect(buttons[2].getAttribute('aria-expanded')).toBe('false');
  });

  it('shows no members’ quotes while there are none', () => {
    open();
    expect(sections().querySelector('[data-home-members]')).toBeNull();
  });
});

describe('HomeQuotes', () => {
  const quote = (name, extra = {}) => ({ words: `${name}’s words about the site.`, name, from: 'Leeds', plan: 'REGULAR', agreed: '2027-01-12, by email', ...extra });

  it('shows nothing with no quotes', () => {
    const { container } = render(<HomeQuotes quotes={[]} />);
    expect(container.innerHTML).toBe('');
  });

  // The one marked for the home page first (under the top's button until 24 Dec 2026)
  it('shows up to three, the home page’s own first, with who said each and their plan', () => {
    const quotes = [quote('Ana'), quote('Ben', { home: true }), quote('Cat'), quote('Dan'), quote('Eve')];
    const { container } = render(<HomeQuotes quotes={quotes} />);
    const shown = [...container.querySelectorAll('[data-home-quote]')];
    expect(shown.map((item) => item.querySelector('[data-member-byline] span').textContent)).toEqual(['Ben from Leeds', 'Ana from Leeds', 'Cat from Leeds']);
    expect(shown[0].textContent).toContain('Business member');
    // The Pricing page's own quote card (the user's wish, 21 Dec 2026): its barcode, the tear line
    // punched at both ends and the plan's class stamp
    const card = shown[0].querySelector('[data-member-quote]');
    expect(card.className).toContain('pricing-ticket');
    expect(card.querySelector('[data-barcode]')).not.toBeNull();
    expect(card.querySelectorAll('[data-ticket-notch]')).toHaveLength(2);
    expect(card.querySelector('[data-ticket-stamp]').getAttribute('data-ticket-stamp')).toBe('J');
    expect(container.querySelector('h2').textContent).toBe('What members say');
  });

  it('shows a quote on its own (the top shows none since 24 Dec 2026)', () => {
    const { container } = render(<HomeQuotes quotes={[quote('Ana')]} />);
    expect(container.querySelectorAll('[data-home-quote]')).toHaveLength(1);
  });
});
