// The home page's turning globe: which place each of its three cards shows, and when one
// changes. Light on purpose: the home page is in the code every page loads, so the globe's
// drawing (planet.js, with d3-geo and the world's outlines) is only fetched once the page has
// drawn (useHomeGlobe).
import { HOME_PLACES } from './destinations';

// The longitude facing the viewer when the page opens
export const START_LONGITUDE = 157;
// Degrees the globe turns in a second (the design's 3.08, 10% faster: the user's wish, 27 Nov 2026)
export const TURN_SPEED = 3.388;
// Seconds between one card changing and the next
export const CARD_SECONDS = 4.4;
// A place that has been on a card isn't shown again for this long (ms)
export const RECENT_MS = 12000;
// How many cards there are
export const CARD_COUNT = 3;

/** A longitude (or a difference of two) in -180 to 180. */
export const wrap = (degrees) => ((((degrees + 540) % 360) + 360) % 360) - 180;

// The cards the page opens with, as the globe starts over the Pacific
export const INITIAL_CARDS = ['392', '764', '036'].map((id) => HOME_PLACES.find((place) => place.id === id));

/**
 * The next card to change and the place to put on it. The card is one whose place has turned
 * out of view, else `nextSlot`. The place is one in view with its photo ready, not on a card,
 * and not shown in the last RECENT_MS if another will do: first one that keeps the lines in
 * top-to-bottom order, then the one shown longest ago, then the one nearest the middle of the
 * view. `engine` is makePlanet's (its `canShow` and `screenY`).
 */
export function chooseNextCard({ places, cards, ready, recent, now, lon, engine, nextSlot }) {
  const choices = places.filter((place) => ready.has(place.id) && engine.canShow(place, lon) && !cards.includes(place));
  let slot = cards.findIndex((card) => card && !engine.canShow(card, lon));
  if (slot < 0) slot = nextSlot;
  const eligible = choices.filter((place) => !recent.has(place.id) || now - recent.get(place.id) > RECENT_MS);
  const inversions = (candidate) => {
    const y = engine.screenY(candidate, lon);
    return cards.reduce((count, other, index) => {
      if (!other || index === slot) return count;
      const otherY = engine.screenY(other, lon);
      return count + Number(index < slot ? otherY > y : otherY < y);
    }, 0);
  };
  eligible.sort(
    (a, b) =>
      inversions(a) - inversions(b) ||
      (recent.get(a.id) ?? -1) - (recent.get(b.id) ?? -1) ||
      Math.abs(wrap(a.point[0] - lon) + 12) - Math.abs(wrap(b.point[0] - lon) + 12),
  );
  return { slot, place: eligible[0] || choices[0] || null };
}
