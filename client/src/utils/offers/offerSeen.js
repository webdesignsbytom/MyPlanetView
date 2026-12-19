// Counting the travel offer cards people see (docs/API.md, "Travel offers";
// docs/business/ADS-AND-AFFILIATES.md): a card counts once it has been at least half on
// screen for a second (hooks/useOfferSeen.js), and once per time it's drawn. The counts
// wait here and go to the API together: every FLUSH_MS, as soon as FLUSH_AT cards are
// waiting, and when the page is hidden (another tab, the phone's home screen). A count
// that never arrives is lost, never retried: a view is a rough number, not a sale.
// Only the offer and where it showed are sent: nothing about the person or the page.
import { reportOffersSeen } from '@/api/offersApi';
import { OFFER_PLACEMENTS } from './offerRules';
import { OFFER_SEEN_MAX_COUNT, OFFER_SEEN_MAX_ITEMS } from './offerResultRules';

/** How much of a card must be on screen, and for how long, before it counts as seen. */
export const SEEN_SHARE = 0.5;
export const SEEN_MS = 1000;

/** The API's limits (a report of 50 cards at most, each seen at most 20 times), and how often it's sent. */
export const FLUSH_AT = OFFER_SEEN_MAX_ITEMS;
export const MAX_COUNT = OFFER_SEEN_MAX_COUNT;
export const FLUSH_MS = 10000;

let waiting = new Map();
let timer = null;
let listening = false;

const keyOf = (offerId, placement) => `${offerId}|${placement}`;

/** Sends what's waiting, if anything; the queue starts afresh at once. */
export function flushOffersSeen() {
  if (timer) {
    clearTimeout(timer);
    timer = null;
  }
  if (!waiting.size) return null;
  const seen = [...waiting.values()];
  waiting = new Map();
  return reportOffersSeen(seen);
}

const onHidden = () => {
  if (document.visibilityState === 'hidden') flushOffersSeen();
};

/** One card seen: `offerId` and its `placement` (GALLERY, SLIDESHOW, COUNTRY_PAGE, TRAVEL_DESK or PRINT). */
export function noteOfferSeen(offerId, placement) {
  if (!offerId || !OFFER_PLACEMENTS.includes(placement)) return;
  const key = keyOf(offerId, placement);
  const item = waiting.get(key);
  if (item) item.count = Math.min(MAX_COUNT, item.count + 1);
  else waiting.set(key, { offerId, placement, count: 1 });
  if (!listening && typeof document !== 'undefined') {
    document.addEventListener('visibilitychange', onHidden);
    listening = true;
  }
  if (waiting.size >= FLUSH_AT) flushOffersSeen();
  else timer ||= setTimeout(flushOffersSeen, FLUSH_MS);
}

/** The cards waiting to be sent (for the tests). */
export const offersSeenWaiting = () => [...waiting.values()].map((item) => ({ ...item }));

/** Forgets what's waiting and stops listening (for the tests). */
export function resetOffersSeen() {
  if (timer) clearTimeout(timer);
  timer = null;
  waiting = new Map();
  if (listening && typeof document !== 'undefined') document.removeEventListener('visibilitychange', onHidden);
  listening = false;
}
