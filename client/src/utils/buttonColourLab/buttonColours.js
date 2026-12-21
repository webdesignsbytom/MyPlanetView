// Dev server only: the button colour lab's options (pages/dev/ButtonColourLabPage.jsx; 21 Dec
// 2026, the user's wish). Each one's colours are styles/buttonColourLab.css, by its id. None has
// the inner ring the site's burgundy has (the same day, the user: "i hate all the buttons with the
// inner ring, delete them all, show me burgandy without it").
export const BUTTON_COLOURS = [
  { id: 'burgundy', name: 'Burgundy, no ring', about: 'The burgundy with its old thick gold edge, without the ring that was inside it.' },
  // The site's main button since 21 Dec 2026 (the user: "ok we want the number 2 button")
  { id: 'burgundy-thin', name: 'Burgundy, thin edge (now)', about: 'The site’s main button now: the burgundy with the navy pills’ thin edge, one fine line of muted gold.' },
  { id: 'gold-navy', name: 'Gold, navy edge', about: 'The bucket list’s “Add an experience”: gold with a navy edge and navy words.' },
  { id: 'sunset', name: 'Sunset orange', about: 'A sunset orange with a navy edge and navy words.' },
  { id: 'sky', name: 'Pale sky blue', about: 'A pale sky blue with a navy edge and navy words.' },
  // Colours to go with the navy, gold and cream (the same day, the user: "just add them")
  { id: 'teal', name: 'Deep teal', about: 'An old map’s sea: deep teal with the thin muted gold edge and cream words.' },
  { id: 'bottle-green', name: 'Bottle green', about: 'A green passport cover or a leather-bound book, with the thin muted gold edge and cream words.' },
  { id: 'tan', name: 'Tan leather', about: 'A luggage strap’s warm brown, as the passport’s tan cover, with the thin muted gold edge and navy words.' },
  { id: 'copper', name: 'Copper', about: 'Warmer and brighter than the burgundy, near the posters’ oranges, with the thin muted gold edge and cream words.' },
  { id: 'slate', name: 'Slate blue', about: 'A lighter, greyer blue than the cards, with the thin muted gold edge and cream words.' },
  { id: 'cream', name: 'Cream, navy edge', about: 'The cream paper with a navy edge and navy words: the bucket list’s pills the other way round.' },
];

// The one shown, kept in this browser across reloads
export const BUTTON_COLOUR_KEY = 'mpv:buttonColourLab';

/** The option with this id, else the first. */
export function buttonColourOf(id) {
  return BUTTON_COLOURS.find((option) => option.id === id) || BUTTON_COLOURS[0];
}

/** The option `step` places on from this one (-1 the one before), going round the ends. */
export function nextButtonColour(id, step) {
  const at = BUTTON_COLOURS.findIndex((option) => option.id === id);
  const count = BUTTON_COLOURS.length;
  return BUTTON_COLOURS[(((at < 0 ? 0 : at) + step) % count + count) % count];
}
