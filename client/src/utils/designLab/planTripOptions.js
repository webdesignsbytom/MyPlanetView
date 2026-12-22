// Dev only (the design lab, pages/dev/DesignLabPage.jsx): the map's "Plan a trip" dialog, drawn
// several ways (22 Dec 2026, the user's wish: "and do the flight log and the plan a trip panels").
// The first is the dialog as it is now; the one the user picks will say (now). Then the first
// round (a boarding pass, three steps, the route first, numbered sections), under the planner's
// own top, and a second round the same day, each with a new top, the user's word: "they dont
// redesign it enough and keep ugly elements", above all the top. Both rounds stay.

// Made-up stops the new designs start with, and the ones "Add a stop" adds next, in turn, with
// where each is (for the route map's pins)
export const SAMPLE_STOPS = Object.freeze([
  { code: 'PE', place: 'Lima', days: 3, lat: -12.05, lng: -77.04 },
  { code: 'PE', place: 'Cusco and Machu Picchu', days: 4, lat: -13.53, lng: -71.97 },
  { code: 'BO', place: 'Lake Titicaca', days: 2, lat: -16.17, lng: -69.09 },
  { code: 'BO', place: 'La Paz', days: 3, lat: -16.5, lng: -68.15 },
  { code: 'BO', place: 'Salar de Uyuni', days: 3, lat: -20.13, lng: -67.49 },
  { code: 'CL', place: 'Atacama Desert', days: 4, lat: -22.91, lng: -68.2 },
]);
export const FIRST_SAMPLE_STOPS = 2;

export const PLAN_TRIP_DESIGNS = Object.freeze([
  {
    id: 'now',
    name: 'As it is now',
    about: 'The dialog as it is, opened from Peru’s ticket: the first stop’s picture with “Plan a trip” and the “First stop: Peru” ribbon, then Title, Status, From and To, Notes, Stops with its round plus, Cancel and Create trip. Its own form and stops, working; Create trip saves nothing here.',
  },
  {
    id: 'ticket',
    name: 'Boarding pass',
    about: 'The trip as a ticket being filled in: its name large, then Depart and Return either side of a plane on a dashed line, its status as three choice buttons (the chosen one burgundy), then the stops as the ticket’s itinerary, numbered, with their days, and “Add a stop” as a dashed row.',
  },
  {
    id: 'steps',
    name: 'Three steps',
    about: 'One short page at a time under three numbered stamps: 1 Where (the stops), 2 When (the days and status), 3 Name it (title and notes). Back and Next move between them, Create trip on the last; a stamp turns burgundy once its page is done.',
  },
  {
    id: 'route',
    name: 'The route first',
    about: 'The stops first, as the main part: a gold route line from “Home” through each stop and back, each with its days, “Add a stop” on the line before Home, and the days of stops added up. The name, days and notes under it.',
  },
  {
    id: 'sections',
    name: 'Numbered sections',
    about: 'The form as it is now, parted into three dashed boxes with numbered gold headings: 1 The trip (title, status), 2 When (From, To and how many days that is), 3 Stops (the list and Add a stop). Notes fold away under “Add notes”.',
  },
  {
    id: 'cover',
    name: 'Live cover',
    about: 'No ribbon, no gold rule, no line of italics, no photo fading into the navy. The first stop’s photo, sharp to its edge, is the trip’s cover and fills in as you type: “Plan a trip” small in gold, the trip’s name large, its dates, days and stops. Under it the name, the days, the status as three choice buttons, the stops with their flags, and notes folded away.',
  },
  {
    id: 'map',
    name: 'Route map',
    about: 'The top is the map: the stops’ corner of the world in the map’s own colours, their countries coloured and the rest plain, each stop a numbered burgundy pin on a dashed gold route, redrawn as stops come and go. “Plan a trip” plainly at the top left with the dates and days. Under it the stops, numbered as their pins, then the name, the days, the status and notes.',
  },
  {
    id: 'rows',
    name: 'Plain rows',
    about: 'No picture across the top: a small white-framed photo of the first stop beside “Plan a trip” and “Starting in Peru” with its flag. The fields as labelled rows in one panel, the stops as rows in a second with how many of the trip’s days they fill, its last row “Add a stop”. The photo’s credit at the foot.',
  },
  {
    id: 'days',
    name: 'Days timeline',
    about: 'The top is the trip’s days: its name large, its dates, and a strip of its days with each stop’s share in its own colour, the days not planned yet left open, and the dates under it. Each stop has − and + for its days, and the strip follows; it warns when the stops need more days than the trip has.',
  },
  {
    id: 'mix',
    name: 'Route, cover and steps',
    about: 'The route first (4) as the main design, under the live cover’s photo top (6), with the three steps (3) between them: Where is the route with its stops, When the days and status, Name it the title and notes. Back and Next move between the steps.',
  },
]);
