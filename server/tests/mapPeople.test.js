import { describe, expect, it } from 'vitest';
import { mapOwnTravellerIds } from '../src/utils/mapPeople.js';

// 15 Dec 2026, the user's wish: "this is mayas personal map, its already known all of these are with maya"
describe('mapOwnTravellerIds', () => {
  const travellers = [
    { id: 'sam', userId: 'u-owner' },
    { id: 'alex', userId: 'u-co' },
    { id: 'mia', userId: null },
    { id: 'jo', userId: 'u-editor' },
  ];

  it('is the owner’s and the co-owners’ travellers, never an editor’s or one with no account', () => {
    expect([...mapOwnTravellerIds(travellers, { groupType: 'FAMILY', ownerId: 'u-owner', coOwnerIds: ['u-co'] })]).toEqual(['sam', 'alex']);
    expect([...mapOwnTravellerIds(travellers, { groupType: 'FAMILY', ownerId: 'u-owner' })]).toEqual(['sam']);
    expect([...mapOwnTravellerIds(travellers, { groupType: 'FAMILY', ownerId: null })]).toEqual([]);
  });

  it('is a solo map’s one traveller and a couple’s two, whoever they’re linked to', () => {
    expect([...mapOwnTravellerIds([{ id: 'maya', userId: null }], { groupType: 'SOLO', ownerId: 'u-owner' })]).toEqual(['maya']);
    const couple = [{ id: 'sam', userId: 'u-owner' }, { id: 'alex', userId: null }];
    expect([...mapOwnTravellerIds(couple, { groupType: 'COUPLE', ownerId: 'u-owner' })]).toEqual(['sam', 'alex']);
  });
});
