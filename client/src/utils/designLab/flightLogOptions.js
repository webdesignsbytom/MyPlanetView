// Dev only (the design lab, pages/dev/DesignLabPage.jsx): the map's Flight log, drawn several ways
// (22 Dec 2026, the user's wish: "and do the flight log and the plan a trip panels"). The first is
// the log as it is now; the one the user picks will say (now).

// Made-up airports, as utils/flights/airports.js airportFrom gives them ({ code, name, city, place })
export const SAMPLE_AIRPORTS = Object.freeze({
  LHR: { code: 'LHR', name: 'Heathrow', city: 'London', place: 'GB' },
  NRT: { code: 'NRT', name: 'Narita International', city: 'Tokyo', place: 'JP' },
  KEF: { code: 'KEF', name: 'Keflavík International', city: 'Reykjavík', place: 'IS' },
  JFK: { code: 'JFK', name: 'John F. Kennedy International', city: 'New York', place: 'US' },
  LIM: { code: 'LIM', name: 'Jorge Chávez International', city: 'Lima', place: 'PE' },
  DXB: { code: 'DXB', name: 'Dubai International', city: 'Dubai', place: 'AE' },
  SYD: { code: 'SYD', name: 'Kingsford Smith', city: 'Sydney', place: 'AU' },
  SIN: { code: 'SIN', name: 'Changi', city: 'Singapore', place: 'SG' },
  CDG: { code: 'CDG', name: 'Charles de Gaulle', city: 'Paris', place: 'FR' },
  BKK: { code: 'BKK', name: 'Suvarnabhumi', city: 'Bangkok', place: 'TH' },
});

// Made-up flights, newest first, as the log's (`carrier` and `flightNumber` make "JL 44")
export const SAMPLE_FLIGHTS = Object.freeze([
  { id: 'f1', from: 'NRT', to: 'LHR', flownOn: '2026-10-28', carrier: 'JL', flightNumber: '43', distanceKm: 9560 },
  { id: 'f2', from: 'LHR', to: 'NRT', flownOn: '2026-10-14', carrier: 'JL', flightNumber: '44', distanceKm: 9560 },
  { id: 'f3', from: 'LHR', to: 'KEF', flownOn: '2026-06-02', carrier: 'FI', flightNumber: '451', distanceKm: 1890 },
  { id: 'f4', from: 'JFK', to: 'LIM', flownOn: '2026-03-12', carrier: 'LA', flightNumber: '2465', distanceKm: 5840 },
  { id: 'f5', from: 'LHR', to: 'JFK', flownOn: '2026-03-11', carrier: 'BA', flightNumber: '117', distanceKm: 5540 },
  { id: 'f6', from: 'SIN', to: 'LHR', flownOn: '2025-12-31', carrier: 'SQ', flightNumber: '322', distanceKm: 10880 },
  { id: 'f7', from: 'SYD', to: 'SIN', flownOn: '2025-12-30', carrier: 'SQ', flightNumber: '232', distanceKm: 6300 },
  { id: 'f8', from: 'DXB', to: 'SYD', flownOn: '2025-12-19', carrier: 'EK', flightNumber: '414', distanceKm: 12040 },
  { id: 'f9', from: 'LHR', to: 'DXB', flownOn: '2025-12-18', carrier: 'EK', flightNumber: '2', distanceKm: 5470 },
  { id: 'f10', from: 'LHR', to: 'CDG', flownOn: '2025-08-02', carrier: 'AF', flightNumber: '1281', distanceKm: 348 },
  { id: 'f11', from: 'LHR', to: 'BKK', flownOn: '2025-02-10', carrier: 'TG', flightNumber: '917', distanceKm: 9540 },
]);

// The numbers at the top, as the user's own log (their screenshot): more than the sample's flights
export const SAMPLE_TOTALS = Object.freeze({ flights: 90, distanceKm: 373604, airports: 63, airlines: 25 });

export const FLIGHT_LOG_DESIGNS = Object.freeze([
  {
    id: 'now',
    name: 'As it is now',
    about: 'The log as it is: four dashed number boxes, then “Add flights” with its round plus, then “Airports collected” and “Flights taken”, each folding away under its arrow (both open here), the flights as plain lines with a bin.',
  },
  {
    id: 'logbook',
    name: 'Pilot’s logbook',
    about: 'The numbers as one band of big gold figures split by gold rules, the Moon line under it, and “Add flights” as a full button. The flights as a ruled logbook table, Date, Route, Flight and Distance, by year; the stamps in a row under it.',
  },
  {
    id: 'passes',
    name: 'Boarding passes',
    about: 'Every flight a slim boarding pass: the two airports’ codes large with a plane between and their cities under, the flight and the day on a stub behind a punched perforation, the distance at its end. The numbers as four ticket stubs; the airports as stamps on a cream passport page.',
  },
  {
    id: 'split',
    name: 'Side by side',
    about: 'Two columns on a wide screen: down the left the numbers one under another and “Add flights”; on the right the flights, newest first, each a row with a route line between its airports. The stamps across the foot. On a phone, one column.',
  },
  {
    id: 'years',
    name: 'Year by year',
    about: 'The flights grouped under each year’s heading with that year’s flights and distance (“2026 · 4 flights · 26,850 miles”), each a line with the day, LHR ✈ NRT and the flight. The numbers as the passport’s back page’s big figures; the stamps on a cream passport page, the first few shown and the rest under “Show all”.',
  },
  {
    id: 'mixed',
    name: 'Mixed: 3’s numbers and flights, 1’s airports',
    about: 'Your pick (22 Dec 2026): the numbers as Boarding passes’ four ticket stubs, then its “Flights taken” with the round plus and every flight a boarding pass, then “Airports collected” as it is now, the stamps on the navy, folding away under its arrow.',
  },
]);
