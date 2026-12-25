// The scrapbook's books (24 Dec 2026, the user's wishes: "we have page for each country", "create 4
// differnet style for a front cover and a page", "a blank page will just be whatever the style is
// with the images and names removed", "when we create a page we add images, stamps, the poster,
// notes, dates", then "we are supposed to have 4 differnet book options where all the pages are the
// same style but ... alternate between the amount of slihgly different layouts we can make", "4
// cover designs and 4 page designs and then have the page designs have different arrangements").
// A map's scrapbook is one book: its cover (components/scrapbook/ScrapbookCover.jsx), each
// country's page (ScrapbookCountryPage.jsx) and each landmark's (ScrapbookEntry.jsx) all in the
// book's design, the pages turning between its arrangements (`flip`); its search, sort and page
// buttons take its look too (the user: "these parts will always need to match the scrapbook design
// the person selects"). The scrapbook lab shows each (pages/dev/ScrapbookLabPage.jsx).
// `paper` is the pages' card (styles/scrapbook.css .scrap-page[data-paper]), `look` how its photos
// are held (.scrap-print[data-look]), `tapes` the washi tapes it sticks things on with, `postage`
// the drawing on its country pages' postage stamp (art/Doodle.jsx; never the travel poster: the
// user, "dont use this as the stamp"; every stamp is in the postage stamps lab). `value` is
// the map's `scrapbookDesign` (docs/API.md "Maps"), the same list as the server's
// utils/scrapbookDesigns.js.
export const SCRAPBOOK_DESIGNS = Object.freeze([
  {
    id: 'collage',
    value: 'COLLAGE',
    paper: 'postcard',
    look: 'postcard',
    name: 'Rose collage',
    about: 'Vintage postcard card with roses: posters and photos taped on, notes on a postcard’s back.',
    ribbon: 'Postcards from',
    notesHeading: 'Wish you were here',
    postage: 'mountains',
    tapes: [
      { tone: 'blush', pattern: 'dots' },
      { tone: 'mint', pattern: 'stripes' },
    ],
  },
  {
    id: 'journal',
    paper: 'kraft',
    value: 'JOURNAL',
    look: 'kraft',
    name: 'Kraft journal',
    about: 'A travel journal on brown card: polaroids, a ticket for the dates, the poster clipped on, sticky notes.',
    ribbon: null,
    notesHeading: 'Notes',
    postage: 'balloon',
    tapes: [
      { tone: 'mustard', pattern: 'plain' },
      { tone: 'sky', pattern: 'grid' },
    ],
  },
  {
    id: 'night',
    paper: 'chalk',
    value: 'NIGHT',
    look: 'chalk',
    name: 'Black album',
    about: 'A black album written on in white pen: white-edged prints, the poster in white photo corners.',
    ribbon: null,
    notesHeading: 'Notes',
    postage: 'star',
    tapes: [
      { tone: 'lilac', pattern: 'plain' },
      { tone: 'blush', pattern: 'gingham' },
    ],
  },
  {
    id: 'keepsake',
    paper: 'corners',
    value: 'KEEPSAKE',
    look: 'corners',
    name: 'Ivory keepsake',
    about: 'Ivory card with black photo corners, a manila luggage tag for the dates and typed labels.',
    ribbon: null,
    notesHeading: 'Notes',
    postage: 'camera',
    tapes: [
      { tone: 'sky', pattern: 'plain' },
      { tone: 'mustard', pattern: 'stripes' },
    ],
  },
]);

// The cover's rose collage, the user's favourite ("i love the front cover"): the book a scrapbook
// is till one is chosen
export const DEFAULT_SCRAPBOOK_DESIGN = 'collage';

/** A book by its id ("collage") or the map's value ("COLLAGE"), else the default one. */
export const scrapbookDesign = (idOrValue) =>
  SCRAPBOOK_DESIGNS.find((design) => design.id === idOrValue || design.value === idOrValue) ||
  SCRAPBOOK_DESIGNS.find((design) => design.id === DEFAULT_SCRAPBOOK_DESIGN);

/**
 * The arrangement of each page in a book, in the order they're shown: alternating, so no page is
 * laid out as the one before it. `false` the design's own arrangement, `true` mirrored.
 */
export const pageArrangements = (count) => Array.from({ length: count }, (_, i) => i % 2 === 1);
