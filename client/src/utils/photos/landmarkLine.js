// A landmark matched to a photo, in words: its name, and for a suggestion from the photo's
// location how far off it is: "Eiffel Tower — suggested (120 m away)", "Versailles — suggested
// (2.4 km away)". PhotoLandmarkList (to read) and PhotoLandmarkFields (the edit form).
const distanceText = (m) => (m == null ? '' : m < 1000 ? ` (${m} m away)` : ` (${(m / 1000).toFixed(1)} km away)`);

export const landmarkLine = (landmark) => (landmark.confirmed ? landmark.name : `${landmark.name} — suggested${distanceText(landmark.distanceM)}`);
