// What every design of the bucket list page's numbers card shows (16 Dec 2026, the user's wish:
// a few designs of it to pick from, on the design lab: cardOptionList.js)
import { BinocularsIcon, CheckCircleIcon, ChecklistIcon, MapIcon, MountainFlagIcon, PhotoIcon } from '../bucketIcons';
import { heroStats } from '@/utils/bucketList/bucketHero';

// The icon for each of the list's numbers (heroStats' ids)
export const STAT_ICONS = { items: MountainFlagIcon, done: CheckCircleIcon, left: BinocularsIcon };

/** The list's numbers: heroStats' three, and how far it's ticked off. */
export function cardNumbers(progress, yours) {
  const items = progress?.items ?? 0;
  const done = Math.min(progress?.done ?? 0, items);
  const share = items ? done / items : 0;
  return { stats: heroStats(progress || {}, { yours }), items, done, share, percent: Math.round(share * 100) };
}

/**
 * The card's three ways on: the map with the bucket list's panel open, with its photo album open,
 * and down to the list. `data` is each one's attribute, the page's tests' (as BucketJourney's).
 */
export function cardWays({ ownMap, yours, mapHref, onShowList }) {
  return [
    { key: 'map', label: 'View on map', Icon: MapIcon, to: mapHref, state: { openPanel: 'bucket' }, data: 'data-bucket-map-link' },
    { key: 'photos', label: ownMap ? 'My photos' : 'Photos', Icon: PhotoIcon, to: mapHref, state: { openPanel: 'photos' }, data: 'data-bucket-photos-link' },
    { key: 'list', label: yours ? 'Manage list' : 'See the list', Icon: ChecklistIcon, onClick: onShowList, data: 'data-bucket-show-list' },
  ];
}

// The seat map's cabin (SeatMapCard) holds at most this many seats, so it fits a phone; past it
// each seat is several things
export const MAX_SEATS = 24;

/** The seat map's cabin: how many things each seat is, how many seats and how many taken (done). */
export function seatPlan(items, done) {
  const perSeat = Math.max(1, Math.ceil(items / MAX_SEATS));
  const seats = Math.ceil(items / perSeat);
  return { perSeat, seats, taken: Math.min(seats, Math.round(done / perSeat)) };
}
