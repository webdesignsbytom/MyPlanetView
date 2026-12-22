// The design lab's "Chapter lists" (22 Dec 2026, the user's wish: "make a section where we try out
// new designs for these button groups", of Life's One Shots' chapter index, a list of buttons down
// the side, one showing at a time): the index as it was, then new designs, each drawn with the
// Journeys list by components/designLab/ChapterListSample.jsx and pressable. In every one the
// chapter showing is burgundy, the site's chosen colour. The user picked "Slim tickets" the same
// day ("use option 2"), so it's marked (now) and drawn by the site's own OneShotChapters.

export const CHAPTER_DESIGNS = Object.freeze([
  {
    id: 'box',
    name: 'The box (before)',
    about: 'As it was until 22 Dec 2026: one box with a gold edge, a row for each chapter with its icon, name and an arrow, thin gold lines between them, the one showing burgundy edge to edge.',
  },
  {
    id: 'tickets',
    name: 'Slim tickets (now)',
    about: 'Each chapter a slim ticket, its icon on a stub behind a punched dashed perforation, how many you’ve done on the right. The one showing a burgundy ticket with the brighter gold edge. The site’s since 22 Dec 2026.',
  },
  {
    id: 'stamps',
    name: 'Rubber stamps',
    about: 'No box: each icon in a tilted double-ringed gold stamp, its name beside it, dashed gold lines between them. The one showing a burgundy row, its stamp inked solid gold.',
  },
  {
    id: 'contents',
    name: 'A book’s contents',
    about: 'The list as a contents page: “Chapter 1” in small gold capitals over each name, a dotted leader to how many are in it. The one showing a burgundy ribbon cut with a V at its end.',
  },
  {
    id: 'tags',
    name: 'Luggage tags',
    about: 'Each chapter a luggage tag, its left end cut to a point with a gold-ringed eyelet, a little apart from the next. The one showing a burgundy tag.',
  },
  {
    id: 'board',
    name: 'Departures board',
    about: 'A dark board: each chapter a row with its number on a gold tile, its name in capitals and how many you’ve done in amber. The one showing a burgundy row saying “Now”.',
  },
  {
    id: 'route',
    name: 'A route',
    about: 'The chapters as stops on a dashed gold route down the left, each icon in a ring on it. The one showing a burgundy stop with its name on a burgundy pill.',
  },
  {
    id: 'pills',
    name: 'Pills, as the account page’s index',
    about: 'Separate cream pills, each with its icon in a ring and an arrow, as the FAQ’s topics and the account page’s index. The one showing burgundy with a gold edge.',
  },
]);
