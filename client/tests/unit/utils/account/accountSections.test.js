// The account page's sections and groups (src/utils/account/accountSections.js; 19 Dec 2026, the
// user's wish: the page redesigned, "more of a data page then a show off page")
// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { ACCOUNT_GROUPS, ACCOUNT_SECTIONS, accountGroups, currentSection, groupKicker, groupLabel, sectionHeadingId, sectionId } from '@/utils/account/accountSections';

describe('the account page’s sections', () => {
  it('are thirteen, each in one of the four groups, in the groups’ order, the delete one last and red', () => {
    expect(ACCOUNT_SECTIONS.map((section) => section.id)).toEqual([
      'profile',
      'email',
      'password',
      'two-step',
      'sessions',
      'plan',
      'gifts',
      'invite',
      'postcards',
      'import',
      'emails',
      'data',
      'delete',
    ]);
    const groupIds = ACCOUNT_GROUPS.map((group) => group.id);
    for (const section of ACCOUNT_SECTIONS) expect(groupIds).toContain(section.group);
    // Never a group's sections apart on the page
    expect(accountGroups().flatMap((group) => group.sections)).toEqual([...ACCOUNT_SECTIONS]);
    expect(accountGroups().map((group) => [group.label, group.sections.length])).toEqual([
      ['You', 5],
      ['Membership', 3],
      ['Your travels', 2],
      ['Privacy', 3],
    ]);
    expect(ACCOUNT_SECTIONS.filter((section) => section.danger).map((section) => section.id)).toEqual(['delete']);
  });

  // 20 Dec 2026, the user's wish: each card headed as a country's ticket, its group over its title
  // and a line under it
  it('each say in one sentence what they’re for, and name their group', () => {
    for (const section of ACCOUNT_SECTIONS) {
      expect(section.blurb).toMatch(/^[A-Z].{10,80}\.$/);
      expect(section.blurb).not.toMatch(/[—–]/);
    }
    expect(groupLabel('membership')).toBe('Membership');
    expect(groupLabel('nope')).toBe('');
  });

  // 21 Dec 2026, the user's wish: the first group's cards say "Your" over their titles; the index "You"
  it('give each card its group as its kicker, "Your" for the first group', () => {
    expect(groupKicker('you')).toBe('Your');
    expect(groupLabel('you')).toBe('You');
    expect(groupKicker('membership')).toBe('Membership');
    expect(groupKicker('travels')).toBe('Your travels');
    expect(groupKicker('nope')).toBe('');
  });

  it('keep the ids other pages link to', () => {
    expect(sectionId('plan')).toBe('account-plan');
    expect(sectionHeadingId('plan')).toBe('account-plan-heading');
  });
});

describe('currentSection', () => {
  // Each card's top from the window's top; the line a third of the way down a 900px window
  const tops = (first, gap = 500) => ACCOUNT_SECTIONS.map((_, index) => first + index * gap);

  it('is the last section whose top has reached the line, else the first', () => {
    expect(currentSection(tops(200), 300)).toBe('profile');
    expect(currentSection(tops(900), 300)).toBe('profile');
    expect(currentSection(tops(-300), 300)).toBe('email');
    expect(currentSection(tops(-2500), 300)).toBe('plan');
  });

  it('is the last section once the page is scrolled to its end', () => {
    expect(currentSection(tops(-5300), 300, true)).toBe('delete');
  });

  it('is nothing with no cards', () => {
    expect(currentSection([], 300)).toBeNull();
  });
});
