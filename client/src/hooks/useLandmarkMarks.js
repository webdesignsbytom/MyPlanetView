import { createContext, useContext } from 'react';

// The map's landmark marks (docs/API.md "Collecting"), for the checklists deep in its panels:
// `stamped` (a Set: the passport's, from a confirmed photo), `ticked` (a Set: "been here"),
// and `onToggle(landmarkId, been, { modelId })` for an editor (null otherwise; `modelId` when
// ticked on a landmark model's card, so a first stamp's celebration shows that model). `onPhotoStamped(landmarkId,
// photo)`: a photo's landmark was just confirmed (the photo viewer's landmark list), which the
// map page celebrates when it's the landmark's first stamp (null elsewhere: the trip page).
// `beenOn`: each tick's day, `{ [landmarkId]: 'YYYY-MM-DD' }`, and `onSetBeenOn(landmarkId, day
// | null, was)` for an editor (null otherwise) (2 Jan 2027, the user: a tick gets the day they
// were there, so the year in travel counts it). The map page provides it.
const NONE = Object.freeze({ stamped: new Set(), ticked: new Set(), beenOn: {}, onToggle: null, onSetBeenOn: null, onPhotoStamped: null });

export const LandmarkMarksContext = createContext(NONE);

export default function useLandmarkMarks() {
  return useContext(LandmarkMarksContext);
}
