// Since 23 Dec 2026 (the user's wish: the daily landmark's mix of stamps, different per page) the
// postmark goes by the photo's country, so trips don't all wear the same one: a green "Bon voyage",
// a blue "Air mail" or a brown "The great adventure" (components/trips/TripHeroPrint.jsx)
const TRIP_POSTMARKS = [
  { top: 'BON', bottom: 'VOYAGE', middle: 'ship', ink: 'postmark-green' },
  { top: 'AIR', bottom: 'MAIL', middle: 'plane', ink: 'postmark-blue' },
  { top: 'THE GREAT', bottom: 'ADVENTURE', middle: 'mountains', ink: 'postmark-brown' },
];
export const tripPostmarkFor = (code) => TRIP_POSTMARKS[[...(code ?? '')].reduce((sum, char) => sum + char.charCodeAt(0), 0) % TRIP_POSTMARKS.length];
