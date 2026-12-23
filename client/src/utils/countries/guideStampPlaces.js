// Where a country guide's top (components/countries/CountryPageHeader.jsx) puts its "Safe travels"
// postmark and the country's two city stamps (utils/countries/cityStamps.js): one of a few
// arrangements, picked by the country's code, so guides side by side differ but each guide's top is
// always the same, and built into the page (23 Dec 2026, the user's wish: the daily landmark's mix
// of stamps on every page's prints, "we dont want a pattern", each page different but fixed).
// Each names the postmark's place, ink and wavy lines (to the left of its ring, or to its right)
// and each city stamp's ink, tilt and place, in the prints' box (aspect 4:3).

// With the landmark's photo low on the left and the poster high on the right
const WITH_PHOTO = Object.freeze([
  // The first (21–22 Dec 2026, the user's wishes): the postmark above the photo, left of the poster;
  // a city stamp off the poster's foot, the other on the photo's lower left corner
  {
    postmark: { place: 'left-[18%] top-[-4%] w-[36%] -rotate-[8deg]', ink: 'postmark-blue', waves: 'left' },
    stamps: [
      { ink: 'deep', rotate: 8, place: 'bottom-[-4%] right-0 w-[34%]' },
      { ink: 'orange', rotate: -10, place: 'bottom-[1%] left-0 w-[30%]' },
    ],
  },
  // The postmark green off the poster's foot, its lines running left under the photo; a city stamp
  // over the photo's top left corner, the other on the photo's foot
  {
    postmark: { place: 'bottom-[-2%] right-[1%] w-[36%] rotate-[6deg]', ink: 'postmark-green', waves: 'left' },
    stamps: [
      { ink: 'deep', rotate: -6, place: 'left-[2%] top-[-2%] w-[32%]' },
      { ink: 'orange', rotate: 9, place: 'bottom-[-3%] left-[24%] w-[28%]' },
    ],
  },
  // The postmark brown on the photo's lower left corner, its lines running right; a city stamp off
  // the poster's foot, the other over the photo's top edge, left of the poster
  {
    postmark: { place: 'bottom-[-9%] left-[-2%] w-[36%] rotate-[5deg]', ink: 'postmark-brown', waves: 'right' },
    stamps: [
      { ink: 'deep', rotate: -8, place: 'bottom-[-4%] right-[1%] w-[32%]' },
      { ink: 'green', rotate: 7, place: 'left-[20%] top-[-3%] w-[30%]' },
    ],
  },
]);

// With the poster alone in the middle
const POSTER_ONLY = Object.freeze([
  // The first: the postmark half on the poster's left edge, low down; the city stamps over its
  // bottom right and top right corners
  {
    postmark: { place: 'left-[4%] top-[54%] w-[36%] -rotate-[8deg]', ink: 'postmark-blue', waves: 'left' },
    stamps: [
      { ink: 'deep', rotate: 8, place: 'bottom-[2%] right-[8%] w-[34%]' },
      { ink: 'orange', rotate: -10, place: 'right-[6%] top-[2%] w-[30%]' },
    ],
  },
  // Its mirror: the postmark green half on the poster's right edge, the city stamps over its
  // bottom left and top left corners
  {
    postmark: { place: 'right-[2%] top-[50%] w-[36%] rotate-[6deg]', ink: 'postmark-green', waves: 'right' },
    stamps: [
      { ink: 'deep', rotate: -8, place: 'bottom-[2%] left-[6%] w-[34%]' },
      { ink: 'orange', rotate: 10, place: 'left-[4%] top-[4%] w-[30%]' },
    ],
  },
]);

const seedOf = (code) => [...String(code)].reduce((sum, letter) => sum + letter.charCodeAt(0), 0);

/** The arrangement for a country `code`'s guide, with its landmark's photo or with the poster alone. */
export function guideStampPlaces(code, withPhoto) {
  const options = withPhoto ? WITH_PHOTO : POSTER_ONLY;
  return options[seedOf(code) % options.length];
}

export const GUIDE_ARRANGEMENT_COUNTS = Object.freeze({ withPhoto: WITH_PHOTO.length, posterOnly: POSTER_ONLY.length });
