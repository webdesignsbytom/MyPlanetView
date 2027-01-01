// Leaving (docs/API.md, "Leaving"): what each owned map goes to when the account is deleted
import { MAP_BIN_DAYS, coOwnersOf, namesWords } from '@/utils/map/mapBin';
import { pluralWord } from '@/utils/functions/plural';

export const DELETE_MAP = 'DELETE';

/**
 * What a map goes to unless chosen otherwise, as the server's heirFor: its longest-standing
 * active co-owner, else editor (19 Nov 2026: a co-owner first), else a deactivated one, else
 * nobody (17 Nov 2026, the audit: a deactivated editor could be the default while an active
 * one waited).
 */
export const defaultChoiceFor = (map) => {
  const editors = [...map.members.filter((m) => m.role === 'CO_OWNER'), ...map.members.filter((m) => m.role === 'EDITOR')];
  return (editors.find((m) => m.isActive !== false) ?? editors[0])?.userId || DELETE_MAP;
};

const quoted = (names) => names.map((name) => `“${name}”`).join(', ');

/**
 * What the delete confirmation says will happen, from the choices ({ mapId: userId | 'DELETE' }).
 * A map deleted that has a co-owner goes to them in the bin for MAP_BIN_DAYS days instead, as
 * the server's releaseTravelDataForDeletedUser does, so it says that (1 Jan 2027, the accounts
 * bug hunt: it said "deleted, with every trip and photo", under the note saying otherwise).
 */
export function leavingSummary({ maps, choices, leavePhotos }) {
  const choiceOf = (map) => (map.members.length ? choices[map.id] || DELETE_MAP : DELETE_MAP);
  const nameOf = (map, userId) => map.members.find((m) => m.userId === userId)?.name || 'someone on it';
  const given = maps.filter((map) => choiceOf(map) !== DELETE_MAP);
  const dropped = maps.filter((map) => choiceOf(map) === DELETE_MAP);
  const binned = dropped.filter((map) => coOwnersOf(map).length);
  const deleted = dropped.filter((map) => !coOwnersOf(map).length);
  const keepersOf = (map) => namesWords(coOwnersOf(map).map((m) => m.name || 'your co-owner'));
  return [
    'This permanently deletes your account.',
    given.length ? `${given.map((map) => `“${map.name}” goes to ${nameOf(map, choiceOf(map))}`).join('; ')}.` : '',
    binned.length
      ? `${binned.map((map) => `“${map.name}” goes to ${keepersOf(map)} in the bin for ${MAP_BIN_DAYS} days`).join('; ')}, so they can restore ${pluralWord(binned.length, 'it', 'them')}.`
      : '',
    deleted.length
      ? `${quoted(deleted.map((map) => map.name))} ${pluralWord(deleted.length, 'is', 'are')} deleted, with every trip and photo on ${pluralWord(deleted.length, 'it', 'them')}.`
      : '',
    leavePhotos ? 'Your photos on other people’s maps stay there.' : 'Your photos on other people’s maps are deleted.',
    'It cannot be undone.',
  ]
    .filter(Boolean)
    .join(' ');
}

/** The PUT /users/leaving-plan body from the choices ({ mapId: userId | 'DELETE' }). */
export const leavingPlanFrom = (maps, choices, leavePhotos) => ({
  maps: maps.map((map) => {
    const choice = map.members.length ? choices[map.id] || DELETE_MAP : DELETE_MAP;
    return choice === DELETE_MAP ? { mapId: map.id, action: 'DELETE' } : { mapId: map.id, action: 'TRANSFER', toUserId: choice };
  }),
  leavePhotos,
});
