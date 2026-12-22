// A person's disc in the share dialog (21 Dec 2026, the user's pick: the design lab's boarding pass)
import { describe, expect, it } from 'vitest';
import { initialsOf } from '@/utils/sharing/initials';

describe('initialsOf', () => {
  it('is the first and last names’ first letters, in capitals', () => {
    expect(initialsOf({ name: 'Priya Shah' })).toBe('PS');
    expect(initialsOf({ name: '  ana maría de la cruz ' })).toBe('AC');
  });
  it('is a single name’s first two letters', () => {
    expect(initialsOf({ name: 'Maya' })).toBe('MA');
  });
  it('is the address’s first two letters with no name, else a question mark', () => {
    expect(initialsOf({ email: 'sue.clarke@example.com' })).toBe('SU');
    expect(initialsOf({})).toBe('?');
    expect(initialsOf()).toBe('?');
  });
  it('never splits a letter made of two code units', () => {
    expect(initialsOf({ name: '𝒜da Lovelace' })).toBe('𝒜L');
  });
});
