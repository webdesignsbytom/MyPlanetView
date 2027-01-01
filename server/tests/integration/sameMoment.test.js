// Requests sent at the same moment to get past a limit (26 Dec 2026, the test audit). Every
// cap is counted inside the write's transaction with its parent row locked (CLAUDE.md "Access
// and sharing"); each test here fills a cap to just under, sends several requests together,
// and checks only the room left was taken. Against CI's Postgres (a pool of 5) the requests
// really overlap; on one connection they queue, and the cap must still hold.
import { afterAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, testEmail, uploadPhoto } from './helpers.js';
import { CHALLENGE_LIMITS } from '../../src/utils/challenges.js';
import { generateShareCode } from '../../src/utils/shareCodes.js';
import { BUCKET_ITEMS_MAX } from '../../src/utils/bucketList.js';
import { GOALS_PER_MAP } from '../../src/utils/goals.js';
import { GUESS_GAMES_PER_MAP } from '../../src/utils/guessGames.js';
import { MAP_STRINGS_MAX } from '../../src/utils/mapStrings.js';
import { PINS_PER_MAP } from '../../src/utils/pins.js';

const giftIds = [];
afterAll(async () => {
  await prisma.giftCode.deleteMany({ where: { id: { in: giftIds } } });
  await cleanUp();
});

/** The statuses of requests sent together, sorted, so a test reads e.g. [201, 201, 409, 409]. */
const together = async (requests) => (await Promise.all(requests.map((send) => send()))).map((res) => res.status).sort();
const times = (n, status) => Array(n).fill(status);
const DAY_MS = 24 * 60 * 60 * 1000;
const day = (offset) => new Date(Date.now() + offset * DAY_MS).toISOString().slice(0, 10);

describe('requests at the same moment', () => {
  it('photos of a country: two places left, four uploads at once, two get in', async () => {
    const owner = await signUp('SameMomentPhotos');
    const map = await defaultMapOf(owner.agent);
    // Economy keeps 30 of a country; 28 already
    await prisma.photo.createMany({ data: Array.from({ length: 28 }, () => ({ mapId: map.id, uploaderId: owner.user.id, countryCode: 'FR', width: 10, height: 10 })) });
    const statuses = await together(times(4, () => uploadPhoto(owner.agent, map.id, { countryCode: 'FR' })));
    expect(statuses).toEqual([201, 201, 409, 409]);
    expect(await prisma.photo.count({ where: { mapId: map.id, countryCode: 'FR' } })).toBe(30);
  });

  it('editors: two places left, four invites at once, two are sent', async () => {
    const owner = await signUp('SameMomentEditors');
    const map = await defaultMapOf(owner.agent);
    const invite = (label) => () => owner.agent.post(`/api/maps/${map.id}/members`).send({ email: testEmail(label), role: 'EDITOR' });
    // 5 editors a map, pending invites counted; 3 already
    for (const label of ['ed-a', 'ed-b', 'ed-c']) expect((await invite(label)()).status).toBe(201);
    expect(await together(['ed-d', 'ed-e', 'ed-f', 'ed-g'].map(invite))).toEqual([201, 201, 409, 409]);
    expect(await prisma.shareInvite.count({ where: { mapId: map.id, role: 'EDITOR' } })).toBe(5);
  });

  it('travellers: a couple’s map with one place left takes one of three at once', async () => {
    const owner = await signUp('SameMomentCouple');
    const res = await owner.agent.post('/api/maps').send({ name: 'Us two', groupType: 'COUPLE', travellers: [{ name: 'Me' }] });
    expect(res.status).toBe(201);
    const { map } = data(res);
    const add = (name) => () => owner.agent.post(`/api/maps/${map.id}/travellers`).send({ name });
    expect(await together(['Ann', 'Ben', 'Cat'].map(add))).toEqual([201, 409, 409]);
    expect(await prisma.traveller.count({ where: { mapId: map.id } })).toBe(2);
  });

  it('travellers: removing both of two at once keeps one, never none', async () => {
    const owner = await signUp('SameMomentLastTraveller');
    const res = await owner.agent.post('/api/maps').send({ name: 'Us two', groupType: 'COUPLE', travellers: [{ name: 'Me' }, { name: 'You' }] });
    expect(res.status).toBe(201);
    const { map } = data(res);
    const travellers = await prisma.traveller.findMany({ where: { mapId: map.id }, select: { id: true } });
    expect(travellers).toHaveLength(2);
    const remove = ({ id }) => () => owner.agent.delete(`/api/maps/${map.id}/travellers/${id}`);
    expect(await together(travellers.map(remove))).toEqual([200, 409]);
    expect(await prisma.traveller.count({ where: { mapId: map.id } })).toBe(1);
  });

  it('goals: two places left, four at once, two are kept', async () => {
    const owner = await signUp('SameMomentGoals');
    const map = await defaultMapOf(owner.agent);
    await prisma.goal.createMany({ data: Array.from({ length: GOALS_PER_MAP - 2 }, () => ({ mapId: map.id, kind: 'COUNTRY_COUNT', target: 1 })) });
    const add = (target) => () => owner.agent.post(`/api/maps/${map.id}/goals`).send({ kind: 'COUNTRY_COUNT', target });
    expect(await together([2, 3, 4, 5].map(add))).toEqual([201, 201, 409, 409]);
    expect(await prisma.goal.count({ where: { mapId: map.id } })).toBe(GOALS_PER_MAP);
  });

  it('pins: two places left, four at once, two are kept', async () => {
    const owner = await signUp('SameMomentPins');
    const map = await defaultMapOf(owner.agent);
    await prisma.mapPin.createMany({
      data: Array.from({ length: PINS_PER_MAP - 2 }, (_, i) => ({ mapId: map.id, countryCode: 'GR', name: `Filler ${i}`, latitude: 35.37, longitude: 24.47 })),
    });
    const add = (name) => () => owner.agent.post(`/api/maps/${map.id}/pins`).send({ name, countryCode: 'GR', latitude: 35.37, longitude: 24.47 });
    expect(await together(['A', 'B', 'C', 'D'].map(add))).toEqual([201, 201, 409, 409]);
    expect(await prisma.mapPin.count({ where: { mapId: map.id } })).toBe(PINS_PER_MAP);
  });

  it('the bucket list: two places left, four at once, two are kept', async () => {
    const owner = await signUp('SameMomentBucket');
    const map = await defaultMapOf(owner.agent);
    await prisma.bucketItem.createMany({ data: Array.from({ length: BUCKET_ITEMS_MAX - 2 }, (_, i) => ({ mapId: map.id, title: `Filler ${i}`, position: i })) });
    const add = (title) => () => owner.agent.post(`/api/maps/${map.id}/bucket-list`).send({ title });
    expect(await together(['See A', 'See B', 'See C', 'See D'].map(add))).toEqual([201, 201, 409, 409]);
    expect(await prisma.bucketItem.count({ where: { mapId: map.id } })).toBe(BUCKET_ITEMS_MAX);
  });

  it('strings: two places left, four new ties at once, two are kept', async () => {
    const owner = await signUp('SameMomentStrings');
    const map = await defaultMapOf(owner.agent);
    const codes = (await prisma.country.findMany({ where: { kind: 'COUNTRY' }, select: { code: true }, orderBy: { code: 'asc' }, take: 60 })).map((c) => c.code);
    // Every pair of the first places, up to two short of the cap
    const rows = [];
    for (let i = 0; i < 40 && rows.length < MAP_STRINGS_MAX - 2; i += 1) {
      for (let j = i + 1; j < 40 && rows.length < MAP_STRINGS_MAX - 2; j += 1) rows.push({ mapId: map.id, fromCode: codes[i], toCode: codes[j] });
    }
    await prisma.mapString.createMany({ data: rows });
    // Four pairs none of the filler uses
    const tie = (k) => () => owner.agent.post(`/api/maps/${map.id}/strings`).send({ from: codes[40 + 2 * k], to: codes[41 + 2 * k] });
    const statuses = await together([0, 1, 2, 3].map(tie));
    expect(statuses.filter((s) => s === 409)).toHaveLength(2);
    expect(statuses.filter((s) => s < 300)).toHaveLength(2);
    expect(await prisma.mapString.count({ where: { mapId: map.id } })).toBe(MAP_STRINGS_MAX);
  });

  it('guess games: two places left, four at once, two are made', async () => {
    const owner = await signUp('SameMomentGuess');
    const map = await defaultMapOf(owner.agent);
    const photoIds = [];
    for (const countryCode of ['FR', 'JP', 'IT']) photoIds.push(data(await uploadPhoto(owner.agent, map.id, { countryCode })).photo.id);
    await prisma.guessGame.createMany({
      data: Array.from({ length: GUESS_GAMES_PER_MAP - 2 }, (_, i) => ({ mapId: map.id, code: `RACE-${map.id.slice(0, 8)}-${i}`, title: 'Filler', photoIds })),
    });
    const make = () => owner.agent.post(`/api/maps/${map.id}/guess-games`).send({ photoIds });
    expect(await together(times(4, make))).toEqual([201, 201, 409, 409]);
    expect(await prisma.guessGame.count({ where: { mapId: map.id } })).toBe(GUESS_GAMES_PER_MAP);
  });

  it('slideshows: an Economy map keeps 2, and four made at once leave 2', async () => {
    const owner = await signUp('SameMomentShows');
    const map = await defaultMapOf(owner.agent);
    const photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR' })).photo;
    const make = () => owner.agent.post(`/api/maps/${map.id}/photo-shows`).send({ photoIds: [photo.id], seconds: 5 });
    expect(await together(times(4, make))).toEqual([201, 201, 409, 409]);
    expect(await prisma.photoShow.count({ where: { mapId: map.id } })).toBe(2);
  });

  it('a comparison of 8: two places left, three join at once, two get in', async () => {
    const starter = await signUp('SameMomentVsStarter');
    const made = await starter.agent.post('/api/vs').send({ title: 'Race', mapId: (await defaultMapOf(starter.agent)).id });
    expect(made.status).toBe(201);
    const { id, joinCode } = data(made).group;
    const join = (person) => async () => person.agent.post(`/api/vs/join/${joinCode}`).send({ mapId: (await defaultMapOf(person.agent)).id });
    const people = await Promise.all(Array.from({ length: 8 }, (_, i) => signUp(`SameMomentVs${i}`)));
    // The starter and 5 more: 6 of 8
    for (const person of people.slice(0, 5)) expect((await join(person)()).status).toBe(201);
    expect(await together(people.slice(5).map(join))).toEqual([201, 201, 409]);
    expect(await prisma.vsMember.count({ where: { groupId: id } })).toBe(8);
  });

  it('challenges a person: one place left, three started at once, one is made', async () => {
    const eve = await signUp('SameMomentChallenges');
    const map = await defaultMapOf(eve.agent);
    for (let i = 0; i < CHALLENGE_LIMITS.perUser - 1; i += 1) {
      await prisma.friendChallenge.create({
        data: {
          title: `Filler ${i}`,
          measure: 'COUNTRIES',
          startsOn: new Date(day(-10)),
          endsOn: new Date(day(10)),
          joinCode: generateShareCode(),
          createdById: eve.user.id,
          entries: { create: { userId: eve.user.id, mapId: map.id } },
        },
      });
    }
    const start = (title) => () => eve.agent.post('/api/challenges').send({ title, measure: 'COUNTRIES', startsOn: day(0), endsOn: day(30), target: 3, mapId: map.id });
    expect(await together(['Race A', 'Race B', 'Race C'].map(start))).toEqual([201, 409, 409]);
    expect(await prisma.friendChallengeEntry.count({ where: { userId: eve.user.id } })).toBe(CHALLENGE_LIMITS.perUser);
  });

  it('a gift: three people redeem it at once, one gets it', async () => {
    const [buyer, ...takers] = await Promise.all(['SameMomentGiftBuyer', 'SameMomentGiftA', 'SameMomentGiftB', 'SameMomentGiftC'].map((label) => signUp(label)));
    const gift = await prisma.giftCode.create({ data: { code: generateShareCode(), plan: 'REGULAR', amountPence: 4799, buyerId: buyer.user.id, paidAt: new Date() } });
    giftIds.push(gift.id);
    const redeem = (person) => () => person.agent.post('/api/gifts/redeem').send({ code: gift.code });
    expect(await together(takers.map(redeem))).toEqual([200, 409, 409]);
    const after = await prisma.giftCode.findUniqueOrThrow({ where: { id: gift.id } });
    expect(takers.map((t) => t.user.id)).toContain(after.redeemedById);
    expect(await prisma.planGrant.count({ where: { userId: { in: takers.map((t) => t.user.id) } } })).toBe(1);
  });

  it('a gift: one person sending it twice at once gets one year, not two', async () => {
    const [buyer, jo] = await Promise.all([signUp('SameMomentGiftBuyer2'), signUp('SameMomentGiftJo')]);
    const gift = await prisma.giftCode.create({ data: { code: generateShareCode(), plan: 'PREMIUM', amountPence: 6399, buyerId: buyer.user.id, paidAt: new Date() } });
    giftIds.push(gift.id);
    const redeem = () => jo.agent.post('/api/gifts/redeem').send({ code: gift.code });
    expect(await together([redeem, redeem])).toEqual([200, 409]);
    expect(await prisma.planGrant.count({ where: { userId: jo.user.id } })).toBe(1);
    expect(data(await anon().get(`/api/gifts/${gift.code}`)).gift.status).toBe('REDEEMED');
  });
});
