// Dev only (the design lab, pages/dev/DesignLabPage.jsx): the photo album's list view, drawn
// several ways (22 Dec 2026, the user's wish: "any ideas for imporving the list view display of
// photos? lot of wasted space and ugly design. maybe do some examples on the dev page for me").
// The first is the list as it is now; the one the user picks will say (now).

export const PHOTO_LIST_DESIGNS = Object.freeze([
  {
    id: 'now',
    name: 'As it is now',
    about: 'A small framed picture, its name and one line, the rest of the row empty.',
  },
  {
    id: 'tickets',
    name: 'Slim tickets, side by side',
    about: 'Each photo a slim ticket as the side list’s: the photo filling a big stub, then its name, where, when, its trip and tags. As many across as fit, so the width is used.',
  },
  {
    id: 'table',
    name: 'A table',
    about: 'Column headings across the top, a row each: the photo, its name, where, taken, its trip and tags, between thin gold lines. Every column of the wide panel says something. On a phone each row stacks.',
  },
  {
    id: 'sheet',
    name: 'Contact sheet rows',
    about: 'A big photo on the left, its name over its facts as a boarding pass’s fields (Where, Taken, Trip, Tags) across the rest of the row.',
  },
  {
    id: 'diary',
    name: 'Diary',
    about: 'The day it was taken as a gold date stamp, then the photo, then its name, where, its trip and tags, like a diary’s entry.',
  },
  {
    id: 'timeline',
    name: 'Timeline',
    about: 'A gold line down the side, a dot and the day at each photo, the photo and its words on a card beside it. The months sit on the line.',
  },
  {
    id: 'preview',
    name: 'Preview pane',
    about: 'A compact list on the left; the photo pointed at or focused shown large on the right with all its details. Pressing a row still opens it.',
  },
  {
    id: 'ticketTable',
    name: 'Ticket table (2 and 3 together)',
    about: 'The table’s column headings across the top, each row a slim ticket: the photo filling its stub behind a punched perforation, then its name, where, taken, its trip and tags, each lined up under its heading. On a phone each ticket stacks its words as design 2’s.',
  },
]);

// The photos the samples show (the repo's test photos, served at /seed-photos in development),
// newest taken first, under their months. Made up: the trips, tags, the video and the hidden one
const photo = (slug, rest) => ({ id: slug, thumbUrl: `/seed-photos/${slug}/thumb.webp`, displayUrl: `/seed-photos/${slug}/display.webp`, ...rest });

export const PHOTO_LIST_SAMPLE = Object.freeze([
  {
    month: 'February 2026',
    photos: [
      photo('venice-grand-canal', {
        name: 'The Grand Canal from the Rialto',
        place: 'Venice and its Lagoon, Italy',
        day: { day: '15', month: 'Feb', year: '2026', words: '15 Feb 2026' },
        trip: 'Venice for Valentine’s',
        tags: ['canals', 'boats'],
        video: '0:42',
      }),
    ],
  },
  {
    month: 'July 2025',
    photos: [
      photo('cinque-terre', {
        name: 'Manarola and the coast',
        place: 'Cinque Terre, Italy',
        day: { day: '13', month: 'Jul', year: '2025', words: '13 Jul 2025' },
        trip: 'Italian summer',
        tags: ['sunset', 'coast'],
      }),
      photo('florence-cathedral', {
        name: 'Florence by night',
        place: 'Florence Cathedral, Italy',
        day: { day: '8', month: 'Jul', year: '2025', words: '8 Jul 2025' },
        trip: 'Italian summer',
        tags: ['night'],
      }),
      photo('colosseum', {
        name: 'Inside the Colosseum',
        place: 'Colosseum, Italy',
        day: { day: '3', month: 'Jul', year: '2025', words: '3 Jul 2025' },
        trip: 'Italian summer',
        tags: ['ancient Rome'],
      }),
    ],
  },
  {
    month: 'April 2024',
    photos: [
      photo('tower-bridge', {
        name: 'Tower Bridge',
        place: 'London, United Kingdom',
        day: { day: '20', month: 'Apr', year: '2024', words: '20 Apr 2024' },
        trip: null,
        tags: [],
        hidden: true,
      }),
    ],
  },
  {
    month: 'August 2019',
    photos: [
      photo('cliffs-of-moher', {
        name: 'Cliffs of Moher, Ireland',
        place: null,
        day: { day: '3', month: 'Aug', year: '2019', words: '3 Aug 2019' },
        trip: null,
        tags: ['cliffs'],
      }),
    ],
  },
]);
