import { describe, expect, it } from 'vitest';
import { isTextValue, namesAnyField } from '../src/utils/changeBody.js';

describe('namesAnyField', () => {
  const FIELDS = ['title', 'hidden'];

  it('is true for an object naming one of the fields, whatever its value', () => {
    expect(namesAnyField({ title: 'Lisbon' }, FIELDS)).toBe(true);
    expect(namesAnyField({ hidden: false }, FIELDS)).toBe(true);
    expect(namesAnyField({ title: null }, FIELDS)).toBe(true);
    expect(namesAnyField({ title: '', other: 1 }, FIELDS)).toBe(true);
  });

  it('is false for nothing, a list, text, or an object naming none of them', () => {
    for (const body of [undefined, null, [], ['title'], 'title', 42, true, {}, { other: 1 }, { title: undefined }]) {
      expect(namesAnyField(body, FIELDS)).toBe(false);
    }
  });

  it('never counts a field only inherited, as from a "__proto__" key', () => {
    expect(namesAnyField(JSON.parse('{"__proto__":{"title":"x"}}'), FIELDS)).toBe(false);
    expect(namesAnyField(Object.create({ title: 'x' }), FIELDS)).toBe(false);
  });
});

describe('isTextValue', () => {
  it('takes a field left out, null, text or a number', () => {
    for (const value of [undefined, null, '', 'Lisbon', 0, 42, -1.5]) expect(isTextValue(value)).toBe(true);
  });

  it('refuses an object, a list, true or false, and a number that is no number', () => {
    for (const value of [{}, { a: 1 }, [], ['x'], true, false, Infinity, NaN, () => 'x']) expect(isTextValue(value)).toBe(false);
  });
});
