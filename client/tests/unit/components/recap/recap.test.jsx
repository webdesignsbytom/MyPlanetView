import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import RecapSlide from '@/components/recap/RecapSlide';
import RecapTag from '@/components/recap/RecapTag';
import YearRecapDialog from '@/components/recap/YearRecapDialog';
import { loadRangeRecap, loadYearRecap } from '@/utils/recap/recap';
import { drawTicketCard } from '@/utils/shareCard/ticketCards';
import { drawShareCard } from '@/utils/shareCard/drawShareCard';
import { drawRecapStories } from '@/utils/recap/recapStories';
import { DistanceUnitProvider } from '@/hooks/useDistanceUnit';
import useGalleryOffers from '@/hooks/useGalleryOffers';

vi.mock('@/utils/recap/recap', async (importOriginal) => ({ ...(await importOriginal()), loadYearRecap: vi.fn(), loadRangeRecap: vi.fn() }));
vi.mock('@/utils/shareCard/drawShareCard', () => ({ drawShareCard: vi.fn() }));
vi.mock('@/hooks/useGalleryOffers', () => ({ default: vi.fn(() => null) }));
vi.mock('@/components/slideshow/SlideshowOffer', () => ({ default: ({ card }) => <div data-recap-offer={card?.house ?? ''} /> }));
vi.mock('@/utils/shareCard/ticketCards', async (importOriginal) => ({ ...(await importOriginal()), drawTicketCard: vi.fn() }));
vi.mock('@/utils/recap/recapStories', () => ({ drawRecapStories: vi.fn() }));
// The slideshow stands in as what it was given: its days, its title and a way out
vi.mock('@/components/map/lazyMapPanels', async () => {
  const { createElement } = await import('react');
  return {
    Slideshow: ({ source, title, intro, titleCards, onClose }) =>
      createElement(
        'div',
        { 'data-fake-slideshow': JSON.stringify({ source, intro, titleCards }) },
        title,
        createElement('button', { type: 'button', onClick: onClose }, 'Leave the show'),
      ),
  };
});

const MAP = { id: 'map-1', name: 'Charlie & Alex’s travels', splitUk: false };

const recap = (over = {}) => ({
  year: 2025,
  years: [2025, 2024],
  places: ['FR', 'IT'],
  countries: 2,
  continents: 1,
  specialPlaces: 0,
  newCountries: ['IT'],
  photos: 4,
  videos: 0,
  topCountries: [{ countryCode: 'FR', photos: 3 }],
  highlights: [{ id: 'p1', countryCode: 'FR', thumbUrl: 'https://img.example/p1.webp', caption: 'Paris at dusk' }, { id: 'p2', countryCode: 'IT', thumbUrl: 'https://img.example/p2.webp' }],
  stamps: { count: 3, landmarks: [{ id: 'l1', name: 'Eiffel Tower', countryCode: 'FR' }, { id: 'l2', name: 'Colosseum', countryCode: 'IT' }] },
  trips: [{ id: 't1', title: 'Italian summer', startDate: '2025-07-01', endDate: '2025-07-14' }],
  moments: 1,
  ...over,
});

const slide = (kind, data = recap()) => render(<RecapSlide kind={kind} recap={data} map={MAP} card={null} headingRef={{ current: null }} />);

beforeEach(() => {
  vi.clearAllMocks();
  window.localStorage.clear();
  drawTicketCard.mockReturnValue(new Promise(() => {}));
  drawShareCard.mockReturnValue(new Promise(() => {}));
});

describe('RecapSlide', () => {
  it('the cover names the year and the map', () => {
    const { container } = slide('cover');
    expect(container.querySelector('h3').textContent).toBe('2025');
    // The map's name with no quotes (22 Dec 2026, the user's word)
    expect(container.textContent).toContain('Here’s 2025 on Charlie & Alex’s travels.');
  });

  // 22 Dec 2026, the user's pick of the design lab's "3’s dialog with 4’s tag"
  describe('the cover', () => {
    const SLIDES = ['cover', 'places', 'photos', 'stamps', 'trips', 'stats', 'share'];
    const cover = (props = {}) =>
      render(<RecapSlide kind='cover' recap={recap()} map={MAP} card={null} slides={SLIDES} onGo={vi.fn()} headingRef={{ current: null }} {...props} />);

    it('stands the year over its first highlight, and says how many slides follow', () => {
      const { container } = cover();
      expect(container.querySelector('[data-recap-cover-photo]').getAttribute('src')).toBe('https://img.example/p1.webp');
      expect(container.querySelector('h3').textContent).toBe('2025');
      expect(container.textContent).toContain('Here’s 2025 on Charlie & Alex’s travels, in six slides.');
    });

    // Our advert (docs/adverts/PLACEMENTS.md, 29 Dec 2026) isn't one of the year's slides to list
    it('leaves our advert out of the slides it lists, going to the share card by its own place', () => {
      const onGo = vi.fn();
      const { container } = cover({ slides: ['cover', 'places', 'photos', 'stamps', 'trips', 'stats', 'advert', 'share'], onGo });
      const rows = [...container.querySelectorAll('[data-recap-go]')];
      expect(rows.map((row) => row.dataset.recapGo)).toEqual(['places', 'photos', 'stamps', 'trips', 'stats', 'share']);
      expect(container.textContent).toContain('in six slides.');
      // Numbered with no gap, the advert's place not counted (2 Jan 2027, the browser test run's
      // finding 28: they went 2 to 6, then 8)
      expect(rows.map((row) => row.lastElementChild.textContent)).toEqual(['2', '3', '4', '5', '6', '7']);
      fireEvent.click(rows.at(-1).querySelector('button') || rows.at(-1));
      expect(onGo).toHaveBeenCalledWith(7);
    });

    // 2 Jan 2027, the browser test run's finding 28: 2026's list went 2, 3, 4, 6
    it('numbers a short year’s slides with no gap where the advert comes', () => {
      const onGo = vi.fn();
      const { container } = cover({ slides: ['cover', 'places', 'photos', 'stamps', 'advert', 'share'], onGo });
      const rows = [...container.querySelectorAll('[data-recap-go]')];
      expect(rows.map((row) => row.dataset.recapGo)).toEqual(['places', 'photos', 'stamps', 'share']);
      expect(rows.map((row) => row.lastElementChild.textContent)).toEqual(['2', '3', '4', '5']);
      expect(container.textContent).toContain('in four slides.');
      // The share card's row still goes to its own place, past the advert
      fireEvent.click(rows.at(-1));
      expect(onGo).toHaveBeenCalledWith(5);
    });

    it('lists the slides to come with their words, a picture each, and goes to the one pressed', () => {
      const onGo = vi.fn();
      const { container } = cover({ onGo });
      const rows = [...container.querySelectorAll('[data-recap-go]')];
      expect(rows.map((row) => row.dataset.recapGo)).toEqual(['places', 'photos', 'stamps', 'trips', 'stats', 'share']);
      expect(rows.map((row) => row.querySelector('[data-recap-row-words]').textContent)).toEqual([
        'The places2 countries on 1 continent',
        'The photos4 photos',
        'The stamps3 landmarks stamped',
        'The trips1 trip and 1 moment',
        'In numbersYour year at a glance',
        'Share your yearA picture of it to post',
      ]);
      // Each its slide's number
      expect(rows.map((row) => row.lastElementChild.textContent)).toEqual(['2', '3', '4', '5', '6', '7']);
      // The photos' row shows the second highlight, the stamps' a passport stamp
      expect(rows[1].querySelector('img').getAttribute('src')).toBe('https://img.example/p2.webp');
      expect(rows[2].querySelector('svg text')).toBeTruthy();
      fireEvent.click(rows[2]);
      expect(onGo).toHaveBeenCalledWith(3);
    });

    it('without photos it is the year alone on the navy, its rows without pictures of them', () => {
      const plain = recap({ photos: 0, highlights: [], trips: [], moments: 2 });
      const { container } = cover({ recap: plain, slides: ['cover', 'places', 'stamps', 'trips', 'share'] });
      expect(container.querySelector('[data-recap-cover-photo]')).toBeNull();
      expect(container.textContent).toContain('in four slides.');
      const trips = container.querySelector('[data-recap-go="trips"]');
      expect(trips.querySelector('[data-recap-row-words]').textContent).toBe('The moments2 moments');
      expect(trips.querySelector('img')).toBeNull();
    });

    it('with no slides after it, it lists none', () => {
      const { container } = cover({ slides: [] });
      expect(container.querySelector('[data-recap-coming-up]')).toBeNull();
    });
  });

  it('the places: counts, the new ones by name, and their posters', () => {
    const { container } = slide('places', recap({ specialPlaces: 1 }));
    expect(container.querySelector('h3').textContent).toBe('2 countries');
    expect(container.textContent).toContain('On 1 continent, and 1 special place. New this year: Italy.');
    const posters = container.querySelector('[aria-label="Posters of the places"]');
    expect([...posters.querySelectorAll('li')].map((li) => li.textContent)).toEqual(['France', 'Italy']);
  });

  it('the photos: the count, the top country and a highlight from each', () => {
    const { container } = slide('photos', recap({ videos: 1 }));
    expect(container.querySelector('h3').textContent).toBe('4 photos and 1 video');
    expect(container.textContent).toContain('Most of them in France: 3.');
    const imgs = [...container.querySelectorAll('[aria-label="A photo from each country"] img')];
    expect(imgs.map((img) => img.getAttribute('alt'))).toEqual(['Paris at dusk', 'A photo from Italy']);
  });

  it('the stamps: each landmark and how many more', () => {
    const { container } = slide('stamps');
    expect(container.querySelector('h3').textContent).toBe('3 landmarks stamped');
    expect(container.textContent).toContain('Eiffel Tower, France');
    expect(container.textContent).toContain('And 1 more.');
  });

  it('the trips and moments', () => {
    const { container } = slide('trips');
    expect(container.querySelector('h3').textContent).toBe('1 trip and 1 moment');
    expect(container.textContent).toContain('Italian summer');
    expect(container.textContent).toContain('And 1 moment on the map’s timeline.');
  });

  // 22 Dec 2026, the user's wishes: "all the header text can be smaller", "and less gap between
  // the 2 lines"
  it('each slide’s title is the smaller size, close to the line under it', () => {
    for (const kind of ['places', 'photos', 'stamps', 'trips']) {
      const { container, unmount } = slide(kind);
      const h3 = container.querySelector('h3');
      expect(h3.className).toContain('text-xl');
      expect(h3.className).toContain('sm:text-2xl');
      expect(h3.className).toContain('md:text-3xl');
      expect(h3.className).not.toContain('text-4xl');
      const head = h3.parentElement;
      if (kind === 'trips') {
        // No line under it: the trips' tickets follow at the slide's own gap; centred
        expect(head.hasAttribute('data-recap-slide-head')).toBe(false);
        expect(h3.className).toContain('text-center');
      } else {
        expect(head.hasAttribute('data-recap-slide-head')).toBe(true);
        // The places' and stamps' centred, title and line (the user's wish); the photos' beside
        // their play button
        expect(head.className).toBe(kind === 'photos' ? 'grid gap-1' : 'grid gap-1 text-center');
        expect(head.children).toHaveLength(2);
      }
      unmount();
    }
  });

  // The same day, the user's wish: the lists "redesigning to match the theme of the site better"
  it('the landmarks stamped are slim tickets, an icon for the kind of place on each stub', () => {
    const { container } = slide('stamps');
    const tickets = [...container.querySelectorAll('[data-recap-stamp-list] > li')];
    expect(tickets).toHaveLength(recap().stamps.landmarks.length);
    for (const ticket of tickets) {
      expect(ticket.className).toContain('stub-ticket stub-ticket-slim');
      expect(ticket.querySelectorAll('.stub-ticket-notch')).toHaveLength(2);
      expect(ticket.firstElementChild.getAttribute('aria-hidden')).toBe('true');
      expect(ticket.firstElementChild.querySelector('svg')).toBeTruthy();
    }
    const [first] = recap().stamps.landmarks;
    const words = tickets[0].querySelector('[data-recap-ticket-words]');
    expect(tickets[0].getAttribute('data-recap-stamp')).toBe(first.countryCode);
    // Not the passport stamps, too small there (the user's wish): icons, varied by the place
    expect(tickets.map((ticket) => ticket.getAttribute('data-recap-stamp-icon'))).toEqual(['tower', 'monument']);
    expect(words.firstElementChild.textContent).toBe(first.name);
    // The country under the name, a comma between them for screen readers
    expect(words.textContent).toBe('Eiffel Tower, France');
    expect(words.querySelector('.sr-only').textContent).toBe(', ');
  });

  // The same day, the user's wish: "can we add items for the moments as well?"
  it('the moments are tickets too, their kind’s picture on the stub, the date and country under the name', () => {
    const momentList = [
      { id: 'm1', kind: 'MEAL', title: 'Pizza in Naples', happenedOn: '2025-07-03', datePrecision: 'DAY', countryCode: 'IT' },
      { id: 'm2', kind: 'HIKE', title: 'Up Vesuvius', happenedOn: '2025-07-01', datePrecision: 'MONTH', countryCode: 'IT' },
    ];
    const { container } = slide('trips', recap({ moments: 5, momentList }));
    const tickets = [...container.querySelectorAll('[data-recap-moment-list] > li')];
    expect(tickets.map((ticket) => ticket.getAttribute('data-recap-moment'))).toEqual(['MEAL', 'HIKE']);
    for (const ticket of tickets) {
      expect(ticket.className).toContain('stub-ticket-slim');
      expect(ticket.firstElementChild.querySelector('svg')).toBeTruthy();
    }
    const words = tickets.map((ticket) => ticket.querySelector('[data-recap-ticket-words]').textContent);
    expect(words).toEqual(['Pizza in Naples, 3 Jul 2025, Italy', 'Up Vesuvius, July 2025, Italy']);
    // The rest counted under them; the trips' list stays its own
    expect(container.textContent).toContain('And 3 more on the map’s timeline.');
    expect(container.querySelector('[data-recap-trip-list]').contains(tickets[0])).toBe(false);
  });

  it('moments all listed: no line under them; none listed: the count alone', () => {
    const one = [{ id: 'm1', kind: 'SAW_OR_DID', title: 'Tram 28', happenedOn: '2025-06-01', datePrecision: 'DAY', countryCode: 'PT' }];
    const all = slide('trips', recap({ moments: 1, momentList: one }));
    expect(all.container.textContent).not.toContain('on the map’s timeline');
    all.unmount();
    const counted = slide('trips', recap({ moments: 2 }));
    expect(counted.container.querySelector('[data-recap-moment-list]')).toBeNull();
    expect(counted.container.textContent).toContain('And 2 moments on the map’s timeline.');
  });

  // The same day, the user's wish: "can we add a stats page with your yearly travel stats?"
  it('the year in numbers: a ticket each, its picture on the stub, the number big over its word', () => {
    const { container } = slide('stats');
    const h3 = container.querySelector('h3');
    expect(h3.textContent).toBe('2025 in numbers');
    expect(h3.className).toContain('text-center');
    const tickets = [...container.querySelectorAll('[data-recap-stats] > li')];
    expect(tickets.map((ticket) => ticket.getAttribute('data-recap-stat'))).toEqual(['countries', 'newCountries', 'continents', 'trips', 'days', 'photos', 'stamps', 'moments']);
    expect(tickets.map((ticket) => ticket.querySelector('[data-recap-ticket-words]').textContent)).toEqual([
      '2 countries',
      '1 new country',
      '1 continent',
      '1 trip',
      '14 days travelling',
      '4 photos',
      '3 landmarks stamped',
      '1 moment',
    ]);
    for (const ticket of tickets) {
      expect(ticket.className).toContain('stub-ticket-slim');
      expect(ticket.firstElementChild.querySelector('svg')).toBeTruthy();
      expect(ticket.querySelector('[data-recap-ticket-words] > span').className).toContain('font-travel');
    }
    // The year since a birthday
    const since = slide('stats', recap({ year: null, from: '2025-01-14', to: '2026-01-14' }));
    expect(since.container.querySelectorAll('h3')[0].textContent).toBe('Your year in numbers');
  });

  // The same day: "airports stamps, flights taken, distance travelled, one shots completed"
  it('the year in numbers has the flight log’s and the One Shots’, the distance in the map’s unit', () => {
    const flying = recap({ flights: { count: 3, distanceKm: 12485, airports: 3, airlines: 1 }, oneShots: 2 });
    const { container, unmount } = slide('stats', flying);
    const words = (key) => container.querySelector(`[data-recap-stat="${key}"] [data-recap-ticket-words]`).textContent;
    expect(words('flights')).toBe('3 flights taken');
    expect(words('airports')).toBe('3 airport stamps');
    expect(words('airlines')).toBe('1 airline');
    expect(words('oneShots')).toBe('2 One Shots completed');
    expect(words('distance')).toMatch(/^12,485 km travelled, /);
    for (const key of ['flights', 'distance', 'airports', 'airlines', 'oneShots']) {
      expect(container.querySelector(`[data-recap-stat="${key}"]`).firstElementChild.querySelector('svg')).toBeTruthy();
    }
    unmount();
    // A map shown in miles
    const miles = render(
      <DistanceUnitProvider value='miles'>
        <RecapSlide kind='stats' recap={flying} map={MAP} card={null} headingRef={{ current: null }} />
      </DistanceUnitProvider>,
    );
    expect(miles.container.querySelector('[data-recap-stat="distance"] [data-recap-ticket-words]').textContent).toMatch(/^7,758 miles travelled, /);
  });

  it('the trips are slim tickets, a route on the stub and the dates under the name', () => {
    const { container } = slide('trips');
    const tickets = [...container.querySelectorAll('[data-recap-trip-list] > li')];
    expect(tickets.map((ticket) => ticket.querySelector('[data-recap-ticket-words] > span').textContent)).toEqual(recap().trips.map((trip) => trip.title));
    for (const ticket of tickets) {
      expect(ticket.className).toContain('stub-ticket-slim');
      expect(ticket.firstElementChild.querySelector('svg')).toBeTruthy();
    }
    // A title with no list or line under it stands alone
    const alone = slide('trips', recap({ trips: [], moments: 2 }));
    expect(alone.container.querySelector('[data-recap-trip-list]')).toBeNull();
    expect(alone.container.querySelector('[data-recap-slide-head]')).toBeNull();
  });

  it('a year of moments alone', () => {
    const { container } = slide('trips', recap({ trips: [], moments: 2 }));
    expect(container.querySelector('h3').textContent).toBe('2 moments');
  });

  it('the share slide holds the share card', () => {
    const { container } = render(<RecapSlide kind='share' recap={recap()} map={MAP} card={{ title: 'x', fileName: 'x.png' }} headingRef={{ current: null }} />);
    expect(container.querySelector('h3').textContent).toBe('Share your 2025');
    expect(screen.getByText('Making your picture…')).toBeTruthy();
  });

  // 22 Dec 2026, the user's wish: no words over it, the picture on the left, the rest on the right
  it('the share slide’s heading is for screen readers only, with no words under it, and the card is split', () => {
    const headingRef = { current: null };
    const { container } = render(
      <RecapSlide kind='share' recap={recap()} map={MAP} card={{ title: 'x', fileName: 'x.png' }} closeUp={false} onCloseUp={() => {}} headingRef={headingRef} />,
    );
    const h3 = container.querySelector('h3');
    expect(h3.className).toBe('sr-only');
    expect(headingRef.current).toBe(h3);
    expect(h3.getAttribute('tabindex')).toBe('-1');
    expect(container.textContent).not.toContain('Instagram');
    expect(container.querySelector('[data-share-split]')).toBeTruthy();
    // The map's choice at the top of the right-hand side
    expect(container.querySelector('[data-share-side]').firstElementChild.hasAttribute('data-recap-map-choice')).toBe(true);
  });

  // 23 Dec 2026, the user's wish: "a button like share my map url"
  it('the share slide offers the map’s link under Share and Save, before the stories, when it can be shared', () => {
    const onShareLink = vi.fn();
    const stories = { recap: recap(), map: MAP, closeUp: false };
    drawRecapStories.mockReturnValue(new Promise(() => {}));
    const { container } = render(
      <RecapSlide kind='share' recap={recap()} map={MAP} card={{ title: 'x', fileName: 'x.png' }} stories={stories} onShareLink={onShareLink} headingRef={{ current: null }} />,
    );
    const holder = container.querySelector('[data-recap-share-link]');
    const button = holder.querySelector('button');
    expect(button.textContent).toBe('Share my map’s link');
    // The small blue one, its link icon hidden from screen readers
    expect(button.className).toContain('btn-paper');
    expect(button.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    // Straight after Share and Save, the stories after it
    expect(holder.previousElementSibling.hasAttribute('data-share-actions')).toBe(true);
    expect(holder.nextElementSibling.hasAttribute('data-recap-stories')).toBe(true);
    fireEvent.click(button);
    expect(onShareLink).toHaveBeenCalledTimes(1);
  });

  it('the share slide has no map link for those who can’t share the map', () => {
    const { container } = render(<RecapSlide kind='share' recap={recap()} map={MAP} card={{ title: 'x', fileName: 'x.png' }} headingRef={{ current: null }} />);
    expect(container.querySelector('[data-recap-share-link]')).toBeNull();
    expect(screen.queryByText('Share my map’s link')).toBeNull();
  });

  // The looks back (8 Dec 2026, the user's wish): the New Year's and a birthday's
  it('the New Year’s cover greets it', () => {
    const { container } = render(<RecapSlide kind='cover' recap={recap()} map={MAP} card={null} occasion={{ kind: 'newYear' }} headingRef={{ current: null }} />);
    expect(container.querySelector('h3').textContent).toBe('2025');
    expect(container.textContent).toContain('Happy New Year!');
    expect(container.textContent).toContain('Here’s your 2025 in travel on Charlie & Alex’s travels');
  });

  it('a birthday’s cover greets it, and its share slide is the year’s', () => {
    const since = recap({ year: null, from: '2025-01-14', to: '2026-01-14' });
    const occasion = { kind: 'birthday', age: 36, name: 'Charlie' };
    const cover = render(<RecapSlide kind='cover' recap={since} map={MAP} card={null} occasion={occasion} headingRef={{ current: null }} />);
    expect(cover.container.querySelector('h3').textContent).toBe('Happy birthday, Charlie!');
    expect(cover.container.textContent).toContain('You’re 36! Here’s your year since your last birthday on Charlie & Alex’s travels');
    cover.unmount();
    const unnamed = render(<RecapSlide kind='cover' recap={since} map={MAP} card={null} occasion={{ ...occasion, name: null }} headingRef={{ current: null }} />);
    expect(unnamed.container.querySelector('h3').textContent).toBe('Happy birthday!');
    unnamed.unmount();
    const share = render(<RecapSlide kind='share' recap={since} map={MAP} card={{ title: 'x', fileName: 'x.png' }} headingRef={{ current: null }} />);
    expect(share.container.querySelector('h3').textContent).toBe('Share your year');
  });

  it('the cover and the photos offer the slideshow, when there are photos to play', () => {
    const onPlay = vi.fn();
    const cover = render(<RecapSlide kind='cover' recap={recap()} map={MAP} card={null} onPlay={onPlay} headingRef={{ current: null }} />);
    fireEvent.click(screen.getByText('Play the slideshow'));
    expect(onPlay).toHaveBeenCalledTimes(1);
    cover.unmount();
    const photos = render(<RecapSlide kind='photos' recap={recap()} map={MAP} card={null} onPlay={onPlay} headingRef={{ current: null }} />);
    // The photos' button the cover's, its play icon and all (22 Dec 2026, the user's wish)
    const play = screen.getByText('Play the slideshow').closest('button');
    expect(play.querySelector('svg[aria-hidden="true"]')).toBeTruthy();
    expect(play.textContent).toBe('Play the slideshow');
    expect(play.parentElement.className).toBe('grid justify-items-center');
    // On a wide screen beside the title and its line, at the right, level with their middle
    const row = play.parentElement.parentElement;
    expect(row.className).toContain('md:grid-cols-[minmax(0,1fr)_auto]');
    expect(row.className).toContain('md:items-center');
    expect(row.firstElementChild.hasAttribute('data-recap-slide-head')).toBe(true);
    fireEvent.click(play);
    expect(onPlay).toHaveBeenCalledTimes(2);
    photos.unmount();
    slide('cover');
    expect(screen.queryByText('Play the slideshow')).toBeNull();
  });
});

describe('YearRecapDialog', () => {
  const open = (props = {}) => render(<YearRecapDialog map={MAP} year={2025} onClose={vi.fn()} {...props} />);
  const stage = () => document.querySelector('[aria-roledescription="slide"]');
  const yearTicket = (y) => document.querySelector(`[data-recap-year="${y}"] button`);
  const goTo = (kind) => {
    for (let i = 0; i < 10 && stage().getAttribute('data-recap-slide-kind') !== kind; i++) fireEvent.click(screen.getByText('Next'));
  };

  // 2 Jan 2027, the browser test run's finding 38 (the user: yes): a viewer's year is the owner's
  it('names the owner for a visitor, on the cover, the slides and the share card', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open({ whose: 'Riley', onShareLink: vi.fn() });
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(screen.getAllByText('Riley’s year in travel').length).toBe(2);
    expect(screen.getByText('Riley’s year at a glance')).toBeTruthy();
    expect(screen.getByText('Share Riley’s year')).toBeTruthy();
    goTo('stamps');
    expect(screen.getByText('New stamps in Riley’s passport, from the year’s photos and “Been here” ticks:')).toBeTruthy();
    goTo('share');
    expect(screen.getByText('Share this map’s link')).toBeTruthy();
    expect(screen.queryByText('Share my map’s link')).toBeNull();
    expect(document.body.textContent).not.toMatch(/\bYour year\b|\bmy map\b/);
  });

  it('keeps “your” on the map’s own people’s, and says “this map’s” with no owner’s name', async () => {
    loadYearRecap.mockResolvedValue(recap());
    const own = open({ onShareLink: vi.fn() });
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(screen.getAllByText('Your year in travel').length).toBe(2);
    goTo('share');
    expect(screen.getByText('Share my map’s link')).toBeTruthy();
    own.unmount();
    open({ whose: '' });
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(screen.getAllByText('This map’s year in travel').length).toBe(2);
  });

  // docs/adverts/PLACEMENTS.md (29 Dec 2026, the user: "i agree with 3")
  it('has our advert as a slide of its own just before the share card where the map shows them, filling the stage', async () => {
    const cardAt = vi.fn(() => ({ house: 'gift' }));
    useGalleryOffers.mockReturnValue({ every: 12, cardAt });
    loadYearRecap.mockResolvedValue(recap());
    open({ adEvery: 12 });
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(useGalleryOffers.mock.lastCall[0]).toMatchObject({ every: 12, slotKey: 'map:map-1:year', placement: 'SLIDESHOW', mapId: 'map-1', fill: true });
    // The advert isn't counted in "n of N", nor given a number (2 Jan 2027, the browser test run's finding 28)
    expect(stage().getAttribute('aria-label')).toBe('1 of 7');
    // The cover's contents: the year's own six after it, numbered 2 to 7 with no gap
    const numbers = [...stage().querySelectorAll('[data-recap-go]')].map((row) => row.lastElementChild.textContent);
    expect(numbers).toEqual(['2', '3', '4', '5', '6', '7']);
    for (let i = 0; i < 5; i++) fireEvent.click(screen.getByText('Next'));
    // The year in numbers' box, to hold the advert's against
    expect(stage().getAttribute('data-recap-slide-kind')).toBe('stats');
    const boxOf = (classes) => classes.split(' ').filter((c) => c === 'grid' || /^(md|lg):/.test(c));
    const statsBox = boxOf(stage().className);
    fireEvent.click(screen.getByText('Next'));
    expect(stage().getAttribute('data-recap-slide-kind')).toBe('advert');
    expect(stage().getAttribute('aria-label')).toBe('Advert');
    expect(stage().querySelector('[data-recap-advert] [data-recap-offer]').getAttribute('data-recap-offer')).toBe('gift');
    // The very same box as the numbers' slide
    expect(boxOf(stage().className)).toEqual(statsBox);
    // In the box every slide draws in, the gold-edged paper on a desktop (2 Jan 2027, the user's
    // "do 2" after finding 28), as the numbers' slide is; filling the stage, whose room it takes
    // (never its content's: on a phone Back and Next stay in sight), at least a strip's height on a
    // phone on its side
    const advertBox = stage().className.split(' ');
    expect(advertBox).toEqual(expect.arrayContaining(['grid', 'md:min-h-72', 'lg:paper-aged', 'lg:rounded-2xl', 'lg:border-2', 'lg:border-poster-brown', 'lg:p-6', 'min-h-0']));
    const room = document.querySelector('[data-recap-stage]').className.split(' ');
    expect(room).toEqual(expect.arrayContaining(['min-h-0', 'content-stretch', 'phone:min-h-[14.5rem]!']));
    expect(stage().querySelector('[data-recap-advert]').className).toContain('[contain:size]');
    // A travel offer in its middle, as the slideshow's stage has it (2 Jan 2027, finding 28: it sat in the top left)
    expect(stage().querySelector('[data-recap-advert]').className).toContain('place-items-center-safe');
    expect(stage().className).toContain('grid-rows-[minmax(0,1fr)]');
    // It takes the focus a slide's heading would
    expect(document.activeElement).toBe(stage().querySelector('[data-recap-advert]'));
    fireEvent.click(screen.getByText('Next'));
    expect(stage().getAttribute('data-recap-slide-kind')).toBe('share');
    // The share card is the year's seventh, the advert before it not counted
    expect(stage().getAttribute('aria-label')).toBe('7 of 7');
    useGalleryOffers.mockReturnValue(null);
  });

  it('has no advert slide where the map shows none (someone paying)', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(stage().getAttribute('aria-label')).toBe('1 of 7');
    expect(useGalleryOffers.mock.lastCall[0].every).toBe(null);
  });

  // 29 Dec 2026, the user's wish: "these two need to be made full screen on phones like we did with the others"
  it('fills a phone’s screen, square-cornered, with nothing round it', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open();
    const dialog = screen.getByRole('dialog', { name: 'Your year in travel' });
    expect(dialog.className.split(' ')).toEqual(expect.arrayContaining(['phone:rounded-none', 'phone:h-full']));
    const room = dialog.parentElement.className.split(' ');
    expect(room).toEqual(expect.arrayContaining(['nophone:px-4', 'nophone:py-6']));
    expect(room).not.toContain('p-3');
    await waitFor(() => expect(stage()).toBeTruthy());
  });

  it('gathers the year, then shows its slides one at a time, with Back and Next', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open();
    expect(screen.getByText('Gathering your 2025…')).toBeTruthy();
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(loadYearRecap).toHaveBeenCalledWith('map-1', 2025);
    // cover, places, photos, stamps, trips, numbers, share
    expect(stage().getAttribute('aria-label')).toBe('1 of 7');
    // No box round the slides on phones and tablets, so their things have the room; on a desktop
    // the box with round corners (22 Dec 2026, the user's wish)
    const boxClasses = stage().className.split(' ');
    expect(boxClasses.filter((c) => !c.startsWith('lg:')).join(' ')).not.toMatch(/border|paper-aged|\bp-\d/);
    expect(boxClasses).toEqual(expect.arrayContaining(['lg:paper-aged', 'lg:rounded-2xl', 'lg:border-2', 'lg:p-6']));
    // On a phone the stage takes the room a short slide leaves, the slide at its top, so Back and
    // Next stay at the bottom (the same day, the user's wish)
    const stageBox = document.querySelector('[data-recap-stage]');
    expect(stageBox.className).toContain('content-start md:content-stretch');
    expect(stageBox.parentElement.className).toContain('grid-rows-[auto_1fr_auto]');
    // No "1 of 6" to see and no "Year" over the year (22 Dec 2026, the user's wish): the select is named for screen readers alone
    expect(screen.queryByText('1 of 7')).toBeNull();
    expect(screen.queryByText('Year')).toBeNull();
    // The years as tickets (the same day), the one showing pressed
    expect(document.querySelector('[role="group"][aria-label="Year"] [data-recap-years]')).toBeTruthy();
    expect(yearTicket(2025).getAttribute('aria-pressed')).toBe('true');
    expect(yearTicket(2024).getAttribute('aria-pressed')).toBe('false');
    const back = screen.getByText('Back').closest('button');
    expect(back.disabled).toBe(true);
    fireEvent.click(screen.getByText('Next'));
    expect(stage().querySelector('h3').textContent).toBe('2 countries');
    // Focus goes to the new slide's heading
    expect(document.activeElement).toBe(stage().querySelector('h3'));
    expect(back.disabled).toBe(false);
    fireEvent.click(back);
    expect(stage().querySelector('h3').textContent).toBe('2025');
  });

  // 22 Dec 2026, the user's wish: the dialog keeps its size while a year loads, with the stamp loader
  it('while another year loads: the stamp loader, the years still there, Back and Next pressed in', async () => {
    let release;
    loadYearRecap.mockImplementation((_, y) =>
      y === 2025
        ? Promise.resolve(recap())
        : new Promise((resolve) => {
            release = () => resolve(recap({ year: 2024 }));
          }),
    );
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    fireEvent.click(yearTicket(2024));
    expect(document.querySelector('[data-recap-stage] [data-panel-busy]').textContent).toContain('Gathering your 2024…');
    expect(yearTicket(2025)).toBeTruthy();
    expect(yearTicket(2024).getAttribute('aria-pressed')).toBe('true');
    expect(screen.getByText('Back').closest('button').disabled).toBe(true);
    expect(screen.getByText('Next').closest('button').disabled).toBe(true);
    await act(async () => release());
    expect(stage().querySelector('h3').textContent).toBe('2024');
    expect(screen.getByText('Next').closest('button').disabled).toBe(false);
  });

  // The stage's height: still on a wide screen, each slide its own on a phone (22 Dec 2026, the
  // user's wishes: "it should stay the same size", then on phones "these ones dont need to have
  // all this empty space")
  describe('the stage’s height', () => {
    let observers;
    let height;
    let wide;
    const originals = {};
    beforeEach(() => {
      observers = [];
      height = 0;
      originals.ResizeObserver = window.ResizeObserver;
      originals.matchMedia = window.matchMedia;
      window.ResizeObserver = class {
        constructor(callback) {
          this.callback = callback;
          this.targets = [];
          observers.push(this);
        }
        observe(target) {
          this.targets.push(target);
        }
        disconnect() {}
      };
      window.matchMedia = (query) => ({ matches: query === '(min-width: 48rem)' && wide });
    });
    afterEach(() => {
      window.ResizeObserver = originals.ResizeObserver;
      window.matchMedia = originals.matchMedia;
    });
    const stageBox = () => document.querySelector('[data-recap-stage]');
    const resize = (to) => {
      height = to;
      for (const observer of observers) if (observer.targets.includes(stageBox())) observer.callback();
    };
    const openWithHeight = async () => {
      loadYearRecap.mockResolvedValue(recap());
      open();
      await waitFor(() => expect(stage()).toBeTruthy());
      Object.defineProperty(stageBox(), 'offsetHeight', { configurable: true, get: () => height });
    };

    it('on a wide screen, never shorter than the tallest it has been', async () => {
      wide = true;
      await openWithHeight();
      expect(stageBox().className).toContain('md:min-h-[max(30rem,var(--stage-tallest,0px))]');
      resize(600);
      expect(stageBox().style.getPropertyValue('--stage-tallest')).toBe('600px');
      resize(450);
      expect(stageBox().style.getPropertyValue('--stage-tallest')).toBe('600px');
      resize(700);
      expect(stageBox().style.getPropertyValue('--stage-tallest')).toBe('700px');
    });

    it('on a phone, each slide its own height; a year loading keeps the last one', async () => {
      wide = false;
      let release;
      loadYearRecap.mockImplementation((_, y) =>
        y === 2025
          ? Promise.resolve(recap())
          : new Promise((resolve) => {
              release = () => resolve(recap({ year: 2024 }));
            }),
      );
      open();
      await waitFor(() => expect(stage()).toBeTruthy());
      Object.defineProperty(stageBox(), 'offsetHeight', { configurable: true, get: () => height });
      resize(900);
      resize(400);
      // Nothing held on a phone: no tallest, no height of its own while a slide shows
      expect(stageBox().style.getPropertyValue('--stage-tallest')).toBe('');
      expect(stageBox().className).not.toMatch(/(^|\s)min-h-/);
      expect(stage().className).not.toMatch(/(^|\s)min-h-/);
      expect(stageBox().style.getPropertyValue('--stage-last')).toBe('400px');
      // A year loading holds the height it had
      fireEvent.click(yearTicket(2024));
      expect(stageBox().className).toContain('min-h-[max(18rem,var(--stage-last,0px))]');
      await act(async () => release());
      expect(stageBox().className).not.toMatch(/(^|\s)min-h-/);
    });
  });

  it('the cover’s “Coming up” goes straight to a slide, its heading focused', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    fireEvent.click(stage().querySelector('[data-recap-go="trips"]'));
    expect(stage().getAttribute('aria-label')).toBe('5 of 7');
    expect(stage().querySelector('h3').textContent).toBe('1 trip and 1 moment');
    expect(document.activeElement).toBe(stage().querySelector('h3'));
  });

  it('the arrow keys move between slides, but not from a field or button', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    fireEvent.keyDown(stage(), { key: 'ArrowRight' });
    fireEvent.keyDown(stage(), { key: 'ArrowRight' });
    expect(stage().getAttribute('aria-label')).toBe('3 of 7');
    fireEvent.keyDown(stage(), { key: 'ArrowLeft' });
    expect(stage().getAttribute('aria-label')).toBe('2 of 7');
    fireEvent.keyDown(yearTicket(2025), { key: 'ArrowRight' });
    expect(stage().getAttribute('aria-label')).toBe('2 of 7');
    // Never past either end
    fireEvent.keyDown(stage(), { key: 'ArrowLeft' });
    fireEvent.keyDown(stage(), { key: 'ArrowLeft' });
    expect(stage().getAttribute('aria-label')).toBe('1 of 7');
  });

  // 24 Nov 2026, the user's wish: "offer both on the year card"
  it('offers the card’s map as the whole world or close up, the whole world first', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    // The other slides sit at the top; the share slide fills the stage, down to its picture
    // (22 Dec 2026, the user's wish: "fill the space available")
    expect(stage().className).toContain('content-start');
    for (let i = 0; i < 6; i += 1) fireEvent.click(screen.getByText('Next'));
    expect(stage().querySelector('h3').textContent).toBe('Share your 2025');
    expect(stage().className).toContain('grid-rows-[minmax(0,1fr)]');
    expect(stage().className).not.toContain('content-start');
    expect(stage().querySelector('[data-recap-share-slide]').className).toBe('grid grid-rows-[minmax(0,1fr)]');
    expect(stage().querySelector('[data-share-picture]').className).toContain('md:content-stretch');
    const world = screen.getByLabelText('Whole world');
    const close = screen.getByLabelText('Close up');
    expect(world.checked).toBe(true);
    // In the year cover's designs, the trip stack first
    expect(drawTicketCard).toHaveBeenLastCalledWith(expect.objectContaining({ kind: 'year', design: 'yearStack', highlight: ['FR', 'IT'], mapView: 'world' }));
    fireEvent.click(close);
    expect(close.checked).toBe(true);
    expect(drawTicketCard).toHaveBeenLastCalledWith(expect.objectContaining({ mapView: 'fit' }));
    fireEvent.click(world);
    expect(drawTicketCard).toHaveBeenLastCalledWith(expect.objectContaining({ mapView: 'world' }));
  });

  // 10 Dec 2026, job 7: the year as stories, from its share slide
  it('offers the year as stories on its share slide, close up when the card is', async () => {
    drawRecapStories.mockReturnValue(new Promise(() => {}));
    loadYearRecap.mockResolvedValue(recap());
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(document.querySelector('[data-recap-stories]')).toBeNull();
    for (let i = 0; i < 6; i += 1) fireEvent.click(screen.getByText('Next'));
    expect(document.querySelector('[data-recap-stories]').getAttribute('data-recap-stories')).toBe('idle');
    fireEvent.click(screen.getByText('Make my stories'));
    await waitFor(() => expect(drawRecapStories).toHaveBeenCalledTimes(1));
    expect(drawRecapStories).toHaveBeenLastCalledWith(
      expect.objectContaining({ recap: expect.objectContaining({ year: 2025 }), map: MAP, design: null, occasion: null, closeUp: false }),
    );
    // Another choice of map starts them again
    fireEvent.click(screen.getByLabelText('Close up'));
    expect(document.querySelector('[data-recap-stories]').getAttribute('data-recap-stories')).toBe('idle');
    fireEvent.click(screen.getByText('Make my stories'));
    await waitFor(() => expect(drawRecapStories).toHaveBeenCalledTimes(2));
    expect(drawRecapStories).toHaveBeenLastCalledWith(expect.objectContaining({ closeUp: true }));
  });

  it('offers no close-up when it would show the whole world anyway', async () => {
    loadYearRecap.mockResolvedValue(recap({ places: ['US', 'JP'] }));
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    for (let i = 0; i < 6; i += 1) fireEvent.click(screen.getByText('Next'));
    expect(stage().querySelector('h3').textContent).toBe('Share your 2025');
    expect(screen.queryByLabelText('Close up')).toBeNull();
    expect(document.querySelector('[data-recap-map-choice]')).toBeNull();
  });

  it('ends with Done on the share slide', async () => {
    loadYearRecap.mockResolvedValue(recap({ places: [], countries: 0, continents: 0, newCountries: [], stamps: { count: 0, landmarks: [] }, trips: [], moments: 0 }));
    const onClose = vi.fn();
    open({ onClose });
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(stage().getAttribute('aria-label')).toBe('1 of 3');
    fireEvent.click(screen.getByText('Next'));
    fireEvent.click(screen.getByText('Next'));
    expect(screen.queryByText('Next')).toBeNull();
    fireEvent.click(screen.getByText('Done'));
    expect(onClose).toHaveBeenCalled();
  });

  it('hands its share slide the map’s link when it has one to give, and none otherwise', async () => {
    loadYearRecap.mockResolvedValue(recap({ places: [], countries: 0, continents: 0, newCountries: [], stamps: { count: 0, landmarks: [] }, trips: [], moments: 0 }));
    const onShareLink = vi.fn();
    const { unmount } = open({ onShareLink });
    await waitFor(() => expect(stage()).toBeTruthy());
    fireEvent.click(screen.getByText('Next'));
    fireEvent.click(screen.getByText('Next'));
    fireEvent.click(screen.getByText('Share my map’s link'));
    expect(onShareLink).toHaveBeenCalledTimes(1);
    unmount();
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    fireEvent.click(screen.getByText('Next'));
    fireEvent.click(screen.getByText('Next'));
    expect(stage().querySelector('[data-recap-share-slide]')).toBeTruthy();
    expect(screen.queryByText('Share my map’s link')).toBeNull();
  });

  it('another year starts from its first slide', async () => {
    loadYearRecap.mockImplementation((mapId, year) => Promise.resolve(recap({ year })));
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    fireEvent.click(screen.getByText('Next'));
    expect([...document.querySelectorAll('[data-recap-year]')].map((ticket) => ticket.dataset.recapYear)).toEqual(['2025', '2024']);
    fireEvent.click(yearTicket(2024));
    await waitFor(() => expect(stage()?.querySelector('h3').textContent).toBe('2024'));
    expect(loadYearRecap).toHaveBeenLastCalledWith('map-1', 2024);
    expect(stage().getAttribute('aria-label')).toBe('1 of 7');
  });

  it('says when a year has nothing, and when it couldn’t be loaded', async () => {
    loadYearRecap.mockResolvedValue(recap({ places: [], photos: 0, videos: 0, trips: [], moments: 0 }));
    const first = open();
    expect(await screen.findByText(/Nothing on “Charlie & Alex’s travels” for 2025 yet\..*Choose another year above\./)).toBeTruthy();
    expect(screen.queryByText('Next')).toBeNull();
    first.unmount();
    loadYearRecap.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Recaps are resting.' }));
    open();
    expect((await screen.findByText('Recaps are resting.')).getAttribute('role')).toBe('alert');
  });

  // The looks back (8 Dec 2026, the user's wish)
  it('the New Year’s opens on last year and greets it there alone', async () => {
    loadYearRecap.mockImplementation((mapId, year) => Promise.resolve(recap({ year })));
    open({ year: undefined, lookBack: { kind: 'newYear', year: 2025 } });
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(loadYearRecap).toHaveBeenCalledWith('map-1', 2025);
    expect(stage().textContent).toContain('Happy New Year!');
    expect(document.querySelector('[data-look-back]').getAttribute('data-look-back')).toBe('newYear');
    fireEvent.click(yearTicket(2024));
    await waitFor(() => expect(stage()?.querySelector('h3').textContent).toBe('2024'));
    expect(stage().textContent).not.toContain('Happy New Year!');
  });

  it('a birthday’s is the year since the last one, with no year to choose', async () => {
    loadRangeRecap.mockResolvedValue(recap({ year: null, years: undefined, from: '2025-01-14', to: '2026-01-14' }));
    open({ year: undefined, lookBack: { kind: 'birthday', from: '2025-01-14', to: '2026-01-14', age: 36, name: 'Charlie' } });
    expect(screen.getByText('Gathering your year…')).toBeTruthy();
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(loadRangeRecap).toHaveBeenCalledWith('map-1', '2025-01-14', '2026-01-14');
    expect(loadYearRecap).not.toHaveBeenCalled();
    expect(document.querySelector('[data-recap-years]')).toBeNull();
    expect(screen.getByText('Since your last birthday')).toBeTruthy();
    expect(stage().querySelector('h3').textContent).toBe('Happy birthday, Charlie!');
    for (let i = 0; i < 6; i += 1) fireEvent.click(screen.getByText('Next'));
    expect(stage().querySelector('h3').textContent).toBe('Share your year');
    expect(drawTicketCard).toHaveBeenLastCalledWith(expect.objectContaining({ title: 'My year at 35', fileName: 'my-planet-view-at-35.png' }));
  });

  it('says when nothing happened since the last birthday', async () => {
    loadRangeRecap.mockResolvedValue(recap({ year: null, places: [], photos: 0, videos: 0, trips: [], moments: 0 }));
    open({ year: undefined, lookBack: { kind: 'birthday', from: '2025-01-14', to: '2026-01-14', age: 36, name: 'Charlie' } });
    expect(await screen.findByText(/Nothing on “Charlie & Alex’s travels” since your last birthday yet\./)).toBeTruthy();
  });

  it('plays the slideshow of the recap’s days over the slides, and comes back to them', async () => {
    loadYearRecap.mockResolvedValue(recap({ from: '2025-01-01', to: '2026-01-01' }));
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    fireEvent.click(screen.getByText('Play the slideshow'));
    const show = await waitFor(() => {
      const found = document.querySelector('[data-fake-slideshow]');
      expect(found).toBeTruthy();
      return found;
    });
    expect(JSON.parse(show.getAttribute('data-fake-slideshow'))).toEqual({
      source: { mapId: 'map-1', shotFrom: '2025-01-01', shotTo: '2026-01-01' },
      intro: '2025 in travel',
      titleCards: true,
    });
    expect(show.textContent).toContain('Slideshow: 2025 in travel');
    fireEvent.click(screen.getByText('Leave the show'));
    expect(document.querySelector('[data-fake-slideshow]')).toBeNull();
    expect(stage().querySelector('h3').textContent).toBe('2025');
  });

  it('offers no slideshow for a year with no photos', async () => {
    loadYearRecap.mockResolvedValue(recap({ photos: 0, videos: 0, highlights: [] }));
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(screen.queryByText('Play the slideshow')).toBeNull();
  });
});

describe('RecapTag', () => {
  afterEach(() => {
    vi.useRealTimers();
  });

  const at = (iso) => vi.useFakeTimers({ toFake: ['Date'], now: new Date(iso) });

  it('in December offers this year’s recap once there is something, and opens it', async () => {
    at('2026-12-10T12:00:00Z');
    loadYearRecap.mockResolvedValue(recap({ year: 2026 }));
    const onOpen = vi.fn();
    const { container } = render(<RecapTag mapId='map-1' onOpen={onOpen} />);
    await waitFor(() => expect(container.querySelector('[data-recap-tag]')).toBeTruthy());
    expect(loadYearRecap).toHaveBeenCalledWith('map-1', 2026);
    expect(container.querySelector('[data-recap-tag]').getAttribute('aria-label')).toBe('Your 2026 in travel');
    // The year's first new country's stamp, and its new stamps (1 country, 3 landmarks) and photos
    expect(container.querySelector('[data-recap-tag-stamp]').getAttribute('data-recap-tag-stamp')).toBe('IT');
    expect(container.querySelector('[data-recap-tag]').textContent).toContain('4 new stamps, 4 photos');
    fireEvent.click(screen.getByText('See your year'));
    expect(onOpen).toHaveBeenCalledWith(2026);
  });

  it('with no stamp to show, it has the words alone', async () => {
    at('2026-12-10T12:00:00Z');
    loadYearRecap.mockResolvedValue(recap({ year: 2026, newCountries: [], stamps: { count: 0, landmarks: [] }, topCountries: [], photos: 0, trips: [{ id: 't1', title: 'x' }] }));
    const { container } = render(<RecapTag mapId='map-1' onOpen={() => {}} />);
    await waitFor(() => expect(container.querySelector('[data-recap-tag]')).toBeTruthy());
    expect(container.querySelector('[data-recap-tag-stamp]')).toBeNull();
    const words = container.querySelector('[data-recap-tag]').textContent;
    expect(words).toContain('Your 2026 in travel is ready.');
    expect(words).not.toMatch(/stamp|photo/);
  });

  it('in January it is last year’s', async () => {
    at('2027-01-05T12:00:00Z');
    loadYearRecap.mockResolvedValue(recap({ year: 2026 }));
    const { container } = render(<RecapTag mapId='map-1' onOpen={() => {}} />);
    await waitFor(() => expect(container.querySelector('[data-recap-tag]')).toBeTruthy());
    expect(loadYearRecap).toHaveBeenCalledWith('map-1', 2026);
  });

  it('shows nothing out of season, or for an empty year', async () => {
    at('2026-11-22T12:00:00Z');
    const out = render(<RecapTag mapId='map-1' onOpen={() => {}} />);
    expect(loadYearRecap).not.toHaveBeenCalled();
    expect(out.container.innerHTML).toBe('');
    out.unmount();
    at('2026-12-10T12:00:00Z');
    loadYearRecap.mockResolvedValue(recap({ places: [], photos: 0, videos: 0, trips: [], moments: 0 }));
    const { container } = render(<RecapTag mapId='map-1' onOpen={() => {}} />);
    await act(async () => {});
    expect(container.innerHTML).toBe('');
  });

  it('closes for the visit', async () => {
    at('2026-12-10T12:00:00Z');
    loadYearRecap.mockResolvedValue(recap({ year: 2026 }));
    const first = render(<RecapTag mapId='map-1' onOpen={() => {}} />);
    await waitFor(() => expect(first.container.querySelector('[data-recap-tag]')).toBeTruthy());
    fireEvent.click(first.container.querySelector('button[aria-label="Close: your 2026 in travel"]'));
    expect(first.container.querySelector('[data-recap-tag]')).toBeNull();
    expect(sessionStorage.getItem('mpv:recapTagClosed')).toBe('1');
    first.unmount();
    loadYearRecap.mockClear();
    render(<RecapTag mapId='map-1' onOpen={() => {}} />);
    expect(loadYearRecap).not.toHaveBeenCalled();
  });

  // 2 Jan 2027, the browser test run's finding 38 (the user: yes): a visitor reads the owner's name
  it('names the owner for a visitor, the map for one with no name, wrapping a long name', async () => {
    at('2026-12-10T12:00:00Z');
    loadYearRecap.mockResolvedValue(recap({ year: 2026 }));
    const onOpen = vi.fn();
    const riley = render(<RecapTag mapId='map-1' whose='Riley' onOpen={onOpen} />);
    await waitFor(() => expect(riley.container.querySelector('[data-recap-tag]')).toBeTruthy());
    const tag = riley.container.querySelector('[data-recap-tag]');
    expect(tag.getAttribute('aria-label')).toBe('Riley’s 2026 in travel');
    expect(tag.textContent).toContain('Riley’s 2026 in travel is ready.');
    expect(tag.textContent).not.toMatch(/\byour\b/i);
    expect(riley.container.querySelector('button[aria-label="Close: Riley’s 2026 in travel"]')).toBeTruthy();
    fireEvent.click(screen.getByText('See Riley’s year'));
    expect(onOpen).toHaveBeenCalledWith(2026);
    riley.unmount();

    const long = 'Maximilianabartholomewina';
    const named = render(<RecapTag mapId='map-1' whose={long} onOpen={() => {}} />);
    await waitFor(() => expect(named.container.querySelector('[data-recap-tag]')).toBeTruthy());
    const sentence = screen.getByText(`${long}’s 2026 in travel is ready.`);
    expect(sentence.className).toContain('[overflow-wrap:anywhere]');
    expect(sentence.parentElement.className).toContain('min-w-0');
    named.unmount();

    const nameless = render(<RecapTag mapId='map-1' whose='' onOpen={() => {}} />);
    await waitFor(() => expect(nameless.container.querySelector('[data-recap-tag]')).toBeTruthy());
    expect(nameless.container.querySelector('[data-recap-tag]').textContent).toContain('This map’s 2026 in travel is ready.');
    expect(screen.getByText('See this map’s year')).toBeTruthy();
  });
});
