// The seed's special accounts (prisma/seed/data/specialAccounts.js): their passwords, and the
// check that each is written as the seed expects.
import { describe, expect, it } from 'vitest';
import { mapsNamed, seedPassword, specialAccountProblem, travellerFields } from '../prisma/seed/specialAccountRules.js';
import { SPECIAL_ACCOUNTS } from '../prisma/seed/data/specialAccounts.js';
import { isValidPassword } from '../src/utils/passwordRules.js';

const account = (over = {}) => ({
  email: 'friend@example.com',
  name: 'Friend',
  membership: { plan: 'REGULAR', forLife: true, extraMaps: 0 },
  maps: [{ name: 'My map', groupType: 'SOLO', travellers: ['Friend'] }],
  ...over,
});

describe('special account passwords', () => {
  it('meets the site’s password rules, and is new every time', () => {
    const passwords = Array.from({ length: 200 }, seedPassword);
    for (const password of passwords) {
      expect(isValidPassword(password)).toBe(true);
      // 8 characters: one uppercase letter, one special character (never a hyphen), the rest
      // lowercase letters and numbers, at least one of each
      expect(password).toMatch(/^[A-Za-z2-9!@#$%&*?]{8}$/);
      expect(password.match(/[A-Z]/g)).toHaveLength(1);
      expect(password.match(/[!@#$%&*?]/g)).toHaveLength(1);
      expect(password).toMatch(/[a-z]/);
      expect(password).toMatch(/\d/);
      expect(password).not.toContain('-');
      // Nothing easily mixed up when read out
      expect(password).not.toMatch(/[01OIlo]/);
    }
    expect(new Set(passwords).size).toBe(passwords.length);
  });

  it('puts the uppercase letter and the special character anywhere, not always in one place', () => {
    const passwords = Array.from({ length: 200 }, seedPassword);
    expect(new Set(passwords.map((p) => p.search(/[A-Z]/))).size).toBeGreaterThan(1);
    expect(new Set(passwords.map((p) => p.search(/[!@#$%&*?]/))).size).toBeGreaterThan(1);
  });
});

const BUSINESS_FOR_LIFE = [
  ['mandy@myplanetview.me', 'Mandy'],
  ['alexbrockington@myplanetview.me', 'Alex Brockington'],
  ['vladana@myplanetview.me', 'Vladana'],
  ['benhq@myplanetview.me', 'Ben HQ'],
  ['ione@myplanetview.me', 'Ione'],
  ['chloeg@myplanetview.me', 'Chloe G'],
  ['jesssaunders@myplanetview.me', 'Jess Saunders'],
  ['harper@myplanetview.me', 'Harper'],
  ['josh@myplanetview.me', 'Josh'],
  ['indigorose@myplanetview.me', 'Indigo Rose'],
  ['mar@myplanetview.me', 'Mar'],
  ['phoenix@myplanetview.me', 'Phoenix'],
  ['asal@myplanetview.me', 'Asal'],
  ['ellab@myplanetview.me', 'Ella B'],
  ['alexb@myplanetview.me', 'Alex B'],
  ['robb@myplanetview.me', 'Rob B'],
];

describe('the Business for life accounts', () => {
  it('has each, Business free for life on a solo main map, as a paying Business member has it', () => {
    for (const [email, name] of BUSINESS_FOR_LIFE) {
      const written = SPECIAL_ACCOUNTS.find((a) => a.email === email);
      const first = name.split(' ')[0];
      expect(written).toMatchObject({ name, membership: { plan: 'REGULAR', forLife: true, extraMaps: 0 } });
      expect(written.role).toBeUndefined();
      expect(written.maps).toEqual([{ name: `${first}'s travels`, groupType: 'SOLO', travellers: [first] }]);
    }
  });

  it('has no one else on Business, and Chloe, Sam, Laura and Gigie on First Class', () => {
    const business = SPECIAL_ACCOUNTS.filter((a) => a.membership?.plan === 'REGULAR').map((a) => a.email);
    const firstClass = SPECIAL_ACCOUNTS.filter((a) => a.membership?.plan === 'PREMIUM').map((a) => a.email);
    expect(business).toEqual(BUSINESS_FOR_LIFE.map(([email]) => email));
    expect(firstClass).toEqual([
      'chloe@myplanetview.me',
      'sam@myplanetview.me',
      'laura44b@aol.com',
      'gigie@myplanetview.me',
    ]);
  });
});

describe('special accounts as written', () => {
  it('has every account in the seed written correctly', () => {
    for (const written of SPECIAL_ACCOUNTS) expect(specialAccountProblem(written)).toBeNull();
    expect(new Set(SPECIAL_ACCOUNTS.map((a) => a.email.toLowerCase())).size).toBe(SPECIAL_ACCOUNTS.length);
  });

  it('has Chloe on First Class for life on her solo, couple’s and family maps', () => {
    const chloe = SPECIAL_ACCOUNTS.find((a) => a.email === 'chloe@myplanetview.me');
    expect(chloe.membership).toMatchObject({ plan: 'PREMIUM', forLife: true, extraMaps: 0 });
    expect(chloe.maps.map((m) => [m.groupType, m.travellers])).toEqual([
      ['SOLO', ['Chloe']],
      ['COUPLE', ['Chloe', 'Vladana']],
      ['FAMILY', ['Chloe', 'Vladana', 'Luka']],
    ]);
  });

  it('has Sam on the same, with a solo and a couple’s map and no family map yet', () => {
    const sam = SPECIAL_ACCOUNTS.find((a) => a.email === 'sam@myplanetview.me');
    expect(sam.membership).toMatchObject({ plan: 'PREMIUM', forLife: true, extraMaps: 0 });
    expect(sam.maps.map((m) => [m.groupType, m.travellers])).toEqual([
      ['SOLO', ['Sam']],
      ['COUPLE', ['Sam', 'Alex']],
    ]);
  });

  it('has Laura on the same, with a solo map', () => {
    const laura = SPECIAL_ACCOUNTS.find((a) => a.email === 'laura44b@aol.com');
    expect(laura).toMatchObject({ name: 'Laura', membership: { plan: 'PREMIUM', forLife: true, extraMaps: 0 } });
    expect(laura.maps.map((m) => [m.groupType, m.travellers])).toEqual([['SOLO', ['Laura']]]);
  });

  it('has Gigie on the same, with a solo map', () => {
    const gigie = SPECIAL_ACCOUNTS.find((a) => a.email === 'gigie@myplanetview.me');
    expect(gigie).toMatchObject({ name: 'Gigie', membership: { plan: 'PREMIUM', forLife: true, extraMaps: 0 } });
    expect(gigie.role).toBeUndefined();
    expect(gigie.maps).toEqual([{ name: "Gigie's travels", groupType: 'SOLO', travellers: ['Gigie'] }]);
  });

  it('takes a membership for life or for some months, with extra maps, or none', () => {
    expect(specialAccountProblem(account())).toBeNull();
    expect(specialAccountProblem(account({ membership: { plan: 'PREMIUM', months: 24, extraMaps: 3 } }))).toBeNull();
    expect(specialAccountProblem(account({ membership: null }))).toBeNull();
    for (const membership of [
      { plan: 'FREE', forLife: true },
      { plan: 'PREMIUM' },
      { plan: 'PREMIUM', forLife: true, months: 12 },
      { plan: 'PREMIUM', months: 0 },
      { plan: 'PREMIUM', forLife: true, extraMaps: -1 },
      { plan: 'PREMIUM', forLife: true, extraMaps: 1.5 },
    ]) {
      expect(specialAccountProblem(account({ membership }))).toMatch(/^friend@example\.com: /);
    }
  });

  it('takes a role, a user when left out', () => {
    expect(specialAccountProblem(account({ role: 'DEVELOPER' }))).toBeNull();
    expect(specialAccountProblem(account({ role: 'ADMIN' }))).toBeNull();
    expect(specialAccountProblem(account({ role: 'SUPERADMIN' }))).toMatch(/role is USER, ADMIN, DEVELOPER/);
  });

  it('needs an address, a name and maps with a kind and travellers', () => {
    expect(specialAccountProblem(account({ email: 'friend' }))).toMatch(/email/);
    expect(specialAccountProblem(account({ name: ' ' }))).toMatch(/needs a name/);
    expect(specialAccountProblem(account({ maps: [] }))).toMatch(/at least one map/);
    expect(specialAccountProblem(account({ maps: [{ name: 'M', groupType: 'GROUP', travellers: ['A'] }] }))).toMatch(/SOLO, COUPLE, FAMILY/);
    expect(specialAccountProblem(account({ maps: [{ name: 'M', groupType: 'SOLO', travellers: [] }] }))).toMatch(/needs a traveller/);
    expect(specialAccountProblem(account({ maps: [{ name: 'M', groupType: 'SOLO', travellers: [{ name: 'A', birthDate: '2026-13-40' }] }] }))).toMatch(/birth date/);
  });

  it('takes an account with its maps left out: just the account, its map left to set up', () => {
    const { maps, ...justTheAccount } = account();
    expect(maps).not.toBeUndefined();
    expect(specialAccountProblem(justTheAccount)).toBeNull();
    // Written but empty is still a mistake
    expect(specialAccountProblem({ ...justTheAccount, maps: [] })).toMatch(/at least one map/);
    expect(specialAccountProblem({ ...justTheAccount, maps: null })).toMatch(/at least one map/);
  });

  it('seeds the maps as written, whatever the site’s limits', () => {
    // A couple's map with three people: the site wouldn't let you, the seed does
    expect(specialAccountProblem(account({ maps: [{ name: 'M', groupType: 'COUPLE', travellers: ['A', 'B', 'C'] }] }))).toBeNull();
  });
});

describe('travellers as written', () => {
  it('takes a first name or the details', () => {
    expect(travellerFields('Luka')).toEqual({ name: 'Luka', lastName: null, birthDate: null });
    expect(travellerFields({ name: ' Luka ', lastName: 'Novak', birthDate: '2026-05-01' })).toEqual({
      name: 'Luka',
      lastName: 'Novak',
      birthDate: new Date('2026-05-01T00:00:00.000Z'),
    });
  });
});

describe('an account’s maps by name', () => {
  const solo = { id: 'a', name: 'My world' };
  const couple = { id: 'b', name: 'Our travels' };
  const family = { id: 'c', name: 'The family' };

  it('finds each map by its name, whatever order they came back in', () => {
    // As two maps made in the same millisecond can come back from an order by date
    const names = ['My world', 'Our travels', 'The family'];
    expect(mapsNamed([solo, couple, family], names)).toEqual([solo, couple, family]);
    expect(mapsNamed([solo, family, couple], names)).toEqual([solo, couple, family]);
    expect(mapsNamed([family, couple, solo], names)).toEqual([solo, couple, family]);
  });

  it('says which name has no map', () => {
    expect(() => mapsNamed([solo, couple], ['My world', 'The family'])).toThrow('No map named "The family"');
  });
});
