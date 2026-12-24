// The scrapbook's designs for a country's page (24 Dec 2026, the user's wishes: "we have page for
// each country", "create 4 differnet style for ... a page, on the dev page. then a blank page will
// just be whatever the style is with the images and names removed", "when we create a page we add
// images, stamps, the poster, notes, dates", "the pages can be bigger then the cover"; the fourth,
// Field atlas, deleted that day at the user's word). The scrapbook lab shows each
// (pages/dev/ScrapbookLabPage.jsx); the scrapbook page draws DEFAULT_PAGE_DESIGN's till a design
// can be chosen, and its search, sort and page buttons take the design's look too (the user: "these
// parts will always need to match the scrapbook design the person selects"). `paper` is the card
// under it (styles/scrapbook.css .scrap-page[data-paper]), `look` how its photos are held
// (.scrap-print[data-look]), `tapes` the washi tapes it sticks things on with.
export const PAGE_DESIGNS = Object.freeze([
  {
    id: 'collage',
    paper: 'postcard',
    look: 'postcard',
    name: 'Rose collage',
    about: 'The cover’s look on a whole page: the poster taped down the left, the photos overlapping in the middle, the notes on a postcard’s back.',
    ribbon: 'Postcards from',
    notesHeading: 'Wish you were here',
    tapes: [
      { tone: 'blush', pattern: 'dots' },
      { tone: 'mint', pattern: 'stripes' },
    ],
  },
  {
    id: 'journal',
    paper: 'kraft',
    look: 'kraft',
    name: 'Kraft journal',
    about: 'A travel journal on brown card: the name written big across the top, polaroids down the left, the poster clipped on in the middle, a sticky note for the notes.',
    ribbon: null,
    notesHeading: 'Notes',
    tapes: [
      { tone: 'mustard', pattern: 'plain' },
      { tone: 'sky', pattern: 'grid' },
    ],
  },
  {
    id: 'night',
    paper: 'chalk',
    look: 'chalk',
    name: 'Black album',
    about: 'A black album page written on in white pen: the photos across the page, the poster in white photo corners on the right, the notes written straight on.',
    ribbon: null,
    notesHeading: 'Notes',
    tapes: [
      { tone: 'lilac', pattern: 'plain' },
      { tone: 'blush', pattern: 'gingham' },
    ],
  },
]);

// The cover's rose collage, the user's favourite ("i love the front cover")
export const DEFAULT_PAGE_DESIGN = 'collage';

/** A design by its id, else the default one. */
export const pageDesign = (id) => PAGE_DESIGNS.find((design) => design.id === id) || PAGE_DESIGNS.find((design) => design.id === DEFAULT_PAGE_DESIGN);
