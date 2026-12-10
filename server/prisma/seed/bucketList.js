// The demo couple's bucket list (data/demoTravels.js DEMO_BUCKET_LIST; docs/API.md "Bucket list";
// 10 Dec 2026): eight things in order on the USER's map, two ticked off, each tick a moment of
// the kind BUCKET_LIST holding its item's title and its photos. After moments.js (and so after
// photos.js): a tick holds the photos it names (assets/seed-photos/ slugs; none when they were
// skipped). Mock mode builds the same list from its generated copy.
import { prisma } from '../../src/prisma.js';
import { DEMO_BUCKET_LIST, DEMO_TRIPS } from './data/demoTravels.js';
import { day, demoLandmarkIds, findDemoMap, named } from './travel.js';
import { SEED_PHOTOS_DIR } from './photos.js';
import { demoPhotoIds } from './moments.js';

export async function seedDemoBucketList({ dir = SEED_PHOTOS_DIR, ...accounts } = {}) {
  const { users, map } = await findDemoMap(accounts);
  const travellerIds = { owner: map.travellers.find((t) => t.userId === users.owner.id)?.id ?? map.travellers[0].id, partner: map.travellers.find((t) => t.userId === users.partner.id).id };
  const trips = await prisma.trip.findMany({ where: { mapId: map.id }, select: { id: true, title: true } });
  const tripId = (key) => {
    const trip = DEMO_TRIPS.find((t) => t.key === key);
    return trip ? (trips.find((t) => t.title === named(trip.title))?.id ?? null) : null;
  };
  const photos = await demoPhotoIds(map.id, dir);
  const landmarks = await demoLandmarkIds(DEMO_BUCKET_LIST.map((item) => item.landmark));

  let done = 0;
  for (const [position, item] of DEMO_BUCKET_LIST.entries()) {
    const row = await prisma.bucketItem.create({
      data: {
        mapId: map.id,
        title: item.title,
        notes: item.notes ?? null,
        countryCode: item.countryCode ?? null,
        landmarkId: item.landmark ? landmarks.get(item.landmark) : null,
        position,
        createdById: users.owner.id,
      },
    });
    const tick = item.done;
    if (!tick) continue;
    const photoIds = (tick.photos ?? []).map((slug) => photos.get(slug)).filter(Boolean);
    await prisma.moment.create({
      data: {
        mapId: map.id,
        createdById: users[tick.by ?? 'owner'].id,
        kind: 'BUCKET_LIST',
        bucketItemId: row.id,
        title: item.title,
        happenedOn: day(tick.happenedOn),
        datePrecision: tick.datePrecision,
        countryCode: tick.countryCode ?? item.countryCode,
        landmarkId: row.landmarkId,
        latitude: tick.spot?.latitude ?? null,
        longitude: tick.spot?.longitude ?? null,
        spotShared: tick.spot?.shared ?? false,
        tripId: tick.trip ? tripId(tick.trip) : null,
        travellers: { create: tick.travellers.map((role) => ({ travellerId: travellerIds[role] })) },
        photos: { create: photoIds.map((photoId, position) => ({ photoId, position })) },
      },
    });
    done += 1;
  }

  console.log(`✅ Seeded the demo couple's bucket list on ${users.owner.email}'s map (${DEMO_BUCKET_LIST.length} things, ${done} ticked off)`);
  return { items: DEMO_BUCKET_LIST.length, done };
}
