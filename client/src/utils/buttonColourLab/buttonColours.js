// Dev server only: the button colour lab's options (pages/dev/ButtonColourLabPage.jsx; 21 Dec
// 2026, the user's wish). Each one's colours are styles/buttonColourLab.css, by its id. None has
// the inner ring the site's burgundy has (the same day, the user: "i hate all the buttons with the
// inner ring, delete them all, show me burgandy without it").
export const BUTTON_COLOURS = [
  { id: 'burgundy', name: 'Burgundy, no ring', about: 'The site’s burgundy with its gold edge, without the ring inside it.' },
  { id: 'burgundy-thin', name: 'Burgundy, thin edge', about: 'The site’s burgundy with the navy pills’ thin edge: one fine line of muted gold.' },
  { id: 'gold-navy', name: 'Gold, navy edge', about: 'The bucket list’s “Add an experience”: gold with a navy edge and navy words.' },
  { id: 'sunset', name: 'Sunset orange', about: 'A sunset orange with a navy edge and navy words.' },
  { id: 'sky', name: 'Pale sky blue', about: 'A pale sky blue with a navy edge and navy words.' },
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
