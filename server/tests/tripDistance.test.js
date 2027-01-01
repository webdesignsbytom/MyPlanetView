// The distance travelled, one rule for every page (src/utils/tripDistance.js; 2 Jan 2027, the
// user: "all stats should match and be correct"): the completed trips' routes from home and back,
// the flight log's flights, each journey once, and home and back to the places no trip or flight
// reached; the year in travel takes the parts whose days fall in its range. Pure.
import { describe, expect, it } from 'vitest';
import { distanceTravelledKm, stopSpot, townPosition, travelJourneys, tripPlaces } from '../src/utils/tripDistance.js';
import { distanceKm } from '../src/utils/distance.js';

const LONDON = { latitude: 51.5074, longitude: -0.1278 };
const PARIS = { latitude: 48.8566, longitude: 2.3522 };
const ROME = { latitude: 41.9028, longitude: 12.4964 };
const SYDNEY = { latitude: -33.8688, longitude: 151.2093 };
const TASMANIA = { latitude: -42, longitude: 146.5 };
const TOKYO = { latitude: 35.6762, longitude: 139.6503 };
const KANSAS = { latitude: 39.8, longitude: -98.6 };
const PORTUGAL = { latitude: 39.6, longitude: -8 };
// Each place's pin, as placePositions gives them
const positions = new Map([
  ['GB', LONDON],
  ['XE', { latitude: 52.5, longitude: -1.5 }],
  ['FR', PARIS],
  ['IT', ROME],
  ['AU', SYDNEY],
  ['XT', TASMANIA],
  ['JP', TOKYO],
  ['US', KANSAS],
  ['PT', PORTUGAL],
]);

const stop = (position, countryCode, more = {}) => ({ position, countryCode, landmark: null, placeName: null, arriveOn: null, leaveOn: null, ...more });
const trip = (stops, more = {}) => ({ id: 'trip-1', startDate: '2025-06-01', endDate: '2025-06-20', stops, ...more });
const flight = (fromAirport, toAirport, distance, more = {}) => ({ id: `${fromAirport}-${toAirport}`, tripId: null, flownOn: '2025-06-01', fromAirport, toAirport, distanceKm: distance, ...more });
const km = (input, range = null) => distanceTravelledKm({ positions, homeCountryCode: null, trips: [], flights: [], visits: [], ...input }, range);
const between = (value, low, high) => {
  expect(value).toBeGreaterThanOrEqual(low);
  expect(value).toBeLessThanOrEqual(high);
};
const YEAR_2025 = { from: '2025-01-01', to: '2026-01-01' };

describe('where a stop is', () => {
  const tower = { latitude: 38.6916, longitude: -9.216 };

  it('its own spot first, then its landmark, then the town it names, else nothing exact', () => {
    const spot = { latitude: 38.7975, longitude: -9.3904 };
    expect(stopSpot(stop(0, 'PT', { ...spot, landmark: tower, placeName: 'Lisbon' }))).toEqual(spot);
    expect(stopSpot(stop(0, 'PT', { landmark: tower, placeName: 'Lisbon' }))).toEqual(tower);
    // A landmark by its id, as some rows carry it
    expect(stopSpot(stop(0, 'PT', { landmarkId: 'l1', placeName: 'Lisbon' }), new Map([['l1', tower]]))).toEqual(tower);
    expect(stopSpot(stop(0, 'PT', { placeName: 'Lisbon' }))).toEqual(townPosition('PT', 'Lisbon'));
    expect(stopSpot(stop(0, 'PT', { placeName: 'Somewhere small' }))).toBeNull();
    // Half a spot isn't one
    expect(stopSpot(stop(0, 'PT', { latitude: 38.8, placeName: 'Lisbon' }))).toEqual(townPosition('PT', 'Lisbon'));
  });

  it('finds a town among its place’s capitals and airports’ cities, accents and case aside', () => {
    expect(townPosition('PT', 'Lisbon')).toMatchObject({ latitude: expect.any(Number), longitude: expect.any(Number) });
    expect(townPosition('PT', ' lisbon ')).toEqual(townPosition('PT', 'Lisbon'));
    expect(townPosition('BR', 'Sao Paulo')).toEqual(townPosition('BR', 'São Paulo'));
    // "Nice, Alpes-Maritimes" is Nice; Milan by its airport's name (Malpensa's city is Ferno)
    expect(townPosition('FR', 'Nice, Alpes-Maritimes')).toEqual(townPosition('FR', 'Nice'));
    expect(townPosition('IT', 'Milan')).not.toBeNull();
    // Only in its own place, and nothing without a name
    expect(townPosition('ES', 'Porto')).toBeNull();
    expect(townPosition('PT', null)).toBeNull();
  });

  it('a stop with no spot is at its place’s pin, but passed over when the trip has a spot in that place', () => {
    const lisbon = townPosition('PT', 'Lisbon');
    const porto = townPosition('PT', 'Porto');
    const places = tripPlaces(trip([stop(2, 'PT', { placeName: 'Porto' }), stop(0, 'FR'), stop(1, 'PT', { placeName: 'Lisbon' }), stop(3, 'PT', { placeName: 'Sintra-ish' })]), positions);
    // In order by position; France at its pin; the unknown Portuguese town passed over
    expect(places.map((p) => [p.code, p.at])).toEqual([
      ['FR', PARIS],
      ['PT', lisbon],
      ['PT', porto],
    ]);
  });
});

describe('a trip’s route', () => {
  const lisbon = townPosition('PT', 'Lisbon');
  const porto = townPosition('PT', 'Porto');
  const byTrain = trip([stop(0, 'PT', { placeName: 'Lisbon' }), stop(1, 'PT', { placeName: 'Porto' })]);

  // 1 Jan 2027, the browser test run's finding 36: "Portugal by train" sat on Portugal's pin
  it('goes stop to stop with no home: Lisbon to Porto is about 275 km', () => {
    expect(km({ trips: [byTrain] })).toBe(Math.round(distanceKm(lisbon, porto)));
    between(km({ trips: [byTrain] }), 250, 300);
  });

  it('goes from home through its stops and home again', () => {
    expect(km({ trips: [byTrain], homeCountryCode: 'GB' })).toBe(Math.round(distanceKm(LONDON, lisbon) + distanceKm(lisbon, porto) + distanceKm(porto, LONDON)));
    // A landmark is where it is
    const eiffel = { latitude: 48.8584, longitude: 2.2945 };
    const farAway = trip([stop(1, 'AU'), stop(0, 'FR', { landmark: eiffel })]);
    expect(km({ trips: [farAway], homeCountryCode: 'GB' })).toBe(Math.round(distanceKm(LONDON, eiffel) + distanceKm(eiffel, SYDNEY) + distanceKm(SYDNEY, LONDON)));
  });

  it('adds nothing for no stops, one stop with no home, or places with no pin', () => {
    expect(km({ trips: [trip([])], homeCountryCode: 'GB' })).toBe(0);
    expect(km({ trips: [trip([stop(0, 'PT', { placeName: 'Lisbon' })])] })).toBe(0);
    expect(km({ trips: [trip([stop(0, 'ZZ', { placeName: 'Nowhere' })])], homeCountryCode: 'GB' })).toBe(0);
  });
});

describe('flights', () => {
  const paris = trip([stop(0, 'FR', { placeName: 'Paris', arriveOn: '2025-06-01' })]);

  it('counts every flight in the log by its own distance', () => {
    expect(km({ flights: [flight('LHR', 'NRT', 9600), flight('NRT', 'LHR', 9600, { flownOn: '2025-07-01' })] })).toBe(19_200);
  });

  it('counts a trip’s leg its flight flew once, as the flight', () => {
    const out = flight('LHR', 'CDG', 348, { tripId: 'trip-1' });
    const back = flight('CDG', 'LHR', 348, { flownOn: '2025-06-20' });
    // Out by its own flight, back by one on no trip flown during it: the flights alone
    expect(km({ trips: [paris], flights: [out, back], homeCountryCode: 'GB' })).toBe(696);
    // Back by train: that leg counts
    const train = distanceKm(townPosition('FR', 'Paris'), LONDON);
    expect(km({ trips: [paris], flights: [out], homeCountryCode: 'GB' })).toBe(Math.round(348 + train));
  });

  it('never takes another trip’s flight, one flown outside the trip, or one the other way, for a leg', () => {
    const stops = [stop(0, 'FR', { placeName: 'Paris' }), stop(1, 'IT', { placeName: 'Rome' })];
    const leg = Math.round(distanceKm(townPosition('FR', 'Paris'), townPosition('IT', 'Rome')));
    const cdgFco = flight('CDG', 'FCO', 1100, { tripId: 'trip-1', flownOn: '2025-06-05' });
    expect(km({ trips: [trip(stops)], flights: [cdgFco] })).toBe(1100);
    expect(km({ trips: [trip(stops)], flights: [{ ...cdgFco, tripId: null }] })).toBe(1100);
    expect(km({ trips: [trip(stops)], flights: [{ ...cdgFco, tripId: 'trip-2' }] })).toBe(1100 + leg);
    expect(km({ trips: [trip(stops)], flights: [{ ...cdgFco, tripId: null, flownOn: '2025-08-01' }] })).toBe(1100 + leg);
    expect(km({ trips: [trip(stops)], flights: [{ ...cdgFco, fromAirport: 'FCO', toAirport: 'CDG' }] })).toBe(1100 + leg);
  });

  it('takes connecting flights for one leg: London, Dubai, Sydney and back', () => {
    const sydney = trip([stop(0, 'AU', { placeName: 'Sydney', arriveOn: '2025-06-02' })]);
    const flights = [
      flight('LHR', 'DXB', 5500, { flownOn: '2025-06-01' }),
      flight('DXB', 'SYD', 12_000, { flownOn: '2025-06-02' }),
      flight('SYD', 'DXB', 12_000, { flownOn: '2025-06-19' }),
      flight('DXB', 'LHR', 5500, { flownOn: '2025-06-20' }),
    ];
    expect(km({ trips: [sydney], flights, homeCountryCode: 'GB' })).toBe(35_000);
    // Dubai to Sydney days later isn't a connection: the leg home to Sydney counts as well
    const late = flights.map((f, i) => (i === 1 ? { ...f, flownOn: '2025-06-05' } : f));
    expect(km({ trips: [sydney], flights: late, homeCountryCode: 'GB' })).toBeGreaterThan(35_000 + 15_000);
  });

  it('flies one leg with each flight, never two', () => {
    // London, Paris, London, Paris on one trip, one flight London to Paris: only the first
    // crossing was flown
    const twice = trip(['London', 'Paris', 'London', 'Paris'].map((town, i) => stop(i, town === 'London' ? 'GB' : 'FR', { placeName: town })));
    const legs = travelJourneys({ positions, trips: [twice], flights: [flight('LHR', 'CDG', 348, { tripId: 'trip-1' })] }).filter((p) => p.kind === 'leg');
    expect(legs.map((leg) => leg.key)).toEqual(['trip-1:2', 'trip-1:3']);
  });

  it('in one country, takes a flight for a leg only when its airports are near the stops', () => {
    const stops = [stop(0, 'US', { placeName: 'San Francisco' }), stop(1, 'US', { placeName: 'Las Vegas' })];
    expect(km({ trips: [trip(stops)], flights: [flight('SFO', 'LAS', 670, { tripId: 'trip-1' })] })).toBe(670);
    // New York to Los Angeles was some other journey: it counts, and so does the leg
    const leg = km({ trips: [trip(stops)] });
    between(leg, 640, 680);
    expect(km({ trips: [trip(stops)], flights: [flight('JFK', 'LAX', 3980, { tripId: 'trip-1' })] })).toBe(3980 + leg);
  });
});

describe('places no trip or flight reached', () => {
  it('adds home and back to each, once a country, to the further of its places', () => {
    expect(km({ visits: ['FR', 'AU'], homeCountryCode: 'GB' })).toBe(Math.round(2 * distanceKm(LONDON, PARIS) + 2 * distanceKm(LONDON, SYDNEY)));
    // Australia and Tasmania, a region of it: one journey
    const further = Math.max(distanceKm(LONDON, SYDNEY), distanceKm(LONDON, TASMANIA));
    expect(km({ visits: ['AU', 'XT'], homeCountryCode: 'GB' })).toBe(Math.round(2 * further));
  });

  it('leaves out home and its parts, and places a completed trip or a flight reached', () => {
    expect(km({ visits: ['GB', 'XE'], homeCountryCode: 'GB' })).toBe(0);
    // A trip to Tasmania went to Australia; a trip's countries count with no stops given
    const tasmania = trip([stop(0, 'XT')]);
    expect(km({ trips: [tasmania], visits: ['AU'], homeCountryCode: 'GB' })).toBe(Math.round(2 * distanceKm(LONDON, TASMANIA)));
    expect(km({ trips: [{ id: 'g', countryCodes: ['FR'], stops: [] }], visits: ['FR'], homeCountryCode: 'GB' })).toBe(0);
    // Japan by a flight: the flight, not home and back as well
    expect(km({ flights: [flight('LHR', 'NRT', 9600)], visits: ['JP'], homeCountryCode: 'GB' })).toBe(9600);
  });

  it('is nothing without a home, or for a place with no pin', () => {
    expect(km({ visits: ['FR'] })).toBe(0);
    expect(km({ visits: ['ZZ'], homeCountryCode: 'GB' })).toBe(0);
  });
});

describe('a range (the year in travel)', () => {
  it('takes a leg on its arriving stop’s day, else its trip’s first; home again on its last', () => {
    const newYear = trip([stop(0, 'FR', { placeName: 'Paris', arriveOn: '2025-12-28' }), stop(1, 'IT', { placeName: 'Rome', arriveOn: '2026-01-02' })], {
      startDate: '2025-12-28',
      endDate: '2026-01-05',
    });
    const paris = townPosition('FR', 'Paris');
    const rome = townPosition('IT', 'Rome');
    const input = { trips: [newYear], homeCountryCode: 'GB' };
    expect(km(input, YEAR_2025)).toBe(Math.round(distanceKm(LONDON, paris)));
    expect(km(input, { from: '2026-01-01', to: '2027-01-01' })).toBe(Math.round(distanceKm(paris, rome) + distanceKm(rome, LONDON)));
    // Undated stops: the trip's first day
    const undated = trip([stop(0, 'FR'), stop(1, 'IT')], { startDate: '2024-12-30', endDate: '2025-01-03' });
    expect(km({ trips: [undated] }, YEAR_2025)).toBe(0);
    expect(km({ trips: [undated] }, { from: '2024-01-01', to: '2025-01-01' })).toBe(Math.round(distanceKm(PARIS, ROME)));
  });

  it('takes a flight on its day, and a place no trip reached on its first visit (never when it has none)', () => {
    const input = {
      flights: [flight('LHR', 'NRT', 9600, { flownOn: '2024-03-01' })],
      visits: [{ countryCode: 'AU', firstVisitedOn: '2025-04-01' }, { countryCode: 'FR' }],
      homeCountryCode: 'GB',
    };
    expect(km(input, { from: '2024-01-01', to: '2025-01-01' })).toBe(9600);
    expect(km(input, YEAR_2025)).toBe(Math.round(2 * distanceKm(LONDON, SYDNEY)));
    // France has no day: all time only
    expect(km(input)).toBe(Math.round(9600 + 2 * distanceKm(LONDON, SYDNEY) + 2 * distanceKm(LONDON, PARIS)));
  });

  it('adds up to the whole when everything is dated inside it', () => {
    const input = {
      trips: [trip([stop(0, 'FR', { placeName: 'Paris', arriveOn: '2025-06-01' }), stop(1, 'IT', { placeName: 'Rome', arriveOn: '2025-06-10' })])],
      flights: [flight('LHR', 'CDG', 348, { tripId: 'trip-1' }), flight('LHR', 'NRT', 9600, { flownOn: '2025-09-01' })],
      visits: [{ countryCode: 'AU', firstVisitedOn: '2025-02-01' }, { countryCode: 'FR', firstVisitedOn: '2025-06-01' }],
      homeCountryCode: 'GB',
    };
    expect(km(input, YEAR_2025)).toBe(km(input));
    expect(km(input, { from: '2026-01-01', to: '2027-01-01' })).toBe(0);
  });
});
