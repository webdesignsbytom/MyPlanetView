import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import FlightLogDialog from '@/components/flights/FlightLogDialog';
import { addFlights, deleteFlight, getMapFlights } from '@/api/flightsApi';
import { createStop, createTrip } from '@/api/travelApi';
import { DistanceUnitProvider } from '@/hooks/useDistanceUnit';
import { clearPanelCache } from '@/utils/data/panelCache';
import { loadedAirports } from '@/utils/flights/airports';
import { keptFlightLog, preloadFlightLog } from '@/utils/flights/flightLogCache';

vi.mock('@/api/flightsApi', () => ({ getMapFlights: vi.fn(), addFlights: vi.fn(), deleteFlight: vi.fn() }));
vi.mock('@/api/travelApi', () => ({ createTrip: vi.fn(), createStop: vi.fn() }));
const AIRPORTS = vi.hoisted(() => ({
  LHR: ['London Heathrow Airport', 'London', 'GB', 51.4707, -0.4599, 'XE'],
  JFK: ['John F. Kennedy International Airport', 'New York', 'US', 40.6394, -73.7793, null],
  FCO: ['Rome Fiumicino', 'Rome', 'IT', 41.8, 12.25, null],
}));
vi.mock('@/utils/flights/airports', async (importOriginal) => ({
  ...(await importOriginal()),
  loadAirports: () => Promise.resolve(AIRPORTS),
  loadedAirports: vi.fn(() => null),
}));

const LOG = {
  flights: [{ id: 'f1', tripId: null, from: 'LHR', to: 'FCO', flownOn: '2025-07-02', carrier: 'BA', flightNumber: '548', distanceKm: 1444, source: 'MANUAL' }],
  totals: { flights: 1, distanceKm: 1444, airports: ['FCO', 'LHR'], airlines: 1, longest: null },
};
const IATA_PASS = 'M1DESMARAIS/LUC       EABC123 LHRJFKBA 0117 152J001A0025 100';

describe('FlightLogDialog', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    clearPanelCache();
    getMapFlights.mockResolvedValue(LOG);
    loadedAirports.mockReturnValue(null);
  });

  // 8 Dec 2026, the user's choice: the log, and the airports when it has flights, load behind the
  // map's loading screen
  it('opens with the log and the airports the map’s loading kept, nothing to wait for, and asks again quietly', async () => {
    await preloadFlightLog('m1');
    loadedAirports.mockReturnValue(AIRPORTS);
    getMapFlights.mockRejectedValue(new Error('offline'));
    render(<FlightLogDialog mapId='m1' canEdit canAdd onClose={vi.fn()} />);
    expect(screen.queryByText('Loading your flights…')).toBeNull();
    expect(screen.getByText('LHR → FCO · BA 548')).toBeTruthy();
    expect(document.querySelectorAll('[data-airport-stamps] li')).toHaveLength(2);
    expect(screen.getByRole('button', { name: 'Add flights' }).disabled).toBe(false);
    await waitFor(() => expect(getMapFlights).toHaveBeenCalledTimes(2));
    // Asking again quietly failed: the kept log stays, and nothing is said
    await Promise.resolve();
    expect(screen.queryByText('Your flight log couldn’t be loaded.')).toBeNull();
    expect(screen.getByText('LHR → FCO · BA 548')).toBeTruthy();
  });

  it('says why the log couldn’t be loaded when none was kept', async () => {
    getMapFlights.mockRejectedValue(new Error('offline'));
    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    expect(screen.getByText('Loading your flights…')).toBeTruthy();
    expect(await screen.findByText('Your flight log couldn’t be loaded.')).toBeTruthy();
  });

  // 22 Dec 2026, the user's wish: "it needs one of the custom loading containers we use on other panels"
  it('shows the stamp loader in a card’s shape with the plane while the log loads', async () => {
    let answer;
    getMapFlights.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    const loading = document.querySelector('[data-panel-busy]');
    expect(loading.getAttribute('role')).toBe('status');
    expect(loading.getAttribute('data-shape')).toBe('card');
    expect(loading.textContent).toContain('Loading your flights…');
    expect(loading.querySelector('svg')).toBeTruthy();
    answer(LOG);
    expect(await screen.findByText('LHR → FCO · BA 548')).toBeTruthy();
    expect(document.querySelector('[data-panel-busy]')).toBeNull();
  });

  it('shows the log’s numbers, the airports as stamps, and each flight', async () => {
    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    expect(await screen.findByText('LHR → FCO · BA 548')).toBeTruthy();
    expect(document.querySelectorAll('[data-airport-stamps] li')).toHaveLength(2);
    expect(screen.getByText(/2 Jul 2025 · London to Rome/)).toBeTruthy();
    // A viewer can't add or delete
    expect(screen.queryByRole('button', { name: 'Add flights' })).toBeNull();
    expect(document.querySelector('[data-flight-delete]')).toBeNull();
  });

  // 25 Nov 2026, the user's wishes: each section folds under an arrow on the far right, kept for
  // the visit; the list is "Flights taken"; the stamps have more style (AirportStamp). The flights
  // still fold as boarding passes (22 Dec 2026, the user's wish: "collapsable like the travel stamps")
  it('folds the airports and the flights taken away, and remembers it for the visit', async () => {
    sessionStorage.clear();
    const { unmount } = render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    await screen.findByText('LHR → FCO · BA 548');
    const airports = screen.getByRole('button', { name: 'Airports collected' });
    const flights = screen.getByRole('button', { name: 'Flights taken' });
    expect(airports.getAttribute('aria-expanded')).toBe('true');
    expect(flights.getAttribute('aria-expanded')).toBe('true');
    // The name, then the arrow last, on the far right of its button
    expect(airports.lastElementChild.tagName.toLowerCase()).toBe('svg');
    expect(airports.className).toContain('grid-cols-[minmax(0,1fr)_auto]');
    expect(flights.lastElementChild.tagName.toLowerCase()).toBe('svg');
    // Up to close, down to open (27 Nov 2026, the user's wish)
    expect(flights.querySelector('svg').getAttribute('class')).toContain('rotate-180');

    fireEvent.click(flights);
    expect(flights.getAttribute('aria-expanded')).toBe('false');
    expect(flights.querySelector('svg').getAttribute('class')).not.toContain('rotate-');
    expect(document.getElementById(flights.getAttribute('aria-controls')).hidden).toBe(true);
    expect(document.querySelector('[data-flight-passes]').closest('[hidden]')).toBeTruthy();
    expect(document.getElementById(airports.getAttribute('aria-controls')).hidden).toBe(false);
    expect(JSON.parse(sessionStorage.getItem('mpv:flightLogClosed'))).toEqual(['flights']);
    unmount();

    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    await screen.findByText('LHR → FCO · BA 548');
    const again = screen.getByRole('button', { name: 'Flights taken' });
    expect(again.getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(again);
    expect(again.getAttribute('aria-expanded')).toBe('true');
    expect(sessionStorage.getItem('mpv:flightLogClosed')).toBeNull();
  });

  it('puts the plus just after “Flights taken”, the arrow still last, and opens the folded flights to add', async () => {
    sessionStorage.setItem('mpv:flightLogClosed', JSON.stringify(['flights']));
    loadedAirports.mockReturnValue(AIRPORTS);
    render(<FlightLogDialog mapId='m1' canEdit canAdd onSetVisit={vi.fn()} onClose={vi.fn()} />);
    const flights = screen.getByRole('button', { name: 'Flights taken' });
    const plus = screen.getByRole('button', { name: 'Add flights' });
    // On the heading's row, after the folding button, not inside it
    const row = document.querySelector('[data-flight-add]');
    expect(row.contains(flights) && row.contains(plus)).toBe(true);
    expect(flights.contains(plus)).toBe(false);
    // The row's columns: the name, the plus, the rest, the arrow; the button spans them all
    expect(row.className).toContain('grid-cols-[auto_auto_minmax(0,1fr)_auto]');
    expect(flights.className).toContain('grid-cols-subgrid');
    expect(flights.firstElementChild.className).toContain('col-start-1');
    expect(flights.lastElementChild.getAttribute('class')).toContain('col-start-4');
    expect(plus.parentElement.className).toContain('col-start-2');
    expect(flights.getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(plus);
    expect(flights.getAttribute('aria-expanded')).toBe('true');
    expect(document.querySelector('[data-flight-sources]')).toBeTruthy();
    expect(document.querySelector('[data-flight-sources]').closest('[hidden]')).toBeNull();
    sessionStorage.clear();
  });

  // 22 Dec 2026, the user's pick from the design lab: the numbers, then the flights, then the airports
  it('puts the flights taken between the numbers and the airports collected', async () => {
    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    await screen.findByText('LHR → FCO · BA 548');
    const order = [
      document.querySelector('[data-flight-totals]'),
      document.querySelector('[data-flight-section="flights"]'),
      document.querySelector('[data-flight-section="airports"]'),
    ];
    expect(order[0].compareDocumentPosition(order[1]) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(order[1].compareDocumentPosition(order[2]) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  // 22 Dec 2026, the user's pick from the design lab ("the flights taken section from number 3")
  it('draws each flight as a boarding pass, and says it in words', async () => {
    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    await screen.findByText('LHR → FCO · BA 548');
    const pass = document.querySelector('[data-flight="LHR-FCO"]');
    expect(pass.tagName).toBe('LI');
    expect(pass.className).toContain('rounded-xl');
    // The stub: its flight and day, behind a dashed perforation punched top and bottom
    const stub = pass.querySelector('[data-flight-stub]');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.className).toContain('border-dashed');
    expect([...stub.children].map((part) => part.textContent)).toEqual(['Flight', 'BA 548', '2 Jul 2025']);
    expect(pass.querySelectorAll('.stub-ticket-notch')).toHaveLength(2);
    // The codes large with their cities, a plane between them with the distance
    const route = pass.querySelector('[data-flight-route]');
    expect(route.getAttribute('aria-hidden')).toBe('true');
    expect(route.textContent).toBe('LHRLondon1,444 kmFCORome');
    expect(route.querySelector('svg')).toBeTruthy();
    // In words, for screen readers
    expect(pass.querySelector('.sr-only').textContent).toBe('LHR → FCO · BA 548 2 Jul 2025 · London to Rome · 1,444 km');
  });

  it('says “Flown” on the stub of a flight with no airline or number', async () => {
    getMapFlights.mockResolvedValue({ ...LOG, flights: [{ ...LOG.flights[0], carrier: null, flightNumber: null }] });
    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    expect(await screen.findByText('LHR → FCO')).toBeTruthy();
    const stub = document.querySelector('[data-flight-stub]');
    expect([...stub.children].map((part) => part.textContent)).toEqual(['Flown', '2 Jul 2025']);
  });

  it('says there are no flights yet, with no passes', async () => {
    getMapFlights.mockResolvedValue({ flights: [], totals: { flights: 0, distanceKm: 0, airports: [], airlines: 0, longest: null } });
    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    expect(await screen.findByText(/^No flights yet/)).toBeTruthy();
    expect(document.querySelector('[data-flight-passes]')).toBeNull();
    expect(screen.queryByRole('button', { name: 'Airports collected' })).toBeNull();
  });

  it('draws each airport as a stamp with its city and first day flown, and says so in words', async () => {
    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    await screen.findByText('LHR → FCO · BA 548');
    const items = [...document.querySelectorAll('[data-airport-stamps] li')];
    const rome = items.find((li) => li.textContent.includes('Rome Fiumicino'));
    expect(rome.querySelector('svg[data-airport-stamp]').getAttribute('aria-hidden')).toBe('true');
    expect([...rome.querySelectorAll('textPath')].map((t) => t.textContent)).toEqual(['ROME', '2 JUL 2025 • ITALIA']);
    expect(rome.querySelector('.sr-only').textContent).toBe('Rome Fiumicino (FCO), first flown 2 Jul 2025');
  });

  // 22 Dec 2026, the user's pick from the design lab ("the stats section from number 3"): the
  // numbers as ticket stubs, a dashed line inside a fine gold edge (the statistics' tiles until then)
  it('shows its numbers as four ticket stubs', async () => {
    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    await screen.findByText('LHR → FCO · BA 548');
    const totals = document.querySelector('[data-flight-totals]');
    expect(totals.tagName).toBe('DL');
    expect(totals.className).toContain('sm:grid-cols-4');
    const tiles = [...totals.children];
    expect(tiles.map((tile) => tile.querySelector('dt').textContent)).toEqual(['Flights', 'Flown', 'Airports', 'Airlines']);
    for (const tile of tiles) {
      expect(tile.hasAttribute('data-flight-total')).toBe(true);
      expect(tile.className).toContain('rounded-xl');
      expect(tile.className).toContain('outline-dashed');
      expect(tile.className).not.toContain('border-dashed');
    }
    expect(tiles.map((tile) => tile.querySelector('dd').textContent)).toEqual(['1', '1,444 km', '2', '1']);
  });

  // 24 Nov 2026, the user's wish: what the distance is like; 15 Dec 2026: in the map's unit alone
  it('says what the distance flown is like, in kilometres alone', async () => {
    render(<FlightLogDialog mapId='m1' onClose={vi.fn()} />);
    const flown = (await screen.findByText('Flown')).parentElement;
    expect([...flown.querySelectorAll('dd')].map((d) => d.textContent)).toEqual(['1,444 km', 'About as far as London to Rome']);
    expect(screen.getByText(/2 Jul 2025 · London to Rome · 1,444 km$/)).toBeTruthy();
    expect(document.body.textContent).not.toContain('miles');
  });

  it('writes miles alone on a map shown in miles', async () => {
    render(
      <DistanceUnitProvider value='miles'>
        <FlightLogDialog mapId='m1' onClose={vi.fn()} />
      </DistanceUnitProvider>,
    );
    const flown = (await screen.findByText('Flown')).parentElement;
    expect(flown.querySelector('dd').textContent).toBe('897 miles');
    expect(screen.getByText(/2 Jul 2025 · London to Rome · 897 miles$/)).toBeTruthy();
    expect(document.querySelector('[data-flight-totals]').textContent).not.toContain('km');
  });

  // 15 Dec 2026, the user's wish: adding flights was badly designed
  it('opens three ways in from a plus on its heading, a red cross in its place to close them', async () => {
    loadedAirports.mockReturnValue(AIRPORTS);
    render(<FlightLogDialog mapId='m1' canEdit canAdd onSetVisit={vi.fn()} onClose={vi.fn()} />);
    const plus = await screen.findByRole('button', { name: 'Add flights' });
    expect(plus.className).toContain('rounded-full');
    expect(plus.getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(plus);
    const cross = screen.getByLabelText('Stop adding flights');
    expect(cross.getAttribute('aria-expanded')).toBe('true');
    expect(cross.className).toContain('btn-danger');
    const sources = document.querySelector('[data-flight-sources]');
    expect(sources.className).toContain('sm:grid-cols-3');
    expect([...sources.children].map((card) => card.getAttribute('data-flight-source'))).toEqual(['scan', 'paste', 'type']);
    // The scan card is the file picker itself; the others open their part, one at a time
    const scan = sources.querySelector('[data-flight-source="scan"]');
    expect(scan.tagName).toBe('LABEL');
    expect(scan.querySelector('input[type="file"][data-boarding-pass-file]')).toBeTruthy();
    expect(document.querySelector('[data-flight-source-part]')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Paste its text' }));
    expect(document.querySelector('[data-flight-source-part]').getAttribute('data-flight-source-part')).toBe('paste');
    fireEvent.click(screen.getByRole('button', { name: 'Type a flight in' }));
    expect(document.querySelector('[data-flight-source-part]').getAttribute('data-flight-source-part')).toBe('type');
    expect(screen.getByRole('button', { name: 'Paste its text' }).getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(cross);
    expect(document.querySelector('[data-flight-sources]')).toBeNull();
    expect(screen.getByRole('button', { name: 'Add flights' })).toBeTruthy();
  });

  it('gives each flight a red bin to delete it, named for the flight', async () => {
    render(<FlightLogDialog mapId='m1' canEdit canAdd onClose={vi.fn()} />);
    await screen.findByText('LHR → FCO · BA 548');
    const bin = document.querySelector('[data-flight-delete]');
    expect(bin.getAttribute('aria-label')).toBe('Delete the flight LHR to FCO, 2 Jul 2025');
    expect(bin.textContent).toBe('');
    expect(bin.querySelector('svg')).toBeTruthy();
    expect(bin.className).toContain('btn-danger');
    expect(bin.className).toContain('rounded-full');
  });

  it('asks an unverified editor to verify first', async () => {
    render(<FlightLogDialog mapId='m1' canEdit onClose={vi.fn()} />);
    expect(await screen.findByText('Verify your email address to add flights.')).toBeTruthy();
  });

  it('reads a pasted boarding pass, makes the trip and marks the countries', async () => {
    createTrip.mockResolvedValue({ trip: { id: 'trip-new' } });
    createStop.mockResolvedValue({});
    addFlights.mockResolvedValue({ flights: [{ id: 'f2' }], skipped: 0 });
    const onSetVisit = vi.fn().mockResolvedValue({});
    const onChanged = vi.fn();
    render(<FlightLogDialog mapId='m1' canEdit canAdd visitsByCode={{ GB: 'LIVED' }} onSetVisit={onSetVisit} onChanged={onChanged} onClose={vi.fn()} />);
    fireEvent.click(await screen.findByRole('button', { name: 'Add flights' }));
    fireEvent.click(await screen.findByRole('button', { name: 'Paste its text' }));
    fireEvent.change(screen.getByLabelText(/The barcode’s text/), { target: { value: IATA_PASS } });
    fireEvent.click(screen.getByText('Read it'));

    // The plane arrow between the airports, "to" in words (24 Dec 2026, the user's wish)
    await waitFor(() => expect(document.querySelector('[data-flight-leg]')?.textContent).toMatch(/London \(LHR\) to New York \(JFK\) · BA 117/));
    expect(document.querySelector('[data-flight-leg] svg[data-plane-arrow="right"]')).toBeTruthy();
    expect(screen.getByLabelText(/United Kingdom/).disabled).toBe(true);
    expect(screen.getByLabelText(/United States/).checked).toBe(true);
    expect(screen.getByLabelText('Its title').value).toBe('Trip to New York');
    fireEvent.click(screen.getByText('Save to my flight log'));

    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(createTrip).toHaveBeenCalledWith('m1', expect.objectContaining({ title: 'Trip to New York' }));
    expect(createStop).toHaveBeenCalledWith('trip-new', { countryCode: 'US', placeName: 'New York' });
    expect(addFlights).toHaveBeenCalledWith('m1', expect.objectContaining({ source: 'BOARDING_PASS', tripId: 'trip-new' }));
    expect(await screen.findByText(/1 flight added/)).toBeTruthy();
  });

  it('says when pasted text isn’t a boarding pass, and when an airport is unknown', async () => {
    render(<FlightLogDialog mapId='m1' canEdit canAdd onSetVisit={vi.fn()} onClose={vi.fn()} />);
    fireEvent.click(await screen.findByRole('button', { name: 'Add flights' }));
    fireEvent.click(await screen.findByRole('button', { name: 'Paste its text' }));
    fireEvent.change(screen.getByLabelText(/The barcode’s text/), { target: { value: 'hello' } });
    fireEvent.click(screen.getByText('Read it'));
    expect(await screen.findByText(/That isn’t a boarding pass’s barcode/)).toBeTruthy();
    fireEvent.change(screen.getByLabelText(/The barcode’s text/), { target: { value: IATA_PASS.replace('LHRJFK', 'LHRQQQ') } });
    fireEvent.click(screen.getByText('Read it'));
    expect(await screen.findByText(/We don’t know the airport QQQ/)).toBeTruthy();
    expect(screen.getByText('Save to my flight log').closest('button').disabled).toBe(true);
  });

  it('takes a typed flight, and deletes one for an editor', async () => {
    deleteFlight.mockResolvedValue({ deleted: true });
    render(<FlightLogDialog mapId='m1' canEdit canAdd onSetVisit={vi.fn()} onClose={vi.fn()} />);
    fireEvent.click(await screen.findByRole('button', { name: 'Add flights' }));
    fireEvent.click(await screen.findByRole('button', { name: 'Type a flight in' }));
    fireEvent.change(screen.getByLabelText('From (airport code)'), { target: { value: 'lhr' } });
    fireEvent.change(screen.getByLabelText('To (airport code)'), { target: { value: 'QQQ' } });
    fireEvent.click(screen.getByText('Add this flight'));
    expect(await screen.findByText(/Give two different airports/)).toBeTruthy();
    fireEvent.change(screen.getByLabelText('To (airport code)'), { target: { value: 'jfk' } });
    fireEvent.click(screen.getByText('Add this flight'));
    expect(await screen.findByText('Give the day of the flight.')).toBeTruthy();
    fireEvent.change(screen.getByLabelText('Day'), { target: { value: '2026-06-01' } });
    fireEvent.click(screen.getByText('Add this flight'));
    await waitFor(() => expect(document.querySelector('[data-flight-leg]')?.textContent).toMatch(/London \(LHR\) to New York \(JFK\)/));
    expect(document.querySelector('[data-flight-leg]').textContent).toMatch(/^1 Jun 2026 · London/);
    // The flight read has a red bin too
    expect(screen.getByLabelText('Remove the flight LHR to JFK').className).toContain('btn-danger');
    fireEvent.click(screen.getByText('Start again'));
    expect(document.querySelector('[data-flight-sources]')).toBeTruthy();
    fireEvent.click(screen.getByLabelText('Stop adding flights'));
    getMapFlights.mockResolvedValue({ flights: [], totals: { flights: 0, distanceKm: 0, airports: [], airlines: 0, longest: null } });
    fireEvent.click(screen.getByLabelText('Delete the flight LHR to FCO, 2 Jul 2025'));
    await waitFor(() => expect(deleteFlight).toHaveBeenCalledWith('f1'));
    // The log as it now is, kept for next time
    await waitFor(() => expect(keptFlightLog('m1').flights).toEqual([]));
  });
});
