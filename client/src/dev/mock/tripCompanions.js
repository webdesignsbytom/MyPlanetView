// Mock mode only: a trip's people who came along who aren't on the map (21 Dec 2026, the user's
// wish: a plus on the trip page's "Who went"), as the server's (controllers/trips.js): names as
// typed, by a moment's people met rules (utils/moments/peopleMet.js parsePeopleMet).
export { parsePeopleMet as parseTripCompanions } from '@/utils/moments/peopleMet';

// The server's EVENT_MESSAGES.invalidTripCompanions
export const TRIP_COMPANIONS_INVALID = 'Write up to 20 names of people who came along, each a line of text.';
