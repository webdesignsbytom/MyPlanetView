// Dev only (the design lab, pages/dev/DesignLabPage.jsx): "Your year in travel", its tag on the map
// and its dialog's cover, drawn several ways (22 Dec 2026, the user's wish: "the year in travel
// container needs redesigning its very plain and boring ... try some with a few images in small on
// the page to show whats to come"). The first is as it is now; the one the user picks will say (now).

export const YEAR_RECAP_DESIGNS = Object.freeze([
  {
    id: 'now',
    name: 'As it is now',
    about: 'The tag on the map, then the dialog as it is: the Year dropdown and “1 of 6”, the cover with “Your year in travel”, the year large, a line of words and Play the slideshow, then Back and Next. No pictures until the second slide.',
  },
  {
    id: 'snapshots',
    name: 'Snapshots on the table',
    about: 'Five of the year’s photos fanned across the top in white frames, each turned a little, the year large under them, then the year in four numbers (countries, photos, stamps, trips) and Play the slideshow. The tag carries three of the photos, overlapping.',
  },
  {
    id: 'contents',
    name: 'What’s inside',
    about: 'The year on the left with Play the slideshow; on the right “Coming up”, the five slides to come, each with a small picture of its own (a country’s poster, a photo, a passport stamp, a trip’s photo, the share card) and its number. The slide counter becomes six numbered steps. On a phone the list goes under the year.',
  },
  {
    id: 'stamps',
    name: 'Passport page',
    about: 'The cover as a page of the passport: the year in the middle with the year’s entry stamps either side, inked in gold, and a row of small white-framed prints along the foot, the last one counting the rest. The tag has a stamp of its own.',
  },
  {
    id: 'film',
    name: 'Film strip',
    about: 'A strip of film across the top, its frames the year’s photos, with a bar of six parts in place of “1 of 6”. Under it the year, how many photos and videos are set to play, and Play the slideshow as the big button. The tag has a short strip of three frames.',
  },
  {
    id: 'mosaic',
    name: 'Magazine cover',
    about: 'The cover is a wall of the year’s photos edge to edge, with a navy band across it holding the year like a magazine’s name. Under it “In this issue” with the year’s numbers and Play the slideshow. The tag has four photos as a small square.',
  },
  {
    // The same day, the user's word: "i want the little pop up from number 4. i like the main design
    // from number 3. but we dont need the numbers in the circles and we dont need it to say year
    // above the drop down ... lets add a portrait image being the left hand side"
    id: 'pick',
    name: '3’s dialog with 4’s tag',
    about: 'Your mix: the passport page’s tag with its stamp, and What’s inside with no numbered circles and no “Year” over the dropdown. The left-hand side is a portrait photo from the year, the year, its line and Play the slideshow over its foot; “Coming up” on the right as before. On a phone the photo sits above the list.',
  },
]);

// The year the samples show: made-up numbers for a made-up map, with the repo's test photos
// (served at /seed-photos in development)
const shot = (slug, code, place) => ({ id: slug, code, place, thumbUrl: `/seed-photos/${slug}/thumb.webp`, displayUrl: `/seed-photos/${slug}/display.webp` });

export const YEAR_RECAP_SAMPLE = Object.freeze({
  year: 2026,
  mapName: 'Maya’s world',
  countries: 8,
  continents: 2,
  photos: 214,
  videos: 6,
  stamps: 23,
  trips: 4,
  moments: 12,
  slides: 6,
  shots: [
    shot('venice-grand-canal', 'IT', 'Venice'),
    shot('eiffel-tower', 'FR', 'Paris'),
    shot('sagrada-familia', 'ES', 'Barcelona'),
    shot('cliffs-of-moher', 'IE', 'Cliffs of Moher'),
    shot('belem-tower', 'PT', 'Lisbon'),
    shot('amsterdam-canal', 'NL', 'Amsterdam'),
    shot('golden-gate-bridge', 'US', 'San Francisco'),
    shot('edinburgh-castle', 'GB', 'Edinburgh'),
    shot('colosseum', 'IT', 'Rome'),
    shot('alhambra', 'ES', 'Granada'),
  ],
  // The year's first visits, as the passport stamps them
  entries: [
    { code: 'PT', on: '2026-03-14' },
    { code: 'IE', on: '2026-05-02' },
    { code: 'NL', on: '2026-07-19' },
    { code: 'US', on: '2026-10-08' },
  ],
});
