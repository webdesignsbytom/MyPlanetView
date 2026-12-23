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
const cover = () => dialog().querySelector('[data-plan-trip-picture]');
const next = () => fireEvent.click(screen.getByText('Next'));
const toStep = (n) => {
  for (let i = 0; i < n; i += 1) next();
};
const stepNow = () => dialog().querySelector('[aria-current="step"]').textContent;
const rows = () => [...dialog().querySelectorAll('[data-trip-stop]')].map((row) => row.querySelector('[data-stop-country]').textContent);

describe('PlanTripPanel', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    usePlanTripPicture.mockImplementation((code) => (code ? PICTURES[code] || MACHU_PICCHU : WORLD));
    useLandmarks.mockImplementation((code) => ({ landmarks: code ? LANDMARKS[code] || [] : Object.values(LANDMARKS).flat() }));
  });

  // 19 Dec 2026, the user's design: "it should work a lot like the one shot container"; 23 Dec 2026,
  // "Route, cover and steps": a live cover, three steps, the route first
  it('is a dialog over the page, its cover across its top, titled “Plan a trip”, on its first step with an empty route', () => {
    show();
    expect(dialog().getAttribute('aria-modal')).toBe('true');
    expect(dialog().parentElement.parentElement).toBe(document.body);
    const title = document.getElementById(dialog().getAttribute('aria-labelledby'));
    expect(title.textContent).toBe('Plan a trip');
    // The cover holds the title; no place: the world, its countries in the map's pastels
    expect(cover().contains(title)).toBe(true);
    expect(cover().getAttribute('data-plan-trip-picture')).toBe('world');
    const world = cover().querySelector('[data-plan-trip-world]');
    expect(world.getAttribute('aria-hidden')).toBe('true');
    expect(world.querySelectorAll('path').length).toBe(7);
    expect(cover().querySelector('img')).toBeNull();
    expect(cover().querySelector('[data-plan-trip-credit]')).toBeNull();
    expect(cover().querySelector('[data-plan-trip-name]').textContent).toBe('Your trip');
    expect(cover().querySelector('[data-plan-trip-facts]').textContent).toBe('');
    // The design's narrow card
    expect(dialog().className).toContain('lg:max-w-xl');
    // Three steps, the first one now; the route has Home, a way to add a stop and Home again
    expect([...dialog().querySelectorAll('[data-plan-trip-steps] li')].map((li) => li.textContent)).toEqual(['1Where', '2When', '3Name it']);
    expect(stepNow()).toBe('1Where');
    expect(dialog().querySelectorAll('[data-trip-stop]').length).toBe(0);
    expect(screen.getByText('Home')).toBeTruthy();
    expect(screen.getByText('Home again')).toBeTruthy();
    expect(screen.getByText('Add a stop').getAttribute('aria-expanded')).toBe('false');
    expect(dialog().querySelector('[data-plan-trip]')).toBeTruthy();
    expect(screen.queryByLabelText(/^Title/)).toBeNull();
    expect(usePlanTripPicture).toHaveBeenCalledWith(null);
  });

  it('moves between its steps with Next and Back, keeping what was typed, and Create trip only on the last', () => {
    show();
    expect(screen.getByText('Cancel')).toBeTruthy();
    expect(screen.queryByText('Back')).toBeNull();
    next();
    expect(stepNow()).toBe('2When');
    expect(screen.getByLabelText(/^From/)).toBeTruthy();
    expect(screen.getByText('Back')).toBeTruthy();
    expect(screen.queryByText('Create trip')).toBeNull();
    fireEvent.change(screen.getByLabelText(/^From/), { target: { value: '2027-05-04' } });
    next();
    expect(stepNow()).toBe('3Name it');
    expect(screen.getByLabelText(/^Title/)).toBeTruthy();
    expect(screen.queryByText('Next')).toBeNull();
    expect(screen.getByText('Create trip')).toBeTruthy();
    fireEvent.click(screen.getByText('Back'));
    fireEvent.click(screen.getByText('Back'));
    expect(stepNow()).toBe('1Where');
    next();
    expect(screen.getByLabelText(/^From/).value).toBe('2027-05-04');
  });

  it('fills its cover in as the trip is typed: its name, dates and days', () => {
    show({ planCountry: 'PE' });
    expect(cover().querySelector('[data-plan-trip-name]').textContent).toBe('Trip to Peru');
    expect(cover().querySelector('[data-plan-trip-facts]').textContent).toBe('');
    next();
    fireEvent.change(screen.getByLabelText(/^From/), { target: { value: '2027-05-04' } });
    fireEvent.change(screen.getByLabelText(/^To\b/), { target: { value: '2027-05-18' } });
    expect(cover().querySelector('[data-plan-trip-facts]').textContent).toBe('4 – 18 May 2027 · 15 days');
    next();
    fireEvent.change(screen.getByLabelText(/^Title/), { target: { value: 'Peru and Bolivia' } });
    expect(cover().querySelector('[data-plan-trip-name]').textContent).toBe('Peru and Bolivia');
  });

  it('creates a trip with the map’s own people on it, and opens its page', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'new-trip' });
    show({ onCreate });
    toStep(2);
    // The map's own person isn't offered (they're obviously going); the others are
    expect(screen.queryByText('Maya')).toBeNull();
    expect(screen.getByText('Lena').closest('button').getAttribute('aria-pressed')).toBe('true');
    fireEvent.change(screen.getByLabelText(/^Title/), { target: { value: 'Lisbon' } });
    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('Trip page new-trip')).toBeTruthy();
    expect(onCreate).toHaveBeenCalledWith(expect.objectContaining({ title: 'Lisbon', travellerIds: ['a', 'b'] }));
    expect(createStop).not.toHaveBeenCalled();
  });

  it('asks for a title on the last step, and sends a trip that ends before it starts back to When', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'x' });
    show({ onCreate });
    toStep(2);
    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('Give the trip a title.')).toBeTruthy();
    fireEvent.change(screen.getByLabelText(/^Title/), { target: { value: 'Backwards' } });
    fireEvent.click(screen.getByText('Back'));
    fireEvent.change(screen.getByLabelText(/^From/), { target: { value: '2027-05-18' } });
    fireEvent.change(screen.getByLabelText(/^To\b/), { target: { value: '2027-05-04' } });
    next();
    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('The trip ends before it starts.')).toBeTruthy();
    expect(stepNow()).toBe('2When');
    expect(onCreate).not.toHaveBeenCalled();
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

  it('opens from a place’s ticket with its picture and credit, titled “Trip to <place>”, and gives it that first stop', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'pe-trip' });
    createStop.mockResolvedValue({ trip: {} });
    show({ planCountry: 'PE', onCreate });
    expect(usePlanTripPicture).toHaveBeenCalledWith('PE');
    expect(cover().querySelector('img').getAttribute('alt')).toBe('Machu Picchu');
    const credit = cover().querySelector('[data-plan-trip-credit]');
    expect(credit.textContent).toBe('Photo: Draceane (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
    expect(credit.querySelector('a').getAttribute('href')).toBe(MACHU_PICCHU.credit.source);
    // The place is its first stop on the route
    const stops = dialog().querySelectorAll('[data-trip-stop]');
    expect(stops.length).toBe(1);
    expect(stops[0].textContent).toContain('Stop 1: Peru');
    expect(screen.getByText('Add a stop')).toBeTruthy();
    toStep(2);
    expect(screen.getByLabelText(/^Title/).value).toBe('Trip to Peru');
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
    expect(rows()).toEqual(['Stop 1: Bali']);
    toStep(2);
    expect(screen.getByLabelText(/^Title/).value).toBe('Trip to Bali');
    fireEvent.click(screen.getByText('Create trip'));
    await waitFor(() => expect(createStop).toHaveBeenCalledWith('bali-trip', { countryCode: 'ID', placeName: 'Bali' }));
  });

  // 19 Dec 2026, the user's wish: "you can have multiple stops in a country or stops in many countries"
  it('takes stops in many countries and several in one, moves and removes them, and saves them in order after the trip', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'tour' });
    createStop.mockResolvedValue({ trip: {} });
    show({ planCountry: 'FR', onCreate });
    const addStop = (country, { place, landmark, arrive, leave } = {}) => {
      fireEvent.click(screen.getByText('Add a stop'));
      fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: country } });
      if (landmark) fireEvent.change(screen.getByLabelText('Landmark'), { target: { value: landmark } });
      if (place) fireEvent.change(screen.getByLabelText('Town or place'), { target: { value: place } });
      if (arrive) fireEvent.change(screen.getByLabelText('Arrive'), { target: { value: arrive } });
      if (leave) fireEvent.change(screen.getByLabelText('Leave'), { target: { value: leave } });
      fireEvent.click(screen.getByText('Add stop'));
    };

    addStop('FR', { place: 'Nice', arrive: '2027-05-04', leave: '2027-05-07' });
    await waitFor(() => expect(rows().length).toBe(2));
    addStop('IT', { landmark: 'colosseum' });
    await waitFor(() => expect(rows()).toEqual(['Stop 1: France', 'Stop 2: Nice', 'Stop 3: Colosseum']));
    // A stop with both days has its ticket's stub: how many
    // and one with none has the stub too, a dash
    expect([...dialog().querySelectorAll('[data-stop-days]')].map((stub) => stub.textContent)).toEqual(['–days', '4days', '–days']);
    // Closing the form hands focus back to the way to add another
    await waitFor(() => expect(document.activeElement.textContent).toBe('Add a stop'));
    // The cover counts the stops
    expect(cover().querySelector('[data-plan-trip-facts]').textContent).toBe('');

    // Italy to the top: the picture follows the first stop
    const italy = dialog().querySelectorAll('[data-trip-stop]')[2];
    fireEvent.click(within(italy).getByLabelText('Move stop 3, Italy up'));
    fireEvent.click(within(dialog().querySelectorAll('[data-trip-stop]')[1]).getByLabelText('Move stop 2, Italy up'));
    expect(rows()[0]).toBe('Stop 1: Colosseum');
    expect(usePlanTripPicture).toHaveBeenLastCalledWith('IT');
    expect(cover().getAttribute('data-plan-trip-picture')).toBe('colosseum');

    // France's first stop taken off
    const france = dialog().querySelectorAll('[data-trip-stop]')[1];
    // The bin is in the stop's edit panel, not on its row
    expect(within(france).queryByLabelText('Remove stop 2, France')).toBeNull();
    fireEvent.click(within(france).getByLabelText('Edit stop 2, France'));
    fireEvent.click(await within(france).findByLabelText('Remove stop 2, France'));
    expect(rows()).toEqual(['Stop 1: Colosseum', 'Stop 2: Nice']);

    toStep(2);
    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('Trip page tour')).toBeTruthy();
    expect(createStop.mock.calls).toEqual([
      ['tour', { countryCode: 'IT', landmarkId: 'colosseum', arriveOn: '2027-05-07' }],
      ['tour', { countryCode: 'FR', placeName: 'Nice', arriveOn: '2027-05-04', leaveOn: '2027-05-07' }],
    ]);
    // The stops after the trip, never before it
    expect(onCreate.mock.invocationCallOrder[0]).toBeLessThan(createStop.mock.invocationCallOrder[0]);
  });

  it('starts a new stop in the country and on the day the one before it ends', async () => {
    show();
    const open = () => fireEvent.click(screen.getByText('Add a stop'));
    open();
    // The first stop has nothing before it
    expect(screen.getByLabelText('Arrive').value).toBe('');
    fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: 'FR' } });
    fireEvent.change(screen.getByLabelText('Arrive'), { target: { value: '2027-05-04' } });
    fireEvent.change(screen.getByLabelText('Leave'), { target: { value: '2027-05-07' } });
    fireEvent.click(screen.getByText('Add stop'));
    await waitFor(() => expect(rows().length).toBe(1));
    open();
    expect(screen.getByLabelText('Arrive').value).toBe('2027-05-07');
    expect(screen.getByLabelText('Leave').value).toBe('');
    // and in the same country, which can still be changed
    expect(screen.getByLabelText(/^Country/).value).toBe('FR');
  });

  it('fills the trip’s days from its first stop’s arrival and its last stop’s leaving, until they are changed by hand', async () => {
    show();
    const addStop = async (country, arrive, leave) => {
      fireEvent.click(screen.getByText('Add a stop'));
      fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: country } });
      fireEvent.change(screen.getByLabelText('Arrive'), { target: { value: arrive } });
      fireEvent.change(screen.getByLabelText('Leave'), { target: { value: leave } });
      fireEvent.click(screen.getByText('Add stop'));
      await waitFor(() => expect(screen.queryByText('Cancel the new stop')).toBeNull());
    };
    await addStop('FR', '2027-05-04', '2027-05-07');
    await addStop('IT', '2027-05-07', '2027-05-12');
    next();
    expect(screen.getByLabelText(/^From/).value).toBe('2027-05-04');
    expect(screen.getByLabelText(/^To\b/).value).toBe('2027-05-12');
    expect(cover().querySelector('[data-plan-trip-facts]').textContent).toBe('4 – 12 May 2027 · 9 days');
    // Changed by hand, the From stays; the To still follows the stops
    fireEvent.change(screen.getByLabelText(/^From/), { target: { value: '2027-05-01' } });
    fireEvent.click(screen.getByText('Back'));
    await addStop('JP', '2027-05-12', '2027-05-20');
    next();
    expect(screen.getByLabelText(/^From/).value).toBe('2027-05-01');
    expect(screen.getByLabelText(/^To\b/).value).toBe('2027-05-20');
  });

  it('shows an arrow only where a stop can move that way', async () => {
    show({ planCountry: 'FR' });
    const addStop = async (country) => {
      fireEvent.click(screen.getByText('Add a stop'));
      fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: country } });
      fireEvent.click(screen.getByText('Add stop'));
      await waitFor(() => expect(screen.queryByLabelText('Add a stop', { selector: 'section' })).toBeNull());
    };
    expect(dialog().querySelectorAll('[data-stop-move]').length).toBe(0);
    await addStop('IT');
    await addStop('JP');
    await waitFor(() => expect(dialog().querySelectorAll('[data-trip-stop]').length).toBe(3));
    const moves = () => [...dialog().querySelectorAll('[data-trip-stop]')].map((row) => [...row.querySelectorAll('[data-stop-move]')].map((b) => b.dataset.stopMove).join());
    expect(moves()).toEqual(['down', 'up,down', 'up']);
  });

  it('edits a stop in its form under it, and hands focus back to its Edit button', async () => {
    show({ planCountry: 'FR' });
    fireEvent.click(screen.getByLabelText('Edit stop 1, France'));
    const form = dialog().querySelector('[data-stop-editing]');
    expect(form.className).toContain('border-dashed');
    fireEvent.change(await within(form).findByLabelText('Town or place'), { target: { value: 'Lyon' } });
    fireEvent.click(within(form).getByText('Save stop'));
    await waitFor(() => expect(rows()).toEqual(['Stop 1: Lyon']));
    await waitFor(() => expect(document.activeElement.getAttribute('aria-label')).toBe('Edit stop 1, France'));
  });

  it('with every stop taken off, shows the world again and makes the trip with none', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'empty' });
    show({ planCountry: 'PE', onCreate });
    fireEvent.click(screen.getByLabelText('Edit stop 1, Peru'));
    fireEvent.click(await screen.findByLabelText('Remove stop 1, Peru'));
    expect(cover().getAttribute('data-plan-trip-picture')).toBe('world');
    await waitFor(() => expect(document.activeElement.textContent).toBe('Add a stop'));
    toStep(2);
    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('Trip page empty')).toBeTruthy();
    expect(createStop).not.toHaveBeenCalled();
  });

  it('keeps the stop form apart from the trip’s: adding a stop never makes the trip', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'nope' });
    show({ onCreate });
    fireEvent.click(screen.getByText('Add a stop'));
    fireEvent.change(screen.getByLabelText(/^Country/), { target: { value: 'JP' } });
    fireEvent.click(screen.getByText('Add stop'));
    await waitFor(() => expect(dialog().querySelectorAll('[data-trip-stop]').length).toBe(1));
    expect(onCreate).not.toHaveBeenCalled();
    // The trip's own form holds no other form, and the stop form isn't in it
    toStep(2);
    const tripForm = document.getElementById(screen.getByText('Create trip').closest('button').getAttribute('form'));
    expect(tripForm.tagName).toBe('FORM');
    expect(tripForm.querySelector('form')).toBeNull();
  });

  // 19 Dec 2026, the user: "this plan form doesnt match my other form styles. like the moments form"
  it('opens its stop form as a ticket’s moment form: in a dashed box on the route, no title strip, “Add a stop” a red “Cancel the new stop”', async () => {
    show();
    fireEvent.click(screen.getByText('Add a stop'));
    const cancel = screen.getByText('Cancel the new stop');
    expect(cancel.getAttribute('aria-expanded')).toBe('true');
    const form = document.getElementById(cancel.getAttribute('aria-controls'));
    expect(form.getAttribute('aria-label')).toBe('Add a stop');
    expect(form.className).toContain('border-dashed');
    expect(form.querySelector('h3, h4')).toBeNull();
    await waitFor(() => expect(document.activeElement.id).toBe('plan-stop-country'));
    // The moment form's small buttons: Cancel the red, the save the navy
    expect(screen.getByText('Cancel', { selector: '[data-stop-form-buttons] button' }).className).toContain('btn-danger');
    expect(screen.getByText('Add stop').className).toContain('btn-paper');
    // Cancelling closes it, the focus back on the way to add
    fireEvent.click(cancel);
    expect(document.getElementById(form.id)).toBeNull();
    await waitFor(() => expect(document.activeElement.textContent).toBe('Add a stop'));
  });

  it('still opens the new trip when its first stop fails', async () => {
    const onCreate = vi.fn().mockResolvedValue({ id: 'trip-x' });
    createStop.mockRejectedValue(new Error('offline'));
    show({ planCountry: 'JP', onCreate });
    toStep(2);
    fireEvent.click(screen.getByText('Create trip'));
    expect(await screen.findByText('Trip page trip-x')).toBeTruthy();
  });
});
