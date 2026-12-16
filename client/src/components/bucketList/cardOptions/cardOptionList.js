// The designs of the bucket list page's numbers card, to pick from on the design lab
// (pages/dev/DesignLabPage.jsx; 16 Dec 2026, the user's wishes: "try out a few design options",
// then "add all those design options to a new section on the button lab page"): the one the page
// shows now first (with the tests' data-*), then the others. Each takes BucketJourney's props.
import BucketJourney from '../BucketJourney';
import BoardCard from './BoardCard';
import CompassCard from './CompassCard';
import TicketsCard from './TicketsCard';

export const CARD_OPTIONS = [
  {
    id: 'stamps',
    name: 'Stamps and a flight path (now)',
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
    name: 'Tickets on the page',
    about: 'No card round it: three navy tickets laid on the cream, punched at both ends, and the ways on as navy pills.',
    Card: TicketsCard,
  },
];
