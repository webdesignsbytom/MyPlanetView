// As the server (utils/changeBody.js): a change naming none of its route's fields is a 400,
// never a quiet 200 that saved nothing; and a title, description or caption must be text
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { HOME_MAP, db, patch, post, freshStore, registerAllRoutes } from '../mockApi';
import { NOT_TEXT, NOTHING_TO_CHANGE, nothingToChange } from '@/dev/mock/mockAdapter';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

const JUNK = [{}, [], ['title'], 'title', 42, null, { nope: 1, alsoNope: 'x' }, { title: undefined }];

describe('a change that names nothing', () => {
  it('passes a body naming one of the fields, refuses anything else', () => {
    expect(nothingToChange({ title: 'x' }, ['title'])).toBeNull();
    expect(nothingToChange({ title: null }, ['title'])).toBeNull();
    for (const body of JUNK) expect(nothingToChange(body, ['title'])).not.toBeNull();
  });

  it.each([
    ['trip', '/api/trips/trip-italy', () => db().trips.find((t) => t.id === 'trip-italy')],
    ['photo', '/api/photos/photo-dam', () => db().photos.find((p) => p.id === 'photo-dam')],
    ['map', `/api/maps/${HOME_MAP}`, () => db().maps.find((m) => m.id === HOME_MAP)],
  ])('a %s change with nothing usable is a 400 and changes nothing', async (_, url, row) => {
    const before = JSON.stringify(row());
    for (const body of JUNK) {
      const res = await patch(url, body);
      expect(res.status).toBe(400);
      expect(res.message).toBe(NOTHING_TO_CHANGE);
    }
    expect(JSON.stringify(row())).toBe(before);
  });

  it('still takes a real change', async () => {
    expect((await patch('/api/trips/trip-italy', { title: 'Italy again', nope: 1 })).status).toBe(200);
    expect(db().trips.find((t) => t.id === 'trip-italy').title).toBe('Italy again');
  });
});

describe('a description or caption that is not text', () => {
  it.each([
    ['trip', '/api/trips/trip-italy', 'description', () => db().trips.find((t) => t.id === 'trip-italy')],
    ['photo', '/api/photos/photo-dam', 'caption', () => db().photos.find((p) => p.id === 'photo-dam')],
  ])('a %s keeps its words when sent an object, a list or true', async (_, url, field, row) => {
    expect((await patch(url, { [field]: 'Kept words' })).status).toBe(200);
    for (const value of [{ a: 1 }, ['x'], true]) {
      const res = await patch(url, { [field]: value });
      expect(res.status).toBe(400);
      expect(res.message).toBe(NOT_TEXT);
    }
    expect(row()[field]).toBe('Kept words');
    expect((await patch(url, { [field]: null })).status).toBe(200);
    expect(row()[field]).toBeNull();
  });
});

describe('a title that is not text', () => {
  it.each([[{ a: 1 }], [['Rome', 'Milan']], [true]])('refuses %j as a new trip’s title and saves nothing', async (title) => {
    const count = db().trips.length;
    const res = await post(`/api/maps/${HOME_MAP}/trips`, { title });
    expect(res.status).toBe(400);
    expect(db().trips).toHaveLength(count);
    expect(db().trips.some((t) => String(t.title).includes('[object'))).toBe(false);
  });
});
