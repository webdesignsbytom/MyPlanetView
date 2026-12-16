// The designs of the bucket list page's numbers card, to pick from on the design lab
// (pages/dev/DesignLabPage.jsx; 16 Dec 2026, the user's wishes: "try out a few design options",
// then "add all those design options to a new section on the button lab page"), numbered as the
// user picks them; "(now)" the one the page shows (Option 4 since the user's "let me see option 4
// on both pages"). Each takes the same props, and carries the page's data-*.
import BucketJourney from '../BucketJourney';
import BoardCard from './BoardCard';
import CompassCard from './CompassCard';
import TicketsCard from './TicketsCard';
import LuggageTagsCard from './LuggageTagsCard';
import BoardingPassCard from './BoardingPassCard';
import PassportCard from './PassportCard';
import SuitcaseCard from './SuitcaseCard';
import PostcardsCard from './PostcardsCard';
import SignpostCard from './SignpostCard';
import PolaroidsCard from './PolaroidsCard';
import MedalsCard from './MedalsCard';
import InstrumentsCard from './InstrumentsCard';
import FlightMapCard from './FlightMapCard';
import SeatMapCard from './SeatMapCard';
import PassportCoverCard from './PassportCoverCard';

export const CARD_OPTIONS = [
  {
    id: 'stamps',
    name: 'Stamps and a flight path',
    about: 'The numbers as gold rubber stamps, a flight path from Someday to Done with the plane as far along as the list is ticked off, and the ways on beside them.',
    Card: BucketJourney,
  },
  {
    id: 'board',
    name: 'Departures board',
    about: 'The numbers on flip tiles, each with its status, as an airport’s board, and the ways on as its gates.',
    Card: BoardCard,
  },
  {
    id: 'compass',
    name: 'Compass dial',
    about: 'A dial whose arc fills as the list is ticked off, the numbers beside it and the ways on as pills.',
    Card: CompassCard,
  },
  {
    id: 'tickets',
    name: 'Tickets on the page (now)',
    about: 'No card round it: three navy tickets laid on the cream, punched at both ends, and the ways on as navy pills.',
    Card: TicketsCard,
  },
  // 16 Dec 2026, the user's wish: "draw another few designs in the lab"
  {
    id: 'tags',
    name: 'Luggage tags',
    about: 'Three navy luggage tags hanging on their strings from a gold rail, and the ways on as tags on their sides.',
    Card: LuggageTagsCard,
  },
  {
    id: 'pass',
    name: 'Boarding pass',
    about: 'One boarding pass from Someday to Done, the numbers as its fields, and a stub with how far the list is, a barcode and “Add an experience”.',
    Card: BoardingPassCard,
  },
  {
    id: 'passport',
    name: 'Passport page',
    about: 'A passport open at its visa page, the numbers rubber stamps in red, navy and green inks, and the ways on as navy outlines.',
    Card: PassportCard,
  },
  {
    id: 'suitcase',
    name: 'Stickers on a suitcase',
    about: 'An old leather suitcase with the numbers as vintage travel stickers stuck on it, and the ways on as burgundy pills.',
    Card: SuitcaseCard,
  },
  // The same day, the user's wish: "keep going and do a few more"
  {
    id: 'postcards',
    name: 'Postcards',
    about: 'Three postcards with airmail edges, each with a stamp, a postmark and its number written on it, and the ways on as airmail labels.',
    Card: PostcardsCard,
  },
  {
    id: 'signpost',
    name: 'Signpost',
    about: 'A wooden signpost with the numbers on arrow boards pointing this way and that, and the ways on as planks beside it.',
    Card: SignpostCard,
  },
  {
    id: 'polaroids',
    name: 'Instant photos',
    about: 'Three instant photos taped to the page, each number in the picture and its words in the white edge, and the ways on as white prints.',
    Card: PolaroidsCard,
  },
  {
    id: 'medals',
    name: 'Medals',
    about: 'Three medals on striped ribbons, the list silver, the things done gold, what’s left bronze, and the ways on as cream cases.',
    Card: MedalsCard,
  },
  // The same day, the user's wish: "i like the first 4 best. can we make some more in that sort
  // of style": navy and gold, each one travel instrument or object
  {
    id: 'instruments',
    name: 'Cockpit instruments',
    about: 'The numbers on three dials, each needle and gold arc showing its share of the list, and the ways on as gates.',
    Card: InstrumentsCard,
  },
  {
    id: 'flight-map',
    name: 'In-flight map',
    about: 'The route curving over a globe’s grid from Someday to Done, flown in gold with the plane as far as the list is ticked off, the numbers as its readouts.',
    Card: FlightMapCard,
  },
  {
    id: 'seats',
    name: 'Seat map',
    about: 'A seat for each thing on the list, the things done gold and the rest free, the numbers as its key, and the ways on as gates.',
    Card: SeatMapCard,
  },
  {
    id: 'cover',
    name: 'Passport cover',
    about: 'A navy passport cover with the passport’s crest, the numbers stamped on it in gold, and the ways on beside it as slim rows.',
    Card: PassportCoverCard,
  },
];
