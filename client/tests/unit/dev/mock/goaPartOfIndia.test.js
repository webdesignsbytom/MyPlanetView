// @vitest-environment node
// Goa is just part of India (15 Dec 2026): a mock store saved before then has its Goa (the old
// region XG) moved onto India, as the server's migration 20261215120000_goa_part_of_india does.
import { describe, expect, it } from 'vitest';
import { foldGoaIntoIndia } from '@/dev/mock/goaPartOfIndia';

const visit = (mapId, countryCode, fields = {}) => ({
  mapId,
  countryCode,
  status: 'VISITED',
  source: 'MANUAL',
  firstVisitedOn: null,
  notes: null,
  createdAt: '2026-01-01T00:00:00.000Z',
  ...fields,
});

const store = () => ({
  visits: [
    visit('one', 'XG', { status: 'LIVED', firstVisitedOn: '2015-03-01', notes: 'Beach shacks' }),
    visit('one', 'IN', { firstVisitedOn: '2016-01-01', notes: 'Delhi' }),
    visit('two', 'XG', { status: 'WANT_TO_GO', createdAt: '2024-05-06T07:08:09.000Z' }),
    visit('two', 'FR'),
  ],
  subdivisionVisits: [],
  mapStrings: [
    { id: 's1', mapId: 'one', from: 'FR', to: 'XG' },
    { id: 's2', mapId: 'one', from: 'JP', to: 'XG' },
    { id: 's3', mapId: 'one', from: 'ES', to: 'XG' },
    { id: 's4', mapId: 'one', from: 'IN', to: 'XG' },
    { id: 's5', mapId: 'one', from: 'ES', to: 'IN' },
  ],
  goals: [
    { id: 'g1', countryCodes: ['XG', 'JP'] },
    { id: 'g2', countryCodes: ['IN', 'XG'] },
  ],
  maps: [{ id: 'one', designs: { animated: { countries: { XG: '#112233', FR: '#445566' } } } }],
  postcards: [{ code: 'P', countryCode: 'XG' }],
});

describe('foldGoaIntoIndia', () => {
  it('gives India the higher status, the earlier first visit and both notes', () => {
    const db = foldGoaIntoIndia(store());
    expect(db.visits.filter((v) => v.mapId === 'one')).toEqual([visit('one', 'IN', { status: 'LIVED', firstVisitedOn: '2015-03-01', notes: 'Delhi Goa: Beach shacks' })]);
  });

  it('gives a map with no India visit Goa’s, as it was marked', () => {
    const db = foldGoaIntoIndia(store());
    expect(db.visits.filter((v) => v.mapId === 'two')).toEqual([visit('two', 'FR'), visit('two', 'IN', { status: 'WANT_TO_GO', createdAt: '2024-05-06T07:08:09.000Z' })]);
  });

  it('keeps Goa’s status on India’s own map, as the Goa state', () => {
    expect(foldGoaIntoIndia(store()).subdivisionVisits).toEqual([
      { mapId: 'one', code: 'IN-GA', countryCode: 'IN', status: 'LIVED' },
      { mapId: 'two', code: 'IN-GA', countryCode: 'IN', status: 'WANT_TO_GO' },
    ]);
  });

  it('ties Goa’s strings to India, once each, in order', () => {
    const pairs = foldGoaIntoIndia(store()).mapStrings.map((s) => `${s.from}-${s.to}`);
    expect(pairs.sort()).toEqual(['ES-IN', 'FR-IN', 'IN-JP']);
  });

  it('puts India in Goa’s place in goals, drops Goa’s design colour and moves postcards', () => {
    const db = foldGoaIntoIndia(store());
    expect(db.goals.map((g) => g.countryCodes)).toEqual([['IN', 'JP'], ['IN']]);
    expect(db.maps[0].designs.animated.countries).toEqual({ FR: '#445566' });
    expect(db.postcards[0].countryCode).toBe('IN');
  });

  it('changes nothing in a store with no Goa, and nothing more run again', () => {
    const plain = { visits: [visit('one', 'FR')], subdivisionVisits: [], mapStrings: [{ id: 's', mapId: 'one', from: 'ES', to: 'FR' }], goals: [], maps: [], postcards: [] };
    expect(foldGoaIntoIndia(structuredClone(plain))).toEqual(plain);
    const once = foldGoaIntoIndia(store());
    expect(foldGoaIntoIndia(structuredClone(once))).toEqual(once);
  });
});
