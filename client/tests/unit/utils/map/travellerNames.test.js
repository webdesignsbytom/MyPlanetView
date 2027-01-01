// An account's name as a traveller's first and last names (utils/map/travellerNames.js; 2 Jan 2027,
// the browser test run's finding 5), the same as the server's copy, which names the default map's
// traveller at sign-up (server/src/utils/travellerNames.js).
import { describe, expect, it } from 'vitest';
import { splitFullName } from '@/utils/map/travellerNames';
import { splitFullName as serverSplit } from '../../../../../server/src/utils/travellerNames.js';

const CASES = [
  ['Riley', { firstName: 'Riley', lastName: '' }],
  ['Riley Morgan', { firstName: 'Riley', lastName: 'Morgan' }],
  ['Riley Anne Morgan', { firstName: 'Riley', lastName: 'Anne Morgan' }],
  ['  Riley \t Anne   Morgan  ', { firstName: 'Riley', lastName: 'Anne Morgan' }],
  ['', { firstName: '', lastName: '' }],
  ['   ', { firstName: '', lastName: '' }],
  [null, { firstName: '', lastName: '' }],
  [undefined, { firstName: '', lastName: '' }],
];

describe('splitFullName', () => {
  it('puts the first word in the first name and the rest in the last name', () => {
    for (const [name, names] of CASES) expect(splitFullName(name)).toEqual(names);
  });

  it('splits as the server does', () => {
    for (const [name] of CASES) expect(splitFullName(name)).toEqual(serverSplit(name));
  });
});
