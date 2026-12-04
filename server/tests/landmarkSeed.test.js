// The dev seed and the reference loader (prisma/seed/landmarks.js, reference.js) with the
// database mocked: the seed inserts every landmark with the id made from its Wikidata item;
// the loader gives a new row that id and never changes an existing row's.
import { beforeEach, describe, expect, it, vi } from 'vitest';

const prisma = vi.hoisted(() => ({ landmark: { createMany: vi.fn(), upsert: vi.fn() } }));
vi.mock('../src/prisma.js', () => ({ prisma }));
vi.mock('../prisma/seed/utils.js', () => ({ verifySeeded: vi.fn() }));

import { landmarkRows, seedLandmarks } from '../prisma/seed/landmarks.js';
import { upsertLandmarks } from '../prisma/seed/reference.js';
import { landmarkIdFor } from '../src/utils/landmarkIds.js';

beforeEach(() => {
  prisma.landmark.createMany.mockReset().mockResolvedValue({ count: 0 });
  prisma.landmark.upsert.mockReset().mockResolvedValue({});
});

describe('landmarkRows', () => {
  it('gives each landmark the id made from its Wikidata item, the same every time', () => {
    const rows = landmarkRows();
    expect(rows).toHaveLength(1366);
    for (const row of rows) expect(row.id, row.name).toBe(landmarkIdFor(row.wikidataId));
    expect(landmarkRows().map((r) => r.id)).toEqual(rows.map((r) => r.id));
  });
});

describe('seedLandmarks', () => {
  it('inserts every landmark with its id', async () => {
    await seedLandmarks();
    expect(prisma.landmark.createMany).toHaveBeenCalledTimes(1);
    const { data } = prisma.landmark.createMany.mock.calls[0][0];
    expect(data).toEqual(landmarkRows());
    for (const row of data) expect(row.id).toBe(landmarkIdFor(row.wikidataId));
  });
});

describe('upsertLandmarks', () => {
  it('creates a new landmark with its id, and never changes an existing row’s id', async () => {
    expect(await upsertLandmarks()).toBe(1366);
    expect(prisma.landmark.upsert).toHaveBeenCalledTimes(1366);
    for (const [{ where, update, create }] of prisma.landmark.upsert.mock.calls) {
      expect(create.id).toBe(landmarkIdFor(where.wikidataId));
      expect(create.wikidataId).toBe(where.wikidataId);
      expect(update).not.toHaveProperty('id');
      expect(update).not.toHaveProperty('wikidataId');
      expect(update.slug).toBe(create.slug);
    }
  });

  it('takes the rows it’s given', async () => {
    const [first] = landmarkRows();
    expect(await upsertLandmarks([first])).toBe(1);
    expect(prisma.landmark.upsert).toHaveBeenCalledTimes(1);
    const { id, wikidataId, ...fields } = first;
    expect(prisma.landmark.upsert).toHaveBeenCalledWith({ where: { wikidataId }, update: fields, create: { id, wikidataId, ...fields } });
  });
});
