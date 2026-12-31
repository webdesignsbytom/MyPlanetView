import { describe, expect, it } from 'vitest';
import { DELETE_MAP, defaultChoiceFor, leavingPlanFrom, leavingSummary } from '@/utils/plans/leaving';

const member = (userId, role, isActive = true) => ({ userId, role, isActive });

describe('defaultChoiceFor', () => {
  it('hands a map to its longest-standing active co-owner first', () => {
    const map = { members: [member('ed', 'EDITOR'), member('co1', 'CO_OWNER', false), member('co2', 'CO_OWNER')] };
    expect(defaultChoiceFor(map)).toBe('co2');
  });

  it('else to the first active editor, never a viewer', () => {
    expect(defaultChoiceFor({ members: [member('v', 'VIEWER'), member('ed1', 'EDITOR', false), member('ed2', 'EDITOR')] })).toBe('ed2');
  });

  it('else to a deactivated co-owner or editor, before deleting', () => {
    expect(defaultChoiceFor({ members: [member('ed', 'EDITOR', false), member('co', 'CO_OWNER', false)] })).toBe('co');
    expect(defaultChoiceFor({ members: [member('v', 'VIEWER')] })).toBe(DELETE_MAP);
    expect(defaultChoiceFor({ members: [] })).toBe('DELETE');
  });
});

describe('leavingPlanFrom', () => {
  it('turns the choices into the leaving plan', () => {
    const maps = [
      { id: 'm1', members: [member('a', 'EDITOR')] },
      { id: 'm2', members: [member('b', 'EDITOR')] },
      { id: 'm3', members: [] },
      { id: 'm4', members: [member('c', 'VIEWER')] },
    ];
    const choices = { m1: 'a', m2: DELETE_MAP, m3: 'someone' };
    expect(leavingPlanFrom(maps, choices, false)).toEqual({
      maps: [
        { mapId: 'm1', action: 'TRANSFER', toUserId: 'a' },
        { mapId: 'm2', action: 'DELETE' },
        { mapId: 'm3', action: 'DELETE' },
        { mapId: 'm4', action: 'DELETE' },
      ],
      leavePhotos: false,
    });
  });
});

// The delete confirmation's words (1 Jan 2027): a co-owned map deleted goes to its co-owner's
// bin instead, as the server does, so it never says "deleted, with every trip and photo"
describe('leavingSummary', () => {
  const named = (userId, name, role) => ({ userId, name, role, isActive: true });
  const maps = [
    { id: 'm1', name: 'Family', members: [named('a', 'Alex', 'EDITOR')] },
    { id: 'm2', name: 'Shared', members: [named('s', 'Sam', 'CO_OWNER'), named('j', 'Jo', 'CO_OWNER')] },
    { id: 'm3', name: 'Solo', members: [] },
  ];

  it('says what goes where, and that a co-owned map goes to their bin', () => {
    const words = leavingSummary({ maps, choices: { m1: 'a', m2: DELETE_MAP }, leavePhotos: true });
    expect(words).toBe(
      'This permanently deletes your account. “Family” goes to Alex. “Shared” goes to Sam and Jo in the bin for 30 days, so they can restore it. ' +
        '“Solo” is deleted, with every trip and photo on it. Your photos on other people’s maps stay there. It cannot be undone.',
    );
    expect(words).not.toContain('“Shared” is deleted');
  });

  it('counts the bin and the deleted maps in the plural', () => {
    const two = [
      ...maps,
      { id: 'm4', name: 'Pair', members: [named('k', '', 'CO_OWNER')] },
      { id: 'm5', name: 'Alone', members: [named('v', 'Vic', 'VIEWER')] },
    ];
    const words = leavingSummary({ maps: two, choices: { m1: DELETE_MAP, m2: DELETE_MAP, m4: DELETE_MAP }, leavePhotos: false });
    expect(words).toContain('“Shared” goes to Sam and Jo in the bin for 30 days; “Pair” goes to your co-owner in the bin for 30 days, so they can restore them.');
    expect(words).toContain('“Family”, “Solo”, “Alone” are deleted, with every trip and photo on them.');
    expect(words).toContain('Your photos on other people’s maps are deleted.');
  });

  it('gives a map to the one chosen, a co-owner included', () => {
    expect(leavingSummary({ maps, choices: { m2: 'j' }, leavePhotos: true })).toContain('“Shared” goes to Jo.');
  });
});
