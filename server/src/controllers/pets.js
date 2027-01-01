// Pets on the passport (1 Jan 2027, the user's wish: "Add a pet to the passport"; docs/API.md
// "Passport"): a page of their own in the map's passport and nowhere else (the user's decision:
// "passport only": never on trips, moments, invites or the statistics, and a birthplace marks no
// visit), up to PETS_PER_MAP (5) a map on every plan (the user's decision). The map's editors
// add, change and take them off, verified (it's content); everyone who can open the passport sees
// them, the date of birth the editors only. A pet's passport photo works as a traveller's
// (controllers/passport.js portraitChange, presignPortraitFor), and its uploaded picture goes with it.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse, sendMessageResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createMapEvent } from '../event/travelUtils.js';
import { isUuid } from '../utils/travelValidation.js';
import { isPole } from '../utils/specialPlaces.js';
import { placeOnMap } from '../utils/ukNations.js';
import { namesAnyField } from '../utils/changeBody.js';
import { PETS_PER_MAP, PET_CHANGE_FIELDS, parsePetFields } from '../utils/pets.js';
import { createPetInDB, deletePetInDB, findPassportPet, findPetPortrait, findPetPortraitKey, updatePetInDB } from '../domain/pets.js';
import { passportPetView } from '../services/travel/passport.js';
import { deleteStoredObjects } from '../services/s3/mediaService.js';
import { editableMap, portraitChange, presignPortraitFor } from './passport.js';
import { parseOptionalCountry } from './helpers/countries.js';
import { badRequest, handler, notFound } from './helpers/travel.js';

const D = DOMAINS.maps;

/**
 * A pet from a request body: its name, animal, breed and date of birth (utils/pets.js), then
 * where it was born and its home, as a traveller's: a country or Antarctica, never a pole, a UK
 * nation the UK. `partial` for PATCH. -> `{ value }`, or `{ error }`: the message
 */
async function parsePet(body, { partial = false } = {}) {
  const fields = parsePetFields(body, { partial });
  if (fields.error) return { error: EVENT_MESSAGES[fields.error] };
  const out = { ...fields.value };
  for (const field of ['birthCountryCode', 'homeCountryCode']) {
    const parsed = await parseOptionalCountry(body[field]);
    if (!parsed.ok) return { error: EVENT_MESSAGES.countryNotFound };
    if (isPole(parsed.value)) return { error: EVENT_MESSAGES.poleNotATravellerCountry };
    if (parsed.value !== undefined) out[field] = parsed.value ? placeOnMap(parsed.value, false) : parsed.value;
  }
  return { value: out };
}

/** `{ map }` for an editor of the map with the pet on it; otherwise the reply is sent and null returned. */
async function editablePet(req, res) {
  const loaded = await editableMap(req, res);
  if (!loaded) return null;
  const { petId } = req.params;
  if (!isUuid(petId) || !(await findPassportPet(loaded.map.id, petId))) {
    notFound(req, res, D, EVENT_MESSAGES.petNotFound);
    return null;
  }
  return loaded;
}

/** The pet as its passport page shows it to the map's editors. */
const petOut = async (mapId, petId) => passportPetView(await findPassportPet(mapId, petId), { editor: true });

// POST /maps/:mapId/pets { name, animal, breed?, birthDate?, birthCountryCode?, homeCountryCode? }
// -> 201 { pet }; 409 once the map has PETS_PER_MAP
export const createPetHandler = handler(D, 'Create pet', async (req, res) => {
  const loaded = await editableMap(req, res);
  if (!loaded) return undefined;
  const parsed = await parsePet(req.body || {});
  if (parsed.error) return badRequest(req, res, D, parsed.error);
  const created = await createPetInDB(loaded.map.id, parsed.value, PETS_PER_MAP);
  if (!created) return sendMessageResponse(res, 409, EVENT_MESSAGES.petsFull);
  logEvent(createMapEvent({ user: req.user, action: 'Pet Create Success', id: loaded.map.id, detail: `pet=${created.id}`, statusCode: 201 }));
  return sendDataResponse(res, 201, { pet: await petOut(loaded.map.id, created.id) });
});

// PATCH /maps/:mapId/pets/:petId { name?, animal?, breed?, birthDate?, birthCountryCode?,
// homeCountryCode?, photo? } -> { pet }. `photo` as a traveller's passport photo: one of the map's
// photos or one uploaded for it (presigned below), with its crop, `current` to place it again, or
// null to take it off; a picture uploaded for it that's replaced or taken off is deleted
export const updatePetHandler = handler(D, 'Update pet', async (req, res) => {
  const loaded = await editablePet(req, res);
  if (!loaded) return undefined;
  const { map } = loaded;
  const { petId } = req.params;
  const body = req.body || {};
  if (!namesAnyField(body, PET_CHANGE_FIELDS)) return badRequest(req, res, D, EVENT_MESSAGES.nothingToChange);
  const parsed = await parsePet(body, { partial: true });
  if (parsed.error) return badRequest(req, res, D, parsed.error);
  const data = { ...parsed.value };
  let picture = null;
  if (body.photo !== undefined) {
    const change = await portraitChange(req, res, map, body.photo, {
      hasPortrait: async () => {
        const has = await findPetPortrait(petId);
        return Boolean(has?.portraitPhotoId || has?.portraitPictureId);
      },
      nothingToPlace: EVENT_MESSAGES.petNoPortraitToPlace,
    });
    if (change.reply) return change.reply;
    Object.assign(data, change.data);
    picture = change.picture;
  }
  const { oldKey } = await updatePetInDB(petId, data, { picture });
  // The row no longer points at it, so it can go (never throws; a failure is the daily clean-up's)
  if (oldKey) await deleteStoredObjects([oldKey]);
  logEvent(createMapEvent({ user: req.user, action: 'Pet Update Success', id: map.id, detail: `pet=${petId}` }));
  return sendDataResponse(res, 200, { pet: await petOut(map.id, petId) });
});

// DELETE /maps/:mapId/pets/:petId -> { message }: its uploaded passport photo's file goes with it
// (read first; a failure leaves it for the daily clean-up, as the row no longer uses it)
export const deletePetHandler = handler(D, 'Delete pet', async (req, res) => {
  const loaded = await editablePet(req, res);
  if (!loaded) return undefined;
  const { petId } = req.params;
  const portraitKey = await findPetPortraitKey(petId);
  const { count } = await deletePetInDB(loaded.map.id, petId);
  if (!count) return notFound(req, res, D, EVENT_MESSAGES.petNotFound);
  if (portraitKey) await deleteStoredObjects([portraitKey]);
  logEvent(createMapEvent({ user: req.user, action: 'Pet Delete Success', id: loaded.map.id, detail: `pet=${petId}` }));
  return sendDataResponse(res, 200, { message: 'Pet removed.' });
});

// POST /maps/:mapId/pets/:petId/photo/presign { contentType, bytes } -> { key, upload }: a passport
// photo uploaded for the pet alone, then saved with the PATCH's `photo: { key, focusX, focusY, zoom }`
export const presignPetPhotoHandler = handler(D, 'Presign pet photo', async (req, res) => {
  const loaded = await editablePet(req, res);
  if (!loaded) return undefined;
  return presignPortraitFor(req, res, loaded.map);
});
