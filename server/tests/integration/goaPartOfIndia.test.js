// Goa is just part of India (15 Dec 2026, the user's wish): the migration
// 20261215120000_goa_part_of_india moves every map's Goa (the old region XG) onto India and its
// state IN-GA, then deletes the place. CI has already run it on an empty database; here the old
// region and maps that used it are made first, then its SQL is run again over them.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { cleanUp, defaultMapOf, prisma, signUp } from './helpers.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const MIGRATION = path.join(here, '../../prisma/migrations/20261215120000_goa_part_of_india/migration.sql');

// The file's statements one at a time (Prisma runs one per call), comments dropped
const statements = () =>
  fs
    .readFileSync(MIGRATION, 'utf8')
    .split('\n')
    .filter((line) => !line.trim().startsWith('--'))
    .join('\n')
    .split(/;\s*(?:\n|$)/)
    .map((sql) => sql.trim())
    .filter(Boolean);

const day = (iso) => new Date(`${iso}T00:00:00Z`);
const isoDay = (date) => date?.toISOString().slice(0, 10) ?? null;

afterAll(async () => {
  await prisma.country.deleteMany({ where: { code: 'XG' } });
  await cleanUp();
});

describe('Goa becomes part of India', () => {
  let one;
  let two;
  let oneMap;
  let twoMap;
  const wishMarked = new Date('2024-05-06T07:08:09Z');

  beforeAll(async () => {
    await prisma.country.upsert({
      where: { code: 'XG' },
      create: { code: 'XG', name: 'Goa', slug: 'goa', continent: 'ASIA', kind: 'REGION', pinX: 1403.2, pinY: 403.2 },
      update: {},
    });
    one = await signUp('GoaLived');
    two = await signUp('GoaWish');
    oneMap = await defaultMapOf(one.agent);
    twoMap = await defaultMapOf(two.agent);

    // A map that lived in Goa and had been to India (later, with a note of its own)
    await prisma.countryVisit.createMany({
      data: [
        { mapId: oneMap.id, countryCode: 'XG', status: 'LIVED', firstVisitedOn: day('2015-03-01'), notes: 'Beach shacks' },
        { mapId: oneMap.id, countryCode: 'IN', status: 'VISITED', firstVisitedOn: day('2016-01-01'), notes: 'Delhi' },
      ],
    });
    // A map that only wanted to go to Goa
    await prisma.countryVisit.create({ data: { mapId: twoMap.id, countryCode: 'XG', status: 'WANT_TO_GO', createdAt: wishMarked } });

    // Strings: Goa to France, Japan and Spain, Goa to India, and Spain to India already
    await prisma.mapString.createMany({
      data: [
        ['FR', 'XG'],
        ['JP', 'XG'],
        ['ES', 'XG'],
        ['IN', 'XG'],
        ['ES', 'IN'],
      ].map(([fromCode, toCode]) => ({ mapId: oneMap.id, fromCode, toCode })),
    });
    await prisma.goal.createMany({
      data: [
        { mapId: oneMap.id, kind: 'COUNTRY_LIST', countryCodes: ['XG', 'JP'] },
        { mapId: oneMap.id, kind: 'COUNTRY_LIST', countryCodes: ['IN', 'XG'] },
      ],
    });
    await prisma.mapDesign.create({ data: { mapId: oneMap.id, style: 'animated', countryColours: { XG: '#112233', FR: '#445566' } } });
    await prisma.postcard.create({
      data: { code: 'GOA2-PST8-CRD5', senderId: one.user.id, kind: 'COUNTRY', countryCode: 'XG', style: 'classic', message: 'Hello from Goa' },
    });

    for (const sql of statements()) await prisma.$executeRawUnsafe(sql);
  });

  it('gives India the higher status, the earlier first visit and both notes', async () => {
    const visits = await prisma.countryVisit.findMany({ where: { mapId: oneMap.id, countryCode: { in: ['IN', 'XG'] } } });
    expect(visits).toHaveLength(1);
    expect(visits[0]).toMatchObject({ countryCode: 'IN', status: 'LIVED', notes: 'Delhi Goa: Beach shacks' });
    expect(isoDay(visits[0].firstVisitedOn)).toBe('2015-03-01');
  });

  it('gives a map with no India visit Goa’s, marked when Goa was', async () => {
    const visits = await prisma.countryVisit.findMany({ where: { mapId: twoMap.id, countryCode: { in: ['IN', 'XG'] } } });
    expect(visits).toHaveLength(1);
    expect(visits[0]).toMatchObject({ countryCode: 'IN', status: 'WANT_TO_GO', notes: null, firstVisitedOn: null });
    expect(visits[0].createdAt.toISOString()).toBe(wishMarked.toISOString());
  });

  it('keeps Goa’s status on India’s own map, as the Goa state', async () => {
    const states = await prisma.subdivisionVisit.findMany({ where: { mapId: { in: [oneMap.id, twoMap.id] } }, orderBy: { status: 'asc' } });
    expect(states.map(({ mapId, subdivisionCode, countryCode, status }) => ({ mapId, subdivisionCode, countryCode, status }))).toEqual(
      expect.arrayContaining([
        { mapId: oneMap.id, subdivisionCode: 'IN-GA', countryCode: 'IN', status: 'LIVED' },
        { mapId: twoMap.id, subdivisionCode: 'IN-GA', countryCode: 'IN', status: 'WANT_TO_GO' },
      ]),
    );
    expect(states).toHaveLength(2);
  });

  it('ties Goa’s strings to India, once each, in order', async () => {
    const strings = await prisma.mapString.findMany({ where: { mapId: oneMap.id } });
    const pairs = strings.map((s) => `${s.fromCode}-${s.toCode}`).sort();
    expect(pairs).toEqual(['ES-IN', 'FR-IN', 'IN-JP']);
  });

  it('puts India in Goa’s place in a goal’s list, once', async () => {
    const goals = await prisma.goal.findMany({ where: { mapId: oneMap.id } });
    expect(goals.map((g) => [...g.countryCodes].sort())).toEqual(expect.arrayContaining([['IN', 'JP'], ['IN']]));
  });

  it('drops Goa’s colour from a design and moves a postcard’s postmark to India', async () => {
    const design = await prisma.mapDesign.findUnique({ where: { mapId_style: { mapId: oneMap.id, style: 'animated' } } });
    expect(design.countryColours).toEqual({ FR: '#445566' });
    expect((await prisma.postcard.findUnique({ where: { code: 'GOA2-PST8-CRD5' } })).countryCode).toBe('IN');
  });

  it('deletes the place itself', async () => {
    expect(await prisma.country.findUnique({ where: { code: 'XG' } })).toBeNull();
  });

  it('shows India on the map, counted as a country, with no region', async () => {
    const res = await one.agent.get(`/api/maps/${oneMap.id}`);
    const { map } = res.body.data;
    expect(map.visits.find((v) => v.countryCode === 'IN')).toMatchObject({ status: 'LIVED' });
    expect(map.visits.some((v) => v.countryCode === 'XG')).toBe(false);
    const states = (await one.agent.get(`/api/maps/${oneMap.id}/subdivisions?country=IN`)).body.data.subdivisions;
    expect(states).toContainEqual({ code: 'IN-GA', status: 'LIVED' });
  });
});
