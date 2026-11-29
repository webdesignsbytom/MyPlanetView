// The pictures to try behind the home page's hero (dev only, /dev/home; 27 Nov 2026, the user's
// wish: "i want to be able to try out all these new background images"): the pictures
// images/src/tools/home-backgrounds.mjs made. The home page itself has picture 19's (29 Nov 2026,
// the user's choice: HomeHeroPicture). The design's own explorer's desk was taken off the list
// on 27 Nov (the user's wish: "remove 1 but dont delete the image"): its picture stays, unused,
// as assets/home/explorer.webp.
import { HERO_BACKGROUNDS } from './heroBackgrounds';

export const BACKGROUND_CHOICES = HERO_BACKGROUNDS;

// The one the page opens with, until another is chosen
export const FIRST_BACKGROUND = BACKGROUND_CHOICES[0].id;

// The one being tried, kept for the next visit
export const BACKGROUND_KEY = 'mpv:homeDraftBackground';

/** The choice with this id, else the first. */
export const backgroundChoice = (id) => BACKGROUND_CHOICES.find((choice) => choice.id === id) || BACKGROUND_CHOICES[0];

/** The id `step` places on from `id` (1 the next, −1 the one before), round from the end to the start. */
export function stepBackground(id, step) {
  const at = Math.max(
    0,
    BACKGROUND_CHOICES.findIndex((choice) => choice.id === id),
  );
  const count = BACKGROUND_CHOICES.length;
  return BACKGROUND_CHOICES[(((at + step) % count) + count) % count].id;
}
