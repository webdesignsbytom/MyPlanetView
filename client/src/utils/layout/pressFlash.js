/**
 * A press that shows (21 Dec 2026, the user's report on the slideshow's controls: "you cant
 * tell if they do anything"): while held, a button turns the site's burgundy (the main
 * button's top, `--atlas-red-top`) with a bright gold edge and cream icon at once (no
 * transition on the way in), then fades back over 300 ms when let go, so even a quick tap
 * flashes. The raw atlas tokens, so it's the same burgundy in light and dark mode. Never on a
 * switched-off button (`enabled:`). A dashed edge (the speed tags) also wants `active:border-solid`.
 */
export const PRESS_FLASH =
  'duration-300 enabled:active:duration-0 enabled:active:border-(--atlas-gold-bright) enabled:active:bg-(--atlas-red-top) enabled:active:text-(--atlas-cream)';
