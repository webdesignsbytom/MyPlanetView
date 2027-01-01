// Landmark ids (src/utils/landmarkIds.js) in a real database: the reference loader gives a
// new landmark the id made from its Wikidata item and keeps an existing row's id, and the
// routes take such an id.
import { randomUUID } from 'node:crypto';
import { afterAll, describe, expect, it } from 'vitest';
import { cleanUp, data, defaultMapOf, prisma, signUp } from './helpers.js';
import { landmarkRows } from '../../prisma/seed/landmarks.js';
import { upsertLandmarks } from '../../prisma/seed/reference.js';
import { landmarkIdFor } from '../../src/utils/landmarkIds.js';

// Wikidata items no real landmark uses
const NEW_ITEM = 'Q999999001';
const OLD_ITEM = 'Q999999002';
const testRow = (wikidataId, name) => ({
  ...landmarkRows().find((l) => l.countryCode === 'FR'),
  id: landmarkIdFor(wikidataId),
  wikidataId,
  name,
  slug: `zz-landmark-ids-${wikidataId.toLowerCase()}`,
});

afterAll(async () => {
  await cleanUp();
  await prisma.landmark.deleteMany({ where: { wikidataId: { in: [NEW_ITEM, OLD_ITEM] } } });
});

describe('landmark ids', () => {
  it('gives a new landmark the id made from its Wikidata item', async () => {
    expect(await upsertLandmarks([testRow(NEW_ITEM, 'Landmark ids test, new')])).toBe(1);
    const row = await prisma.landmark.findUnique({ where: { wikidataId: NEW_ITEM } });
    expect(row).toMatchObject({ id: landmarkIdFor(NEW_ITEM), name: 'Landmark ids test, new' });
  });

  it('keeps an existing landmark’s id and updates the rest', async () => {
    const oldId = randomUUID();
    const { id: _derived, ...fields } = testRow(OLD_ITEM, 'Landmark ids test, old');
    await prisma.landmark.create({ data: { ...fields, id: oldId } });
    await upsertLandmarks([testRow(OLD_ITEM, 'Landmark ids test, renamed')]);
    const row = await prisma.landmark.findUnique({ where: { wikidataId: OLD_ITEM } });
    expect(row).toMatchObject({ id: oldId, name: 'Landmark ids test, renamed' });
  });

  it('lists the new landmark by that id, and an editor ticks it', async () => {
    const owner = await signUp('LandmarkIds');
    const map = await defaultMapOf(owner.agent);
    const id = landmarkIdFor(NEW_ITEM);
    const listed = data(await owner.agent.get('/api/landmarks?country=FR')).landmarks.find((l) => l.wikidataId === NEW_ITEM);
    expect(listed?.id).toBe(id);
    const res = await owner.agent.put(`/api/maps/${map.id}/landmarks/${id}/been`);
    expect(res.status).toBe(200);
    // No day known for it (2 Jan 2027: a tick's day)
    expect(data(res)).toEqual({ landmarkId: id, been: true, countryCode: 'FR', beenOn: null });
  });
});
