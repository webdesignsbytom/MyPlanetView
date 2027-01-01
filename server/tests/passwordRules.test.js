import { describe, it, expect } from 'vitest';
import {
  PASSWORD_MAX_LENGTH,
  PASSWORD_MIN_LENGTH,
  PASSWORD_REGEX,
  PASSWORD_RULES_MESSAGE,
  isValidPassword,
  passwordProblem,
} from '../src/utils/passwordRules.js';

describe('isValidPassword', () => {
  it('takes a password with an uppercase letter, a number and a special character', () => {
    for (const ok of ['Password1!', 'Abcdef1-', 'Ünïcode-Pass1', 'With Space-1', `A1-${'x'.repeat(PASSWORD_MAX_LENGTH - 3)}`]) {
      expect(isValidPassword(ok), ok).toBe(true);
    }
  });

  it('refuses anything that breaks a rule', () => {
    const bad = [
      'aaaaaaaa', // the audit's example
      'Abc-12', // too short
      'abcdefg-1', // no uppercase
      'Abcdefgh-', // no number
      'Abcdefgh1', // no special character
      'Abcd/efg-1', // slash
      String.raw`Abcd\efg-1`, // backslash
      `Abcd'efg-1`, // quote
      'Abcd"efg-1', // double quote
      'Abcd\nefg-1', // a line break
      `A1-${'x'.repeat(PASSWORD_MAX_LENGTH - 2)}`, // 129 characters
      '',
      null,
      undefined,
      12345678,
    ];
    for (const password of bad) expect(isValidPassword(password), String(password)).toBe(false);
  });

  it('matches the client pattern and lengths', () => {
    // client/src/utils/regex/regex.js
    expect(PASSWORD_REGEX.source).toBe(String.raw`^(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s])(?!.*[\\/'"]).{8,}$`);
    expect(PASSWORD_MIN_LENGTH).toBe(8);
    expect(PASSWORD_MAX_LENGTH).toBe(128);
  });
});

// 2 Jan 2027, the browser test run's finding 2: the 400 says which rule a password breaks
describe('passwordProblem', () => {
  it('is null exactly when isValidPassword takes the password', () => {
    const all = ['Password1!', 'With Space-1', 'aaaaaaaa', 'Abc-12', 'Abcd/efg-1', 'Abcd\nefg-1', `A1-${'x'.repeat(PASSWORD_MAX_LENGTH - 2)}`, '', null, 12345678];
    for (const password of all) expect(passwordProblem(password) === null, String(password)).toBe(isValidPassword(password));
  });

  it('names each rule broken, in the rules message’s own words', () => {
    expect(passwordProblem('abcdefg-1')).toBe('Your password needs an uppercase letter.');
    expect(passwordProblem('Abcdefgh-')).toBe('Your password needs a number.');
    expect(passwordProblem('Abcdefgh1')).toBe('Your password needs a special character.');
    expect(passwordProblem('aaaaaaaa')).toBe('Your password needs an uppercase letter, a number and a special character.');
    expect(passwordProblem('Abc-12')).toBe('Your password is too short: use 8 to 128 characters.');
    expect(passwordProblem('abc')).toBe('Your password is too short: use 8 to 128 characters. It needs an uppercase letter, a number and a special character.');
    expect(passwordProblem(`A1-${'x'.repeat(PASSWORD_MAX_LENGTH - 2)}`)).toBe('Your password is too long: use 8 to 128 characters.');
    for (const banned of ['/', '\\', "'", '"']) {
      expect(passwordProblem(`Abcd${banned}efg-1`), banned).toBe('Your password can’t use / \\ " or \'.');
    }
    // A banned character isn't the special one the rule asks for
    expect(passwordProblem('Abcd/efg1')).toBe('Your password needs a special character. It can’t use / \\ " or \'.');
  });

  it('asks for one when there is none, and gives the whole rule for what the words don’t cover', () => {
    expect(passwordProblem('')).toBe(`Enter a password. ${PASSWORD_RULES_MESSAGE}`);
    expect(passwordProblem(null)).toBe(`Enter a password. ${PASSWORD_RULES_MESSAGE}`);
    expect(passwordProblem('Abcd\nefg-1')).toBe(PASSWORD_RULES_MESSAGE);
  });
});
