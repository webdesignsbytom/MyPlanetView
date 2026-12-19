import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { exampleOfferId } from '@/dev/mock/seed';
import { db, freshStore, get, post, registerAllRoutes, signOut } from '../mockApi';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

describe('GET /api/offers', () => {
  it('lists the live offers to anyone, never their links or keys', async () => {
    signOut();
    const { status, data } = await get('/api/offers');
    expect(status).toBe(200);
    expect(data.offers.length).toBeGreaterThan(20);
    for (const offer of data.offers) {
      expect('url' in offer).toBe(false);
      expect('key' in offer).toBe(false);
    }
  });

  it('leaves out an offer turned off', async () => {
    const all = (await get('/api/offers')).data.offers.length;
    db().offers.find((o) => o.id === exampleOfferId(0)).active = false;
    const list = (await get('/api/offers')).data.offers;
    expect(list).toHaveLength(all - 1);
    expect(list.some((o) => o.id === exampleOfferId(0))).toBe(false);
  });
});

describe('POST /api/offers/seen', () => {
  const today = () => new Date().toISOString().slice(0, 10);
  const views = (offerId, placement) =>
    db()
      .offerViews.filter((r) => r.offerId === offerId && r.placement === placement && r.day === today())
      .reduce((sum, r) => sum + r.count, 0);

  it('counts the cards seen, from anyone, by offer, day and placement', async () => {
    signOut();
    const before = views(exampleOfferId(13), 'GALLERY');
    const answer = await post('/api/offers/seen', {
      seen: [
        { offerId: exampleOfferId(13), placement: 'GALLERY', count: 2 },
        { offerId: exampleOfferId(13), placement: 'GALLERY' },
        { offerId: exampleOfferId(13), placement: 'COUNTRY_PAGE', count: 1 },
      ],
    });
    expect(answer.status).toBe(204);
    expect(views(exampleOfferId(13), 'GALLERY')).toBe(before + 3);
    expect(views(exampleOfferId(13), 'COUNTRY_PAGE')).toBe(1);
  });

  it('leaves out an offer that is off, unknown, or not shown there; refuses a body that isn’t a list', async () => {
    db().offers.find((o) => o.id === exampleOfferId(1)).active = false;
    const answer = await post('/api/offers/seen', {
      seen: [
        { offerId: exampleOfferId(1), placement: 'GALLERY' },
        { offerId: exampleOfferId(13), placement: 'SLIDESHOW' },
        { offerId: '0ffe0000-0000-4000-8000-999999999999', placement: 'GALLERY' },
      ],
    });
    expect(answer.status).toBe(204);
    expect(views(exampleOfferId(1), 'GALLERY')).toBe(0);
    expect(views(exampleOfferId(13), 'SLIDESHOW')).toBe(0);
    expect((await post('/api/offers/seen', { seen: [] })).status).toBe(400);
    expect((await post('/api/offers/seen', { seen: [{ offerId: 'nope', placement: 'GALLERY' }] })).status).toBe(400);
    expect((await post('/api/offers/seen', {})).status).toBe(400);
  });
});
