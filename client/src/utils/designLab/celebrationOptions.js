// Dev only (the design lab, pages/dev/DesignLabPage.jsx): the celebration's ticket, the card beside
// the picture and its stars (components/map/celebration/CelebrationDialog.jsx), drawn several ways
// (22 Dec 2026, the user's wish: "how about some redesigns of the container on the right on the
// celebration animations . do some in the dev page"). The first is the ticket as it was; the second,
// Boarding pass, the user's pick the same day ("replace the celebration animation cards on the map
// page with this version"), is the site's now: components/map/celebration/CelebrationPass.jsx.

export const CELEBRATION_TICKET_DESIGNS = Object.freeze([
  {
    id: 'now',
    name: 'As it was',
    about: 'The ticket as the map showed it until 22 Dec 2026: the heading and words on the left, the close stamp and the passport stamp on the right, the landmarks in a line, then the two buttons.',
  },
  {
    id: 'pass',
    name: 'Boarding pass (now)',
    about: '“Boarding pass · Arrived” printed along its top with a barcode, the heading in gold capitals, the facts in dashed boxes (where, when, the landmarks), then behind a tear line punched at both ends a stub with the stamp coming down beside the buttons.',
  },
  {
    id: 'strip',
    name: 'Lighter header strip',
    about: 'Headed as the map’s panels and the FAQ’s cards: its icon in a gold ring and the heading on the lighter strip, a gold rule under it. Then the stamp large in the middle, the words under it, the landmarks as a ring each (a bar when there are many) and the buttons.',
  },
  {
    id: 'stub',
    name: 'Stamp on a stub',
    about: 'The stamp on a stub down the left behind a punched perforation, the heading and words beside it, then under a tear line across the ticket how many landmarks and the buttons.',
  },
  {
    id: 'steps',
    name: 'What next',
    about: 'The heading and the stamp, then the words as steps: what’s done with a gold tick, what’s left in an empty ring (date the stamp, the landmarks to collect, by name when there are few), then the buttons.',
  },
  {
    id: 'postcard',
    name: 'Postcard home',
    about: 'The back of a postcard on cream: “Greetings from Greenland!” as its message, the passport stamp as its postage stamp with a red postmark over it, addressed to your passport on dashed lines, then the buttons.',
  },
  {
    id: 'page',
    name: 'Passport page',
    about: 'A passport’s visa page on cream with its fine engraved pattern: “Visas” and the place’s code along the top, the stamp large and tilted in the middle, the heading and words under it, the engraved waves along its foot, then the buttons.',
  },
  {
    id: 'board',
    name: 'Arrivals board',
    about: 'An airport’s arrivals board across the top, the place flapping in and “Landed” (a landmark’s “Been here”) beside it, then the heading, the words, the stamp beside them and the buttons.',
  },
]);
