// Dev only (the design lab, pages/dev/DesignLabPage.jsx): the map's "Where to go next" panel, drawn
// several ways (22 Dec 2026, the user's wish: "can you copy this panel into the dev page and do some
// redesigns for me"). The first is the panel as it is now; the one the user picks will say (now).

// The sample's "want to go" countries: the user's three from their own map (Bolivia, Madagascar,
// South Korea), three at their best in December (Thailand, New Zealand, Mexico), three best later
// (the Faroe Islands and Mongolia in June, Zambia in May) and one with no guide (Antarctica), so
// every part of the panel shows. Each design reads the real country guides for them.
export const WHERE_NEXT_SAMPLE_CODES = Object.freeze(['BO', 'MG', 'KR', 'TH', 'NZ', 'MX', 'FO', 'MN', 'ZM', 'AQ']);

// The month they're drawn for (0–11): December, as the user's screenshot, whatever the date
export const WHERE_NEXT_SAMPLE_MONTH = 11;

export const WHERE_NEXT_DESIGNS = Object.freeze([
  {
    id: 'now',
    name: 'As it was',
    about: 'The panel as it was until 22 Dec 2026: Passport and Plan a trip, a line about it, the countries under “Good in December”, “Coming up” by month and “No guide yet”, each with “Good time” or “Best time” and its best months in words, then the months’ dashed boxes.',
  },
  {
    id: 'strips',
    name: 'Month strips',
    about: 'Each country with the guides’ own twelve-month strip under its name (best burgundy, good navy, avoid dashed and struck through), December ringed in gold, so the best time shows at a glance. “Best now” only where it is; the repeated “Good time” goes. The months below as the guides’ pills.',
  },
  {
    id: 'board',
    name: 'Departures board (now)',
    about: 'An airport departures board on the panel’s deeper navy: Destination, When, Guide. “Boarding in December” first, its best and good as the guides’ month colours; then “Later departures”, each with the month it’s at its best; then “No timetable yet” for those with no guide. A book stamp opens the guide.',
  },
  {
    id: 'calendar',
    name: 'Calendar down the side',
    about: 'A gold line down the left with a stamp for each month, December burgundy (“Now”), then May and June. Under each, its countries as small tickets, a star on the best; a book opens the guide. Those with no guide sit under “Whenever you like” at the end.',
  },
  {
    id: 'tickets',
    name: 'Boarding passes',
    about: 'Every country a slim ticket, the month to go on its stub behind a punched perforation: burgundy when it’s the best time, navy when it’s good. The country’s name large, its best months under it and “Guide” at its end. One list, soonest first; those with no guide in a line at the foot.',
  },
  {
    id: 'pick',
    name: 'Top pick, then the rest',
    about: 'The best place for December on a cream card at the top, with its strip and two buttons (Show on the map, Read the guide). Under it the others in short rows: name, when (“Now” or the month) and a guide arrow, then those with no guide in a sentence.',
  },
]);
