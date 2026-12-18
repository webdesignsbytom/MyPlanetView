// What an editor changes in a photo's edit dialog before pressing Save (19 Dec 2026, the user's
// wish: "having to press the + icon to save a landmark makes no sense … have the save button do all
// the saving"): its landmarks and its tags are kept here as a draft, and Save sends them with the
// rest of the form (PhotoEditForm). Cancel drops them.
import { PHOTO_TAGS_MAX, addPhotoTag } from './photoTags';

// ---- Tags ----

// Tags typed in one go are parted by commas (the user: "tags should be able to be made all at once
// with comma seperation for each tag"): the comma, and the full-width and ideographic ones a
// Chinese or Japanese keyboard types
const TAG_SEPARATOR = /[,，、]/;

/** `tags` with every comma-parted tag in `typed` added, cleaned, as addPhotoTag adds one: repeats and empty ones left out, never past PHOTO_TAGS_MAX. */
export function addTypedTags(tags, typed) {
  return String(typed ?? '')
    .split(TAG_SEPARATOR)
    .reduce((list, piece) => addPhotoTag(list, piece), tags);
}

/**
 * What's typed, split at its last comma: `done`, the tags finished before it (comma-parted, for
 * addTypedTags), `rest`, the one still being typed after it, and `separated`, whether there was a
 * comma at all. With none, `rest` is the whole of it.
 */
export function splitTyping(typed) {
  const parts = String(typed ?? '').split(TAG_SEPARATOR);
  const rest = parts.pop();
  return { done: parts.join(','), rest, separated: parts.length > 0 };
}

/** Whether a photo has as many tags as it can. */
export const tagsFull = (tags) => tags.length >= PHOTO_TAGS_MAX;

// ---- Landmarks ----

/** No change to a photo's landmarks: none to take off, no suggestion said to be right, none chosen to add. */
export const NO_LANDMARK_CHANGES = Object.freeze({ remove: [], confirm: [], add: '' });

/** The draft with a landmark taken off (a match, or a suggestion said to be right). */
export const removeLandmark = (draft, id) => ({
  ...draft,
  remove: draft.remove.includes(id) ? draft.remove : [...draft.remove, id],
  confirm: draft.confirm.filter((other) => other !== id),
});

/** The draft with a suggestion said to be right: a photo is taken at one landmark, so one chosen to add goes. */
export const confirmLandmark = (draft, id) => ({
  ...draft,
  confirm: draft.confirm.includes(id) ? draft.confirm : [...draft.confirm, id],
  add: '',
});

/** The draft with a landmark of the country chosen to add ('' for none). */
export const chooseLandmark = (draft, id) => ({ ...draft, add: id || '' });

/** The photo's landmarks as the draft would leave them: those taken off gone, suggestions said to be right confirmed. */
export function draftedLandmarks(landmarks = [], draft = NO_LANDMARK_CHANGES) {
  return landmarks
    .filter((landmark) => !draft.remove.includes(landmark.id))
    .map((landmark) => (draft.confirm.includes(landmark.id) ? { ...landmark, confirmed: true } : landmark));
}

/** Whether the photo would have its landmark (a photo is taken at one: the user's wish, 19 Dec 2026), so there's none to add. */
export const hasConfirmedLandmark = (landmarks, draft) => draftedLandmarks(landmarks, draft).some((landmark) => landmark.confirmed);

/**
 * What Save does to the landmarks, in order, against the photo as it now is (so a Save tried again
 * after one failed repeats nothing that went through): `{ type: 'remove' | 'confirm' | 'add', id }`.
 * The chosen one is added only when the photo would have no landmark of its own.
 */
export function landmarkSteps(landmarks = [], draft = NO_LANDMARK_CHANGES) {
  const has = (id) => landmarks.some((landmark) => landmark.id === id);
  const steps = [
    ...draft.remove.filter(has).map((id) => ({ type: 'remove', id })),
    ...draft.confirm.filter((id) => landmarks.some((landmark) => landmark.id === id && !landmark.confirmed)).map((id) => ({ type: 'confirm', id })),
  ];
  if (draft.add && !has(draft.add) && !hasConfirmedLandmark(landmarks, draft)) steps.push({ type: 'add', id: draft.add });
  return steps;
}
