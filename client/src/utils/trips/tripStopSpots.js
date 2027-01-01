// Where a trip's stops go on its map, and what their labels say (15 Dec 2026, the user's
// report: "why have we only got steps 2 and 4 on it": every stop stood on its country's pin,
// so a second stop in the same country hid the first). Pure.
import { COUNTRY_BY_CODE, countryName } from '@/utils/map/countries';
import { CAPITALS } from '@/utils/map/capitals';
import { plainWords } from '@/utils/map/placeSearch';
import { projectToMap } from '@/utils/map/projection';

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

// The longest label drawn whole; a longer one ends in "…" (its whole name is the pin's title)
export const STOP_LABEL_MAX = 30;

// A capital or landmark in the stop's place: its country, or the UK nation it's in
const inPlace = (code) => (item) => item.countryCode === code || item.nation === code;
// Whether a name holds these words, whole ("Rome" in "Historic Centre of Rome", never "Roma")
const holdsWords = (name, words) => ` ${plainWords(name)} `.includes(` ${words} `);
const pinOf = (landmark) => (landmark && Number.isFinite(landmark.pinX) ? { x: landmark.pinX, y: landmark.pinY } : null);

/**
 * A stop's spot on the map ({ x, y, exact }): where it was exactly, when the trip's editors are
 * sent it (an imported step's, 2 Jan 2027, as the server's distance places it); else its
 * landmark's; else, from its place's name, that place's capital ("Vienna") or a landmark of the
 * place named after it ("Salzburg" in "Historic Centre of the City of Salzburg"); else its
 * country's pin (`exact` false). `landmarks`: the landmarks list, or none yet. Null for a place
 * the map doesn't know.
 */
export function stopSpot(stop, landmarks = []) {
  const spot = Number.isFinite(stop.latitude) && Number.isFinite(stop.longitude) ? projectToMap(stop.latitude, stop.longitude) : null;
  if (spot) return { ...spot, exact: true };
  const own = stop.landmarkId ? pinOf(landmarks.find((l) => l.id === stop.landmarkId)) : null;
  if (own) return { ...own, exact: true };
  const words = plainWords(stop.placeName);
  if (words) {
    const capital = CAPITALS.find((c) => inPlace(stop.countryCode)(c) && plainWords(c.name) === words);
    const capitalSpot = capital ? projectToMap(capital.lat, capital.lng) : null;
    if (capitalSpot) return { ...capitalSpot, exact: true };
    const named = pinOf(landmarks.find((l) => inPlace(stop.countryCode)(l) && holdsWords(l.name, words)));
    if (named) return { ...named, exact: true };
  }
  const country = COUNTRY_BY_CODE[stop.countryCode];
  return country ? { x: country.pinX, y: country.pinY, exact: false } : null;
}

/** A stop's label: its place's name, else its landmark's, else its country's, cut at STOP_LABEL_MAX. */
export function stopLabel(stop) {
  const name = (stop.placeName || '').trim() || stop.landmarkName || countryName(stop.countryCode) || '';
  return { name, shown: name.length > STOP_LABEL_MAX ? `${name.slice(0, STOP_LABEL_MAX - 1).trimEnd()}…` : name };
}

const dayParts = (day) => {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(day || '');
  return match ? { year: match[1], month: MONTHS[Number(match[2]) - 1], date: Number(match[3]) } : null;
};

/**
 * A stop's days, short, as a map's label has room for (the trip's year goes without saying):
 * "10–13 Dec", "28 Dec – 2 Jan", "10 Dec"; null with none.
 */
export function shortDays(arriveOn, leaveOn) {
  const from = dayParts(arriveOn);
  const to = dayParts(leaveOn);
  if (!from && !to) return null;
  if (!from || !to || arriveOn === leaveOn) {
    const one = from || to;
    return `${one.date} ${one.month}`;
  }
  if (from.month === to.month && from.year === to.year) return `${from.date}–${to.date} ${to.month}`;
  return `${from.date} ${from.month} – ${to.date} ${to.month}`;
}

/**
 * Each stop's mark on the map, in order: `number` (the stops list's), its spot, its label and
 * days. Stops in places the map doesn't know are left out.
 */
export function tripStopMarks(stops, landmarks = []) {
  return (stops || [])
    .map((stop, i) => {
      const spot = stopSpot(stop, landmarks);
      if (!spot) return null;
      const { name, shown } = stopLabel(stop);
      return { id: stop.id ?? String(i), number: i + 1, x: spot.x, y: spot.y, exact: spot.exact, name, label: shown, days: shortDays(stop.arriveOn, stop.leaveOn) };
    })
    .filter(Boolean);
}

// A pin's shape in screen pixels, its tip on the spot (0, 0): a round head of HEAD_R round
// HEAD_Y, the sides running down to the tip as tangents. Its box keeps labels off it.
export const PIN = Object.freeze({ HEAD_R: 11, HEAD_Y: -19, HALF_WIDTH: 12, TOP: -31 });
// A pin that would cover another steps this far sideways, then twice as far, either way
export const SPREAD_PX = 26;
const STEPS = [0, 1, -1, 2, -2, 3, -3, 4, -4].map((n) => n * SPREAD_PX);
// A label beside its pin's head: its name on one line, its days under it
export const LABEL = Object.freeze({ GAP: 15, NAME_PX: 13, DAYS_PX: 11, NAME_Y: -20, DAYS_Y: -6, TOP: -33 });
// Gelasio's average letter, a little generous, so a label's box is never short of the words
const LETTER_EMS = 0.56;

const labelWidth = (mark) => Math.max(mark.label.length * LABEL.NAME_PX, (mark.days || '').length * LABEL.DAYS_PX) * LETTER_EMS + 4;
const overlaps = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
const inside = (box, area) => !area || (box[0] >= area[0] && box[2] <= area[2] && box[1] >= area[1] && box[3] <= area[3]);
// A label keeps this far in from the map's edges
const EDGE_PX = 4;

/**
 * The marks laid out at a zoom of `pxPerUnit` screen pixels a map unit: each one's `dx`, its
 * pin's step sideways from its spot when it would cover a pin placed before it (stops on one
 * spot, or close enough on a phone's narrow map: 15 Dec 2026, Florence's pin hid Cinque
 * Terre's), the nearest step that's clear; and its label's `side`, right of its pin
 * if that's clear of every pin and label already placed, and inside the map's `view` ({ x, y,
 * w, h } in map units, when given), else left, else none (its number still shows, and the
 * stops' list names it: 15 Dec 2026, a phone's narrow map cut "New York" off at its edge).
 * Earlier stops are placed first.
 */
export function layoutStopMarks(marks, pxPerUnit, view = null) {
  const area = view
    ? [view.x * pxPerUnit + EDGE_PX, view.y * pxPerUnit + EDGE_PX, (view.x + view.w) * pxPerUnit - EDGE_PX, (view.y + view.h) * pxPerUnit - EDGE_PX]
    : null;
  const pins = [];
  const laid = marks.map((mark) => {
    const [x, y] = [mark.x * pxPerUnit, mark.y * pxPerUnit];
    const boxAt = (dx) => [x + dx - PIN.HALF_WIDTH, y + PIN.TOP, x + dx + PIN.HALF_WIDTH, y];
    const dx = STEPS.find((step) => !pins.some((box) => overlaps(box, boxAt(step)))) ?? 0;
    pins.push(boxAt(dx));
    return { ...mark, dx };
  });
  const screen = (mark) => ({ x: mark.x * pxPerUnit + mark.dx, y: mark.y * pxPerUnit });
  const taken = [...pins];
  return laid.map((mark) => {
    const p = screen(mark);
    const width = labelWidth(mark);
    const top = p.y + LABEL.TOP;
    const bottom = p.y + (mark.days ? LABEL.DAYS_Y + 4 : LABEL.NAME_Y + 5);
    const boxes = {
      right: [p.x + LABEL.GAP, top, p.x + LABEL.GAP + width, bottom],
      left: [p.x - LABEL.GAP - width, top, p.x - LABEL.GAP, bottom],
    };
    const side = ['right', 'left'].find((s) => inside(boxes[s], area) && !taken.some((box) => overlaps(box, boxes[s]))) || null;
    if (side) taken.push(boxes[side]);
    return { ...mark, side };
  });
}
