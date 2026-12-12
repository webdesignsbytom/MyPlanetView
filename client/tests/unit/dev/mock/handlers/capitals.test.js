// Mock mode's capital cities checklist (dev/mock/handlers/capitals.js; docs/API.md "Capital
// cities", job 19): the server's routes over the store.
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { HOME_MAP, SAM_MAP, TOM_MAP, db, del, freshStore, get, put, registerAllRoutes, setVerified } from '../mockApi';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

const PARIS = 'Q90';
const EDINBURGH = 'Q23436';
const ROME = 'Q220';
const visit = (code) => db().visits.find((v) => v.mapId === HOME_MAP && v.countryCode === code);
const ticked = async () => (await get(`/api/maps/${HOME_MAP}`)).data.map.tickedCapitalKeys;

describe('the seed', () => {
  it('has four capitals ticked on the demo map, only in places it has been to', async () => {
    expect(await ticked()).toEqual(['Q84', 'Q1761', 'Q597', 'Q5465']);
    for (const code of ['GB', 'IE', 'PT', 'ZA']) expect(visit(code)?.status).toMatch(/VISITED|LIVED/);
  });
});

describe('ticking a capital "been here"', () => {
  it('ticks it once, last in order, and marks its place visited', async () => {
    const { data } = await put(`/api/maps/${HOME_MAP}/capitals/${PARIS}/been`);
    expect(data).toEqual({ capitalKey: PARIS, been: true, countryCode: 'FR' });
    await put(`/api/maps/${HOME_MAP}/capitals/${PARIS}/been`);
    expect(db().capitalVisits.filter((v) => v.capitalKey === PARIS)).toHaveLength(1);
    expect((await ticked()).at(-1)).toBe(PARIS);
    expect(visit('FR').status).toBe('VISITED');
  });

  it('marks a new place, and a UK capital’s nation on a split map', async () => {
    await put(`/api/maps/${HOME_MAP}/capitals/Q1764/been`);
    expect(visit('IS')).toMatchObject({ status: 'VISITED', source: 'MANUAL' });
    db().maps.find((m) => m.id === HOME_MAP).splitUk = true;
    expect((await put(`/api/maps/${HOME_MAP}/capitals/${EDINBURGH}/been`)).data.countryCode).toBe('XC');
    expect(visit('XC')).toBeDefined();
  });

  it('unticks it, leaving the visit', async () => {
    await put(`/api/maps/${HOME_MAP}/capitals/${PARIS}/been`);
    expect((await del(`/api/maps/${HOME_MAP}/capitals/${PARIS}/been`)).data).toEqual({ capitalKey: PARIS, been: false });
    expect(await ticked()).not.toContain(PARIS);
    expect(visit('FR').status).toBe('VISITED');
  });

  it('needs an editor, a verified email and a capital on the list', async () => {
    expect((await put(`/api/maps/${SAM_MAP}/capitals/${PARIS}/been`)).status).toBe(403);
    expect((await put(`/api/maps/${TOM_MAP}/capitals/${PARIS}/been`)).status).toBe(404);
    expect((await put(`/api/maps/${HOME_MAP}/capitals/Q1/been`)).status).toBe(404);
    expect((await put(`/api/maps/${HOME_MAP}/capitals/paris/been`)).status).toBe(404);
    setVerified(false);
    expect((await put(`/api/maps/${HOME_MAP}/capitals/${PARIS}/been`)).status).toBe(403);
  });
});

describe('the photos’ suggestions', () => {
  it('suggests the capitals the map’s photos were taken near, not those ticked', async () => {
    const { suggestions } = (await get(`/api/maps/${HOME_MAP}/capitals/suggestions`)).data;
    const keys = suggestions.map((s) => s.key);
    // The Colosseum's photo in Rome, the Eiffel Tower's and the Louvre's in Paris
    expect(keys).toEqual(expect.arrayContaining([ROME, PARIS]));
    // Lisbon is ticked already, though the Belém photo is near it
    expect(keys).not.toContain('Q597');
    await put(`/api/maps/${HOME_MAP}/capitals/${ROME}/been`);
    expect((await get(`/api/maps/${HOME_MAP}/capitals/suggestions`)).data.suggestions.map((s) => s.key)).not.toContain(ROME);
  });

  it('are an editor’s only', async () => {
    expect((await get(`/api/maps/${SAM_MAP}/capitals/suggestions`)).status).toBe(403);
    expect((await get(`/api/maps/${TOM_MAP}/capitals/suggestions`)).status).toBe(404);
  });
});
