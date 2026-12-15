// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { tripListGroups } from '@/utils/trips/tripList';

const trip = (id, status, startDate = null, endDate = null) => ({ id, status, startDate, endDate });
const ids = (groups) => groups.map((group) => [group.key, group.title, group.trips.map((t) => t.id)]);

describe('tripListGroups', () => {
  it('puts the trips on the go, then the planned ones soonest first, under “Coming up”; the done ones newest first under “Past trips”', () => {
    const groups = tripListGroups([
      trip('old', 'COMPLETED', '2014-06-20', '2014-07-05'),
      trip('someday', 'PLANNED'),
      trip('japan', 'PLANNED', '2027-04-01', '2027-04-14'),
      trip('norway', 'ACTIVE', '2026-11-18', '2026-11-29'),
      trip('until', 'PLANNED', null, '2027-01-10'),
      trip('venice', 'COMPLETED', '2026-02-13', '2026-02-17'),
      trip('undated', 'COMPLETED'),
    ]);
    expect(ids(groups)).toEqual([
      ['coming', 'Coming up', ['norway', 'until', 'japan', 'someday']],
      ['past', 'Past trips', ['venice', 'old', 'undated']],
    ]);
  });

  it('leaves out an empty group, and has none with no trips', () => {
    expect(ids(tripListGroups([trip('a', 'COMPLETED', '2020-01-01')]))).toEqual([['past', 'Past trips', ['a']]]);
    expect(tripListGroups(null)).toEqual([]);
    expect(tripListGroups([])).toEqual([]);
  });

  it('leaves the list it was given as it was', () => {
    const trips = [trip('b', 'PLANNED', '2027-02-01'), trip('a', 'PLANNED', '2027-01-01')];
    tripListGroups(trips);
    expect(trips.map((t) => t.id)).toEqual(['b', 'a']);
  });
});
