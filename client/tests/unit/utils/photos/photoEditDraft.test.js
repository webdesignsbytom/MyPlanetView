// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  NO_LANDMARK_CHANGES,
  addTypedTags,
  chooseLandmark,
  confirmLandmark,
  draftedLandmarks,
  hasConfirmedLandmark,
  landmarkSteps,
  removeLandmark,
  splitTyping,
  tagsFull,
} from '@/utils/photos/photoEditDraft';

// 19 Dec 2026, the user's wish: "tags should be able to be made all at once with comma seperation for each tag"
describe('tags typed at once', () => {
  it('adds every comma-parted tag, cleaned, repeats and empty ones left out', () => {
    expect(addTypedTags([], 'tag,othertag,')).toEqual(['tag', 'othertag']);
    expect(addTypedTags(['Sunset'], ' sunset , #beach,, boat   trip ')).toEqual(['Sunset', 'beach', 'boat trip']);
    // A Chinese or Japanese keyboard's commas part them too
    expect(addTypedTags([], '海，山、川')).toEqual(['海', '山', '川']);
    expect(addTypedTags(['a'], '')).toEqual(['a']);
  });

  it('never goes past 20', () => {
    const nineteen = Array.from({ length: 19 }, (_, i) => `t${i}`);
    expect(addTypedTags(nineteen, 'x, y, z')).toHaveLength(20);
    expect(tagsFull(addTypedTags(nineteen, 'x, y'))).toBe(true);
    expect(tagsFull(nineteen)).toBe(false);
  });

  it('splits what’s typed at its last comma', () => {
    expect(splitTyping('beach')).toEqual({ done: '', rest: 'beach', separated: false });
    expect(splitTyping('beach,')).toEqual({ done: 'beach', rest: '', separated: true });
    expect(splitTyping('a, b, c')).toEqual({ done: 'a, b', rest: ' c', separated: true });
  });
});

// 19 Dec 2026, the user's wishes: Save does all the saving, and a photo is at one landmark
describe('the landmarks’ draft', () => {
  const MATCHED = [
    { id: 'eiffel', name: 'Eiffel Tower', confirmed: false },
    { id: 'louvre', name: 'Louvre', confirmed: true },
    { id: 'versailles', name: 'Versailles', confirmed: false },
  ];

  it('shows the photo’s landmarks as the draft would leave them', () => {
    const draft = confirmLandmark(removeLandmark(NO_LANDMARK_CHANGES, 'louvre'), 'eiffel');
    expect(draftedLandmarks(MATCHED, draft)).toEqual([
      { id: 'eiffel', name: 'Eiffel Tower', confirmed: true },
      { id: 'versailles', name: 'Versailles', confirmed: false },
    ]);
    expect(draftedLandmarks(MATCHED, NO_LANDMARK_CHANGES)).toEqual(MATCHED);
  });

  it('knows when the photo has its landmark, so there’s none to add', () => {
    expect(hasConfirmedLandmark(MATCHED, NO_LANDMARK_CHANGES)).toBe(true);
    expect(hasConfirmedLandmark(MATCHED, removeLandmark(NO_LANDMARK_CHANGES, 'louvre'))).toBe(false);
    expect(hasConfirmedLandmark([MATCHED[0]], confirmLandmark(NO_LANDMARK_CHANGES, 'eiffel'))).toBe(true);
  });

  it('drops one chosen to add when a suggestion is said to be right, and a tick when it comes off', () => {
    const chosen = chooseLandmark(NO_LANDMARK_CHANGES, 'arc');
    expect(confirmLandmark(chosen, 'eiffel')).toEqual({ remove: [], confirm: ['eiffel'], add: '' });
    expect(removeLandmark(confirmLandmark(NO_LANDMARK_CHANGES, 'eiffel'), 'eiffel')).toEqual({ remove: ['eiffel'], confirm: [], add: '' });
    expect(chooseLandmark(chosen, '')).toEqual(NO_LANDMARK_CHANGES);
  });

  it('turns the draft into Save’s steps: take off, confirm, then add', () => {
    const suggested = [MATCHED[0], MATCHED[2]];
    const draft = { remove: ['versailles'], confirm: [], add: 'arc' };
    expect(landmarkSteps(suggested, draft)).toEqual([
      { type: 'remove', id: 'versailles' },
      { type: 'add', id: 'arc' },
    ]);
    expect(landmarkSteps(MATCHED, { remove: ['louvre'], confirm: ['eiffel'], add: '' })).toEqual([
      { type: 'remove', id: 'louvre' },
      { type: 'confirm', id: 'eiffel' },
    ]);
    expect(landmarkSteps(MATCHED, NO_LANDMARK_CHANGES)).toEqual([]);
  });

  it('never adds one beside the photo’s own landmark', () => {
    expect(landmarkSteps(MATCHED, chooseLandmark(NO_LANDMARK_CHANGES, 'arc'))).toEqual([]);
  });

  it('repeats nothing already done, for a Save tried again', () => {
    const afterPartly = [{ id: 'eiffel', name: 'Eiffel Tower', confirmed: true }];
    const draft = { remove: ['versailles'], confirm: ['eiffel'], add: '' };
    expect(landmarkSteps(afterPartly, draft)).toEqual([]);
    expect(landmarkSteps([{ id: 'arc', confirmed: true }], { remove: [], confirm: [], add: 'arc' })).toEqual([]);
  });
});
