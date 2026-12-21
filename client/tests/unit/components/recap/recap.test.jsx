import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import RecapSlide from '@/components/recap/RecapSlide';
import RecapTag from '@/components/recap/RecapTag';
import YearRecapDialog from '@/components/recap/YearRecapDialog';
import { loadRangeRecap, loadYearRecap } from '@/utils/recap/recap';
import { drawShareCard } from '@/utils/shareCard/drawShareCard';
import { drawRecapStories } from '@/utils/recap/recapStories';

vi.mock('@/utils/recap/recap', async (importOriginal) => ({ ...(await importOriginal()), loadYearRecap: vi.fn(), loadRangeRecap: vi.fn() }));
vi.mock('@/utils/shareCard/drawShareCard', () => ({ drawShareCard: vi.fn() }));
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
    const SLIDES = ['cover', 'places', 'photos', 'stamps', 'trips', 'share'];
    const cover = (props = {}) =>
      render(<RecapSlide kind='cover' recap={recap()} map={MAP} card={null} slides={SLIDES} onGo={vi.fn()} headingRef={{ current: null }} {...props} />);

    it('stands the year over its first highlight, and says how many slides follow', () => {
      const { container } = cover();
      expect(container.querySelector('[data-recap-cover-photo]').getAttribute('src')).toBe('https://img.example/p1.webp');
      expect(container.querySelector('h3').textContent).toBe('2025');
      expect(container.textContent).toContain('Here’s 2025 on Charlie & Alex’s travels, in five slides.');
    });

    it('lists the slides to come with their words, a picture each, and goes to the one pressed', () => {
      const onGo = vi.fn();
      const { container } = cover({ onGo });
      const rows = [...container.querySelectorAll('[data-recap-go]')];
      expect(rows.map((row) => row.dataset.recapGo)).toEqual(['places', 'photos', 'stamps', 'trips', 'share']);
      expect(rows.map((row) => row.querySelector('[data-recap-row-words]').textContent)).toEqual([
        'The places2 countries on 1 continent',
        'The photos4 photos',
        'The stamps3 landmarks stamped',
        'The trips1 trip and 1 moment',
        'Share your yearA picture of it to post',
      ]);
      // Each its slide's number
      expect(rows.map((row) => row.lastElementChild.textContent)).toEqual(['2', '3', '4', '5', '6']);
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

  it('a year of moments alone', () => {
    const { container } = slide('trips', recap({ trips: [], moments: 2 }));
    expect(container.querySelector('h3').textContent).toBe('2 moments');
  });

  it('the share slide holds the share card', () => {
    const { container } = render(<RecapSlide kind='share' recap={recap()} map={MAP} card={{ title: 'x', fileName: 'x.png' }} headingRef={{ current: null }} />);
    expect(container.querySelector('h3').textContent).toBe('Share your 2025');
    expect(screen.getByText('Making your picture…')).toBeTruthy();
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
    expect(screen.getByText('Play the slideshow')).toBeTruthy();
    photos.unmount();
    slide('cover');
    expect(screen.queryByText('Play the slideshow')).toBeNull();
  });
});

describe('YearRecapDialog', () => {
  const open = (props = {}) => render(<YearRecapDialog map={MAP} year={2025} onClose={vi.fn()} {...props} />);
  const stage = () => document.querySelector('[aria-roledescription="slide"]');

  it('gathers the year, then shows its slides one at a time, with Back and Next', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open();
    expect(screen.getByText('Gathering your 2025…')).toBeTruthy();
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(loadYearRecap).toHaveBeenCalledWith('map-1', 2025);
    // cover, places, photos, stamps, trips, share
    expect(stage().getAttribute('aria-label')).toBe('1 of 6');
    // No "1 of 6" to see and no "Year" over the year (22 Dec 2026, the user's wish): the select is named for screen readers alone
    expect(screen.queryByText('1 of 6')).toBeNull();
    expect(screen.queryByText('Year')).toBeNull();
    expect(screen.getByLabelText('Year').tagName).toBe('SELECT');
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

  it('the cover’s “Coming up” goes straight to a slide, its heading focused', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    fireEvent.click(stage().querySelector('[data-recap-go="trips"]'));
    expect(stage().getAttribute('aria-label')).toBe('5 of 6');
    expect(stage().querySelector('h3').textContent).toBe('1 trip and 1 moment');
    expect(document.activeElement).toBe(stage().querySelector('h3'));
  });

  it('the arrow keys move between slides, but not from a field or button', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    fireEvent.keyDown(stage(), { key: 'ArrowRight' });
    fireEvent.keyDown(stage(), { key: 'ArrowRight' });
    expect(stage().getAttribute('aria-label')).toBe('3 of 6');
    fireEvent.keyDown(stage(), { key: 'ArrowLeft' });
    expect(stage().getAttribute('aria-label')).toBe('2 of 6');
    fireEvent.keyDown(screen.getByLabelText('Year'), { key: 'ArrowRight' });
    expect(stage().getAttribute('aria-label')).toBe('2 of 6');
    // Never past either end
    fireEvent.keyDown(stage(), { key: 'ArrowLeft' });
    fireEvent.keyDown(stage(), { key: 'ArrowLeft' });
    expect(stage().getAttribute('aria-label')).toBe('1 of 6');
  });

  // 24 Nov 2026, the user's wish: "offer both on the year card"
  it('offers the card’s map as the whole world or close up, the whole world first', async () => {
    loadYearRecap.mockResolvedValue(recap());
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    for (let i = 0; i < 5; i += 1) fireEvent.click(screen.getByText('Next'));
    expect(stage().querySelector('h3').textContent).toBe('Share your 2025');
    const world = screen.getByLabelText('Whole world');
    const close = screen.getByLabelText('Close up');
    expect(world.checked).toBe(true);
    expect(drawShareCard).toHaveBeenLastCalledWith(expect.objectContaining({ highlight: ['FR', 'IT'], mapView: 'world' }));
    fireEvent.click(close);
    expect(close.checked).toBe(true);
    expect(drawShareCard).toHaveBeenLastCalledWith(expect.objectContaining({ mapView: 'fit' }));
    fireEvent.click(world);
    expect(drawShareCard).toHaveBeenLastCalledWith(expect.objectContaining({ mapView: 'world' }));
  });

  // 10 Dec 2026, job 7: the year as stories, from its share slide
  it('offers the year as stories on its share slide, close up when the card is', async () => {
    drawRecapStories.mockReturnValue(new Promise(() => {}));
    loadYearRecap.mockResolvedValue(recap());
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    expect(document.querySelector('[data-recap-stories]')).toBeNull();
    for (let i = 0; i < 5; i += 1) fireEvent.click(screen.getByText('Next'));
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
    for (let i = 0; i < 5; i += 1) fireEvent.click(screen.getByText('Next'));
    expect(stage().querySelector('h3').textContent).toBe('Share your 2025');
    expect(screen.queryByLabelText('Close up')).toBeNull();
    expect(document.querySelector('[data-recap-map-choice]')).toBeNull();
  });

  it('ends with Done on the share slide', async () => {
    loadYearRecap.mockResolvedValue(recap({ places: [], countries: 0, newCountries: [], stamps: { count: 0, landmarks: [] }, trips: [], moments: 0 }));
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

  it('another year starts from its first slide', async () => {
    loadYearRecap.mockImplementation((mapId, year) => Promise.resolve(recap({ year })));
    open();
    await waitFor(() => expect(stage()).toBeTruthy());
    fireEvent.click(screen.getByText('Next'));
    const select = screen.getByLabelText('Year');
    expect([...select.querySelectorAll('option')].map((o) => o.value)).toEqual(['2025', '2024']);
    fireEvent.change(select, { target: { value: '2024' } });
    await waitFor(() => expect(stage()?.querySelector('h3').textContent).toBe('2024'));
    expect(loadYearRecap).toHaveBeenLastCalledWith('map-1', 2024);
    expect(stage().getAttribute('aria-label')).toBe('1 of 6');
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
    fireEvent.change(screen.getByLabelText('Year'), { target: { value: '2024' } });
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
    expect(screen.queryByLabelText('Year')).toBeNull();
    expect(screen.getByText('Since your last birthday')).toBeTruthy();
    expect(stage().querySelector('h3').textContent).toBe('Happy birthday, Charlie!');
    for (let i = 0; i < 5; i += 1) fireEvent.click(screen.getByText('Next'));
    expect(stage().querySelector('h3').textContent).toBe('Share your year');
    expect(drawShareCard).toHaveBeenLastCalledWith(expect.objectContaining({ title: 'My year at 35', fileName: 'my-planet-view-at-35.png' }));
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
});
