// The stops the trip planner keeps until the trip is made (19 Dec 2026, the user's wish: stops in
// the planner, as many as wanted, in many countries or several in one; PlanTripStops).

// The planner's stop forms sit in the moment form's dashed box (MomentList), with no title strip
// (19 Dec 2026, the user: "this plan form doesnt match my other form styles. like the moments form")
export const STOP_FORM_BOX = 'paper-aged grid border-2 border-dashed border-poster-brown/60 p-3';

// Each stop planned before the trip is made gets a key of its own, for the list and its form's ids
let lastKey = 0;

/**
 * A stop as the planner keeps it: the stop form's fields (`countryCode`, `landmarkId`,
 * `placeName`, `arriveOn`, `leaveOn`, `notes`), a key (`id`) and, for one from a place's ticket,
 * the place it was planned from (`placeCode`: a region's, Bali, whose stop is its country's with
 * its name as the place), which names the first stop and picks the planner's picture.
 */
export const plannedStop = (fields, placeCode = null) => ({ ...fields, id: `planned-stop-${++lastKey}`, placeCode });

const STOP_FIELDS = ['countryCode', 'landmarkId', 'placeName', 'arriveOn', 'leaveOn', 'notes'];

/** What the server is sent for a planned stop: its fields that have a value. */
export const stopBody = (stop) => Object.fromEntries(STOP_FIELDS.filter((key) => stop[key] != null && stop[key] !== '').map((key) => [key, stop[key]]));

/** The place a planned stop is of, for its name and picture: the place it was planned from, else its country. */
export const stopPlace = (stop) => (stop ? stop.placeCode || stop.countryCode : null);
