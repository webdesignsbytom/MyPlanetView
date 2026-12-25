// Dev only (the celebration lab, pages/dev/CelebrationLabPage.jsx): the celebrations the map plays,
// to play again and try new ways (24 Dec 2026, the user's wish: "a dev page made where we try a
// few versions of improved celebration animation when you visit a country").
// No tests (the user's rule for the labs).

// The countries to try each one with: big and small, long and short, with models of all heights
export const CELEBRATION_LAB_PLACES = Object.freeze([
  { code: 'FR', label: 'France' },
  { code: 'IT', label: 'Italy' },
  { code: 'JP', label: 'Japan' },
  { code: 'PE', label: 'Peru' },
  { code: 'AU', label: 'Australia' },
  { code: 'IS', label: 'Iceland' },
  { code: 'GL', label: 'Greenland' },
]);

// The celebrations the map plays, as it plays them, numbered to be picked by number (25 Dec 2026,
// the user's word: the designs tried before, all but the two picked, deleted, and the rest
// renumbered). The country's is drawn here (LabCelebrations); the others with the map's own parts
// (LabSiteCelebrations)
export const CELEBRATION_LAB_DESIGNS = Object.freeze([
  {
    id: 'country',
    number: 1,
    name: 'Country visited',
    about:
      'On the map since 24 Dec 2026: a plane flies in along a dashed flight path and lands on the country, waiting in the map’s plain land colour. Its own colour spreads out from where it lands, with gold rings, confetti falling over the screen and its landmarks popping up one by one, big. The stamp comes down a second after the pass slides in.',
  },
  {
    id: 'landmark',
    number: 2,
    name: 'Landmark stamped',
    about:
      'On the map since 25 Dec 2026, in place of the plane landing: a gold map pin drops onto the spot and bounces, gold rings go out from it, and the landmark springs up out of the ground, then the confetti, the stars and its stamp. On a phone held upright its picture is taller and the model always fits it, clear of the pass. Here with the country’s biggest landmark.',
  },
  {
    id: 'oneShot',
    number: 3,
    name: 'One Shot ticked',
    about:
      'On the map since 25 Dec 2026 (9, picked in place of a camera’s flash and gold rings): the photo’s print drops in and develops from white, in its colours all the way, a shine runs across it and gold sparkles catch its corners, then confetti, stars and the One Shot’s gold stamp. Here with one of the country’s own.',
  },
  {
    id: 'bucket',
    number: 4,
    name: 'Bucket list ticked off',
    about:
      'On the map since 24 Dec 2026: the country’s outline, the landmark’s model and its photo pop up in turn, a gold tick draws itself over them with rings, then confetti, stars and the gold “Done” stamp.',
  },
  {
    id: 'complete',
    number: 5,
    name: 'Country completed',
    about:
      'On the map since 24 Dec 2026, after the last landmark’s own: the outline with its models popping up one by one, gold rising through it to the top and fading, rings, confetti, stars and the gold medal on the stub.',
  },
  // New tries for 3, with no rings or round flash (25 Dec 2026, the user's wish: "the circles
  // that expand are terrible and dont really make sense. try some new versions on the dev page")
  {
    id: 'oneShotViewfinder',
    number: 6,
    name: 'One Shot: viewfinder',
    about:
      'A try for 3, with no rings: a camera’s gold viewfinder closes in on the photo as it comes into focus, the shutter flashes white over it and it’s a print, tilting as it’s taken. Then confetti, stars and the One Shot’s stamp.',
  },
  {
    id: 'oneShotTaped',
    number: 7,
    name: 'One Shot: taped in',
    about:
      'A try for 3, with no rings: the print drops in and develops, then two strips of tape press it into the album, one corner then the other. Then confetti, stars and the stamp.',
  },
  {
    id: 'oneShotInstant',
    number: 8,
    name: 'One Shot: instant print',
    about:
      'A try for 3, with no rings: the print comes up out of a camera’s slot, pale, and is shaken as it develops in its colours. Then confetti, stars and the stamp.',
  },
  {
    id: 'oneShotGlint',
    number: 9,
    name: 'One Shot: glint',
    about:
      'Picked for 3 (25 Dec 2026), and on the map now: the print drops in and develops, a shine runs across the photo and gold sparkles catch its corners. Then confetti, stars and the stamp.',
  },
]);

/** 6 to 9: the One Shot's opening each tries (LabOneShotPictures), and when its confetti and stars come */
export const ONE_SHOT_LAB_TRIES = Object.freeze({
  oneShotViewfinder: Object.freeze({ look: 'viewfinder', confetti: 0.85, stars: 0.9 }),
  oneShotTaped: Object.freeze({ look: 'taped', confetti: 1.05, stars: 1.1 }),
  oneShotInstant: Object.freeze({ look: 'instant', confetti: 1.1, stars: 1.15 }),
  oneShotGlint: Object.freeze({ look: 'glint', confetti: 0.95, stars: 1 }),
});

/** 2 to 5: the kind of the map's celebration each plays (CelebrationDialog), by its id */
export const SITE_LAB_KINDS = Object.freeze({
  landmark: 'landmark',
  oneShot: 'oneShot',
  bucket: 'bucket',
  complete: 'complete',
});
