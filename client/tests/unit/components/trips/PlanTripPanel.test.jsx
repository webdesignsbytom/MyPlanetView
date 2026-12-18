import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useParams } from 'react-router-dom';
import PlanTripPanel from '@/components/trips/PlanTripPanel';
import { createStop } from '@/api/travelApi';
import usePlanTripPicture from '@/hooks/usePlanTripPicture';
import useLandmarks from '@/hooks/useLandmarks';

vi.mock('@/api/travelApi', () => ({ createStop: vi.fn() }));
vi.mock('@/hooks/usePlanTripPicture', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useLandmarks', () => ({ default: vi.fn() }));

// The landmarks the stop form offers (and the rows name), by place; null is every one
const LANDMARKS = { IT: [{ id: 'colosseum', name: 'Colosseum' }] };

// A place's picture, with the credit its licence asks for, and the planner's own
const MACHU_PICCHU = {
  key: 'machu-picchu',
  src: '/local-media/postcardPhotos/machu-picchu-1200.webp',
  webp: null,
  avif: null,
  alt: 'Machu Picchu',
  credit: { author: 'Draceane', licence: 'CC BY-SA 4.0', licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0', source: 'https://commons.wikimedia.org/wiki/File:Machu.jpg' },
};
const COLOSSEUM = { ...MACHU_PICCHU, key: 'colosseum', alt: 'Colosseum', credit: { ...MACHU_PICCHU.credit, author: 'Rome photographer' } };
const WORLD = { key: 'world', world: true, credit: null };
const PICTURES = { PE: MACHU_PICCHU, IT: COLOSSEUM };

// The map's own person (a solo map's one) and someone else on it
const TRAVELLERS = [
  { id: 'a', name: 'Maya', ownsMap: true },
  { id: 'b', name: 'Lena' },
];

function TripPage() {
  const { tripId } = useParams();
  return <p>Trip page {tripId}</p>;
}

const show = (props = {}) => {
  const handlers = { onCreate: vi.fn(), onClose: vi.fn(), ...props };
  const view = render(
    <MemoryRouter initialEntries={['/map']}>
      <Routes>
        <Route path='/map' element={<PlanTripPanel travellers={TRAVELLERS} {...props} {...handlers} />} />
        <Route path='/trips/:tripId' element={<TripPage />} />
      </Routes>
    </MemoryRouter>,
  );
  return { ...view, ...handlers };
};

const dialog = () => document.querySelector('[role="dialog"]');

describe('PlanTripPanel', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    usePlanTripPicture.mockImplementation((code) => (code ? PICTURES[code] || MACHU_PICCHU : WORLD));
    useLandmarks.mockImplementation((code) => ({ landmarks: code ? LANDMARKS[code] || [] : Object.values(LANDMARKS).flat() }));
  });

  // 19 Dec 2026, the user's design: "it should work a lot like the one shot container"
  it('is a dialog over the page, its picture across its top, titled “Plan a trip”, its form empty', () => {
    show();
    expect(dialog().getAttribute('aria-modal')).toBe('true');
    expect(dialog().parentElement.parentElement).toBe(document.body);
    const title = document.getElementById(dialog().getAttribute('aria-labelledby'));
    expect(title.textContent).toBe('Plan a trip');
    // The hero holds the title, under its picture
    const hero = dialog().querySelector('[data-plan-trip-hero]');
    expect(hero.contains(title)).toBe(true);
    // No place: the world, its countries in the map's pastels (19 Dec 2026, the user's wish)
    expect(hero.querySelector('[data-plan-trip-picture]').getAttribute('data-plan-trip-picture')).toBe('world');
    const world = hero.querySelector('[data-plan-trip-world]');
    expect(world.getAttribute('aria-hidden')).toBe('true');
    expect(world.querySelectorAll('path').length).toBe(7);
    expect(hero.querySelector('img')).toBeNull();
    expect(hero.querySelector('[data-plan-trip-rule]')).toBeTruthy();
    // The design's narrow card
    expect(dialog().className).toContain('max-w-md');
    // No first stop, and no credit for the map's own drawing
    expect(hero.querySelector('[data-plan-trip-first-stop]')).toBeNull();
    expect(hero.querySelector('[data-plan-trip-credit]')).toBeNull();
    expect(screen.getByText('Add its stops below, or on your trip page.')).toBeTruthy();
    // No stops yet, only the way to add one: a round plus beside the heading, as a ticket's Moments
    expect(dialog().querySelectorAll('[data-trip-stop]').length).toBe(0);
    expect(screen.getByLabelText('Add a stop').getAttribute('aria-expanded')).toBe('false');
    expect(dialog().querySelector('[data-plan-trip]')).toBeTruthy();
    expect(screen.getByLabelText(/^Title/).value).toBe('');
    expect(usePlanTripPicture).toHaveBeenCalledWith(null);
  });

  it('creates a trip with the map’s own people on it, and opens its page', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'new-trip' });
    show({ onCreate });
    // The map's own person isn't offered (they're obviously going); the others are
    expect(screen.queryByText('Maya')).toBeNull();
    expect(screen.getByText('Lena').closest('button').getAttribute('aria-pressed')).toBe('true');
    fireEvent.change(screen.getByLabelText(/^Title/), { target: { value: 'Lisbon' } });
    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('Trip page new-trip')).toBeTruthy();
    expect(onCreate).toHaveBeenCalledWith(expect.objectContaining({ title: 'Lisbon', travellerIds: ['a', 'b'] }));
    expect(createStop).not.toHaveBeenCalled();
  });

  it('goes back with Cancel, as with its close stamp and Escape', () => {
    const { onClose } = show();
    fireEvent.click(screen.getByText('Cancel'));
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByLabelText('Close'));
    expect(onClose).toHaveBeenCalledTimes(2);
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(3);
  });

  it('opens from a place’s ticket with its picture and credit, “First stop: <place>”, titled “Trip to <place>”, and gives it that first stop', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'pe-trip' });
    createStop.mockResolvedValue({ trip: {} });
    show({ planCountry: 'PE', onCreate });
    expect(usePlanTripPicture).toHaveBeenCalledWith('PE');
    const hero = dialog().querySelector('[data-plan-trip-hero]');
    expect(hero.querySelector('img').getAttribute('alt')).toBe('Machu Picchu');
    expect(hero.querySelector('[data-plan-trip-first-stop]').textContent).toBe('First stop: Peru');
    const credit = hero.querySelector('[data-plan-trip-credit]');
    expect(credit.textContent).toBe('Photo: Draceane, CC BY-SA 4.0');
    expect(credit.querySelector('a').getAttribute('href')).toBe(MACHU_PICCHU.credit.source);
    expect(screen.getByText('Add more stops below, or on your trip page.')).toBeTruthy();
    expect(screen.getByLabelText(/^Title/).value).toBe('Trip to Peru');
    // The place is its first stop in the list
    const stops = dialog().querySelectorAll('[data-trip-stop]');
    expect(stops.length).toBe(1);
    expect(stops[0].textContent).toContain('Stop 1: Peru');
    expect(screen.getByLabelText('Add a stop')).toBeTruthy();
    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('Trip page pe-trip')).toBeTruthy();
    expect(onCreate).toHaveBeenCalledWith(expect.objectContaining({ title: 'Trip to Peru' }));
    expect(createStop).toHaveBeenCalledWith('pe-trip', { countryCode: 'PE' });
  });

  it('fades its picture in once it has loaded, and shows the card’s navy until one is chosen', () => {
    usePlanTripPicture.mockReturnValue(null);
    const { rerender } = show({ planCountry: 'PE' });
    expect(dialog().querySelector('[data-plan-trip-picture] img')).toBeNull();
    usePlanTripPicture.mockReturnValue(MACHU_PICCHU);
    rerender(
      <MemoryRouter initialEntries={['/map']}>
        <Routes>
          <Route path='/map' element={<PlanTripPanel travellers={TRAVELLERS} planCountry='PE' onCreate={vi.fn()} onClose={vi.fn()} />} />
        </Routes>
      </MemoryRouter>,
    );
    const img = dialog().querySelector('[data-plan-trip-picture] img');
    expect(img.className).toContain('opacity-0');
    fireEvent.load(img);
    expect(img.className).toContain('opacity-100');
  });

  it('gives a region’s trip its country as the stop, with the region’s name as the place', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'bali-trip' });
    createStop.mockResolvedValue({ trip: {} });
    show({ planCountry: 'XB', onCreate });
    expect(screen.getByLabelText(/^Title/).value).toBe('Trip to Bali');
    expect(screen.getByText('First stop: Bali')).toBeTruthy();
    fireEvent.click(screen.getByText('Create trip'));
    await waitFor(() => expect(createStop).toHaveBeenCalledWith('bali-trip', { countryCode: 'ID', placeName: 'Bali' }));
  });

  // 19 Dec 2026, the user's wish: "you can have multiple stops in a country or stops in many countries"
  it('takes stops in many countries and several in one, moves and removes them, and saves them in order after the trip', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'tour' });
    createStop.mockResolvedValue({ trip: {} });
    show({ planCountry: 'FR', onCreate });
    const addStop = (country, { place, landmark, arrive } = {}) => {
      fireEvent.click(screen.getByLabelText('Add a stop'));
      fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: country } });
      if (landmark) fireEvent.change(screen.getByLabelText('Landmark'), { target: { value: landmark } });
      if (place) fireEvent.change(screen.getByLabelText('Town or place'), { target: { value: place } });
      if (arrive) fireEvent.change(screen.getByLabelText('Arrive'), { target: { value: arrive } });
      fireEvent.click(screen.getByText('Add stop'));
    };
    const rows = () => [...dialog().querySelectorAll('[data-trip-stop]')].map((row) => row.querySelector('p').textContent);

    addStop('FR', { place: 'Nice', arrive: '2027-05-04' });
    await waitFor(() => expect(rows().length).toBe(2));
    addStop('IT', { landmark: 'colosseum' });
    await waitFor(() => expect(rows()).toEqual(['Stop 1: France', 'Stop 2: France — Nice', 'Stop 3: Italy — Colosseum']));
    // Closing the form hands focus back to the way to add another
    await waitFor(() => expect(document.activeElement.getAttribute('aria-label')).toBe('Add a stop'));
    expect(screen.getByText('Stops (3)')).toBeTruthy();

    // Italy to the top: the ribbon and the picture follow the first stop
    const italy = dialog().querySelectorAll('[data-trip-stop]')[2];
    fireEvent.click(within(italy).getByLabelText('Move stop 3, Italy up'));
    fireEvent.click(within(dialog().querySelectorAll('[data-trip-stop]')[1]).getByLabelText('Move stop 2, Italy up'));
    expect(rows()[0]).toBe('Stop 1: Italy — Colosseum');
    expect(dialog().querySelector('[data-plan-trip-first-stop]').textContent).toBe('First stop: Italy');
    expect(usePlanTripPicture).toHaveBeenLastCalledWith('IT');
    expect(dialog().querySelector('[data-plan-trip-picture]').getAttribute('data-plan-trip-picture')).toBe('colosseum');

    // France's first stop taken off
    fireEvent.click(within(dialog().querySelectorAll('[data-trip-stop]')[1]).getByLabelText('Remove stop 2, France'));
    expect(rows()).toEqual(['Stop 1: Italy — Colosseum', 'Stop 2: France — Nice']);

    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('Trip page tour')).toBeTruthy();
    expect(createStop.mock.calls).toEqual([
      ['tour', { countryCode: 'IT', landmarkId: 'colosseum' }],
      ['tour', { countryCode: 'FR', placeName: 'Nice', arriveOn: '2027-05-04' }],
    ]);
    // The stops after the trip, never before it
    expect(onCreate.mock.invocationCallOrder[0]).toBeLessThan(createStop.mock.invocationCallOrder[0]);
  });

  it('with every stop taken off, shows the world again and makes the trip with none', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'empty' });
    show({ planCountry: 'PE', onCreate });
    fireEvent.click(screen.getByLabelText('Remove stop 1, Peru'));
    expect(dialog().querySelector('[data-plan-trip-picture]').getAttribute('data-plan-trip-picture')).toBe('world');
    expect(dialog().querySelector('[data-plan-trip-first-stop]')).toBeNull();
    await waitFor(() => expect(document.activeElement.getAttribute('aria-label')).toBe('Add a stop'));
    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('Trip page empty')).toBeTruthy();
    expect(createStop).not.toHaveBeenCalled();
  });

  it('keeps the stop form apart from the trip’s: adding a stop never makes the trip', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'nope' });
    show({ onCreate });
    fireEvent.click(screen.getByLabelText('Add a stop'));
    // The trip's buttons name its form, which holds no other form
    const tripForm = document.getElementById(screen.getByText('Create trip').closest('button').getAttribute('form'));
    expect(tripForm.tagName).toBe('FORM');
    expect(tripForm.querySelector('form')).toBeNull();
    expect(tripForm.contains(screen.getByLabelText(/^Country/))).toBe(false);
    fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: 'JP' } });
    fireEvent.click(screen.getByText('Add stop'));
    await waitFor(() => expect(dialog().querySelectorAll('[data-trip-stop]').length).toBe(1));
    expect(onCreate).not.toHaveBeenCalled();
  });

  // 19 Dec 2026, the user: "this plan form doesnt match my other form styles. like the moments form"
  it('opens its stop form as a ticket’s moment form: under the heading in a dashed box, no title strip, the plus a red cross', async () => {
    show();
    fireEvent.click(screen.getByLabelText('Add a stop'));
    const cancel = screen.getByLabelText('Cancel the new stop');
    expect(cancel.className).toContain('btn-danger');
    expect(cancel.getAttribute('aria-expanded')).toBe('true');
    const form = document.getElementById(cancel.getAttribute('aria-controls'));
    expect(form.getAttribute('aria-label')).toBe('Add a stop');
    expect(form.className).toContain('border-dashed');
    expect(form.querySelector('h3, h4')).toBeNull();
    // The form under the heading, before the list; the focus on its first field
    const section = dialog().querySelector('[data-plan-trip-stops]');
    expect(section.children[1]).toBe(form);
    await waitFor(() => expect(document.activeElement.id).toBe('plan-stop-country'));
    // The moment form's small buttons: Cancel the red, the save the navy
    expect(screen.getByText('Cancel', { selector: '[data-stop-form-buttons] button' }).className).toContain('btn-danger');
    expect(screen.getByText('Add stop').className).toContain('btn-paper');
    // The cross closes it, the focus back on the plus
    fireEvent.click(cancel);
    expect(document.getElementById(form.id)).toBeNull();
    await waitFor(() => expect(document.activeElement.getAttribute('aria-label')).toBe('Add a stop'));
  });

  it('still opens the new trip when its first stop fails', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'trip-x' });
    createStop.mockRejectedValue(new Error('offline'));
    show({ planCountry: 'JP', onCreate });
    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('Trip page trip-x')).toBeTruthy();
  });
});
