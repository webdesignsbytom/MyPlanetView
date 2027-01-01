// 2 Jan 2027, the browser test run's finding 38: a visitor reads the owner's first name where the
// map's own people read "your"
import { describe, expect, it } from 'vitest';
import { mapWhose, myOr, yoursOr } from '@/utils/map/mapOwnerWords';

describe('mapWhose', () => {
  it('is no one for the map’s own people, whatever the owner’s name', () => {
    expect(mapWhose({ visitor: false, ownerName: 'Riley Morgan' })).toBeNull();
    expect(mapWhose()).toBeNull();
  });

  it('is the owner’s first name for a visitor', () => {
    expect(mapWhose({ visitor: true, ownerName: 'Riley Morgan' })).toBe('Riley');
    expect(mapWhose({ visitor: true, ownerName: '  Riley   Anne Morgan ' })).toBe('Riley');
    expect(mapWhose({ visitor: true, ownerName: 'Maximilianabartholomewina' })).toBe('Maximilianabartholomewina');
  });

  it('is empty for a visitor when the map has no owner’s name', () => {
    for (const ownerName of [null, undefined, '', '   ']) expect(mapWhose({ visitor: true, ownerName })).toBe('');
  });
});

describe('yoursOr and myOr', () => {
  it('say “your” and “my” for the map’s own people', () => {
    expect(yoursOr(null)).toBe('Your');
    expect(yoursOr(undefined, { lower: true })).toBe('your');
    expect(myOr(null)).toBe('my');
  });

  it('name the owner to a visitor, with the curly apostrophe', () => {
    expect(yoursOr('Riley')).toBe('Riley’s');
    expect(yoursOr('Riley', { lower: true })).toBe('Riley’s');
    expect(myOr('Riley')).toBe('Riley’s');
  });

  it('say “this map’s” to a visitor when there’s no name', () => {
    expect(yoursOr('')).toBe('This map’s');
    expect(yoursOr('', { lower: true })).toBe('this map’s');
    expect(myOr('')).toBe('this map’s');
  });
});
