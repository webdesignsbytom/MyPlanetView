// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { mapOwnTravellerIds, othersOnMap } from '@/utils/map/mapPeople';
import { mapOwnTravellerIds as serverRule } from '../../../../../server/src/utils/mapPeople.js';

// 15 Dec 2026, the user's wish: a moment on Maya's own map is never "with Maya"
const TRAVELLERS = [
  { id: 'sam', userId: 'u-owner' },
  { id: 'alex', userId: 'u-co' },
  { id: 'mia', userId: null },
  { id: 'jo', userId: 'u-editor' },
];

describe('mapOwnTravellerIds', () => {
  it('is the owner’s and the co-owners’ travellers', () => {
    expect([...mapOwnTravellerIds(TRAVELLERS, { groupType: 'FAMILY', ownerId: 'u-owner', coOwnerIds: ['u-co'] })]).toEqual(['sam', 'alex']);
    expect([...mapOwnTravellerIds(TRAVELLERS, { groupType: 'FAMILY', ownerId: 'u-owner' })]).toEqual(['sam']);
  });

  it('is a solo map’s one traveller and a couple’s two, whoever they’re linked to', () => {
    expect([...mapOwnTravellerIds([{ id: 'maya', userId: null }], { groupType: 'SOLO', ownerId: 'u-owner' })]).toEqual(['maya']);
    expect([...mapOwnTravellerIds(TRAVELLERS.slice(0, 2), { groupType: 'COUPLE', ownerId: 'nobody' })]).toEqual(['sam', 'alex']);
  });

  it('is the server’s rule', () => {
    for (const map of [
      { groupType: 'FAMILY', ownerId: 'u-owner', coOwnerIds: ['u-co', 'u-editor'] },
      { groupType: 'COUPLE', ownerId: 'u-nobody' },
      { groupType: 'FAMILY', ownerId: 'u-nobody' },
      { groupType: 'SOLO', ownerId: 'u-owner' },
    ]) {
      expect([...mapOwnTravellerIds(TRAVELLERS, map)]).toEqual([...serverRule(TRAVELLERS, map)]);
    }
  });
});

describe('othersOnMap', () => {
  it('is everyone but the map’s own people', () => {
    expect(othersOnMap([{ id: 'a', ownsMap: true }, { id: 'b', ownsMap: false }, { id: 'c' }]).map((t) => t.id)).toEqual(['b', 'c']);
    expect(othersOnMap()).toEqual([]);
  });
});
