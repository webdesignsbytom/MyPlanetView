// The design lab's choices (dev server only, /dev/design-lab; 15 Dec 2026, the user's wish:
// "dont like these button designs. make a new test page with a bunch of different options"):
// the country ticket's photos-by-trip buttons and its row of buttons, each drawn several ways
// (components/designLab/). Numbered, so a design can be named by its number.

// A country's photos by trip, as Vietnam's on the heavy traveller's map
export const SAMPLE_ALBUMS = [
  { key: 'all', title: 'Every photo', count: 87 },
  { key: 'vn-2012', title: 'Vietnam 2012', count: 29 },
  { key: 'vn-2015', title: 'Vietnam 2015: the caves and the north', count: 33 },
  { key: 'vn-2020', title: 'Vietnam 2020: Ha Long Bay again', count: 25 },
];

// The ticket's row: what each button says, a shorter name, and a line on what it does
export const SAMPLE_ACTIONS = [
  { key: 'download', label: 'Print or download', short: 'Download', line: 'Every photo as a zip, or prints' },
  { key: 'slideshow', label: 'Make a slideshow', short: 'Slideshow', line: 'Pick photos, share a link' },
  { key: 'postcard', label: 'Send a postcard', short: 'Postcard', line: 'A card from Vietnam' },
  { key: 'desk', label: 'Travel Desk', short: 'Travel Desk', line: 'Flights, stays and tours' },
];

export const ALBUM_DESIGNS = [
  { id: 'keys', name: 'Pressed keys (now)', about: 'What the ticket has now: raised keys, the chosen one pressed in.' },
  { id: 'tabs', name: 'Underlined tabs', about: 'Words in a row, the chosen one gold and underlined; scrolls sideways when long.' },
  { id: 'segmented', name: 'Segmented bar', about: 'One rounded bar, the chosen part filled gold.' },
  { id: 'chips', name: 'Small chips', about: 'Small rounded tags, the count in a bubble; the chosen one gold.' },
  { id: 'folders', name: 'Folder tabs', about: 'Tabs on top of the album, like a folder’s.' },
  { id: 'covers', name: 'Cover cards', about: 'A little card for each trip, a cover on top, the count under the name.' },
  { id: 'select', name: 'A dropdown', about: 'One dropdown, “Show photos from”, saving the room.' },
  { id: 'list', name: 'A list with dots', about: 'One trip a line, a dot for the chosen one, the count on the right.' },
];

export const ACTION_DESIGNS = [
  { id: 'pills', name: 'Big pills (now)', about: 'What the ticket has now: raised navy pills, the words on two lines.' },
  { id: 'round', name: 'Round icons, names under', about: 'Round buttons like the top row’s, each name small under it.' },
  { id: 'tiles', name: 'Icon tiles', about: 'Square tiles, a big gold icon, a short name.' },
  { id: 'strip', name: 'One strip', about: 'One bar split into four by thin lines, no button edges.' },
  { id: 'small', name: 'Small pills', about: 'Small one-line pills with a gold icon, wrapping when needed.' },
  { id: 'links', name: 'Links with icons', about: 'Underlined words with a gold icon, two to a row.' },
  { id: 'rows', name: 'Menu rows', about: 'One a line, with what it does under its name and an arrow.' },
  { id: 'more', name: 'One “More” button', about: 'All four behind one button, opening a short menu.' },
];
