import { prisma } from '../prisma.js';
import { PORTRAIT_PHOTO_SELECT } from './passport.js';

// Pets on the passport (1 Jan 2027, the user's wish: "Add a pet to the passport"; docs/API.md
// "Passport"), read and written through their own mapId (index [mapId, createdAt]).

// A pet as its passport page shows it: its passport photo with its crop (one of the map's
// photos, or a picture uploaded for it alone) and when it was added (the page's "date of issue")
const PASSPORT_PET_SELECT = {
  id: true,
  name: true,
  animal: true,
  breed: true,
  birthDate: true,
  birthCountryCode: true,
  homeCountryCode: true,
  createdAt: true,
  portraitFocusX: true,
  portraitFocusY: true,
  portraitZoom: true,
  portraitPhoto: PORTRAIT_PHOTO_SELECT,
  portraitPicture: { select: { key: true } },
};

/** A map's pets, in the order they were added. */
export const findPassportPets = (mapId) =>
  prisma.mapPet.findMany({ where: { mapId }, select: PASSPORT_PET_SELECT, orderBy: [{ createdAt: 'asc' }, { id: 'asc' }] });

/** One of the map's pets as its passport page shows it, or null. */
export const findPassportPet = (mapId, petId) => prisma.mapPet.findFirst({ where: { id: petId, mapId }, select: PASSPORT_PET_SELECT });

/**
 * A new pet on the map, unless it has `cap` already (counted with the map row locked, so two
 * people adding at once can't pass it). -> `{ id }`, or null when full
 */
export const createPetInDB = (mapId, data, cap) =>
  prisma.$transaction(async (tx) => {
    await tx.$queryRaw`SELECT 1 FROM "travel_map" WHERE "id" = ${mapId} FOR NO KEY UPDATE`;
    if ((await tx.mapPet.count({ where: { mapId } })) >= cap) return null;
    return tx.mapPet.create({ data: { ...data, mapId }, select: { id: true } });
  });

/**
 * A pet's details and passport photo changed (only what `data` has) in one transaction, as a
 * traveller's photo is (updateTravellerPassportInDB). `picture` (`{ mediaId, bytes, contentType }`):
 * an uploaded picture checked in the bucket, its row's size and type set as it's used.
 * -> `{ oldKey }`: the uploaded picture it no longer uses, for the caller to delete (null when none, or the same)
 */
export const updatePetInDB = (petId, data, { picture = null } = {}) =>
  prisma.$transaction(async (tx) => {
    const before = await tx.mapPet.findUnique({ where: { id: petId }, select: { portraitPicture: { select: { id: true, key: true } } } });
    if (picture) await tx.mediaItem.update({ where: { id: picture.mediaId }, data: { bytes: picture.bytes, contentType: picture.contentType } });
    const after = await tx.mapPet.update({ where: { id: petId }, data, select: { portraitPictureId: true } });
    const old = before?.portraitPicture;
    return { oldKey: old && old.id !== after.portraitPictureId ? old.key : null };
  });

/** Whether a pet has a passport photo to place again: `{ portraitPhotoId, portraitPictureId }`, or null. */
export const findPetPortrait = (petId) => prisma.mapPet.findUnique({ where: { id: petId }, select: { portraitPhotoId: true, portraitPictureId: true } });

/** One pet's uploaded passport photo's file, or null (read before deleting the pet). */
export const findPetPortraitKey = async (petId) =>
  (await prisma.mapPet.findUnique({ where: { id: petId }, select: { portraitPicture: { select: { key: true } } } }))?.portraitPicture?.key ?? null;

/** A pet off its map. -> `{ count }`: 0 when it wasn't on it */
export const deletePetInDB = (mapId, petId) => prisma.mapPet.deleteMany({ where: { id: petId, mapId } });
