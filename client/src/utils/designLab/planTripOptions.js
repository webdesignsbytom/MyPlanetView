// Dev only (the design lab, pages/dev/DesignLabPage.jsx): the map's "Plan a trip" dialog, drawn
// several ways (22 Dec 2026, the user's wish: "and do the flight log and the plan a trip panels").
// The first is the dialog as it is now; the one the user picks will say (now). Then the first
// round (a boarding pass, three steps, the route first, numbered sections), under the planner's
// own top, and a second round the same day, each with a new top, the user's word: "they dont
// redesign it enough and keep ugly elements", above all the top. Both rounds stay. The same day
// the user deleted As it is now, Boarding pass, Three steps, The route first, Route map, Plain rows
// and Days timeline; the mix keeps the route, the cover's top and the three steps' parts.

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
    id: 'mix',
    name: 'Route, cover and steps',
    about: 'The route first as the main design, under the live cover’s photo top (2), with three steps between them: Where is the route with its stops, When the days and status, Name it the title and notes. Back and Next move between the steps.',
  },
]);
