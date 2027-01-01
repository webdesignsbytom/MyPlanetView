// Pets on the passport (1 Jan 2027, the user's wish: "Add a pet to the passport"; docs/API.md
// "Passport"): what a pet can be, how many a map has room for, and a pet's own fields from a
// request body (its countries are checked against the database by the caller). Pure, so
// unit-tested. The client's copy of the list and the cap is client/src/utils/passport/pets.js
// (tests/pets.test.js compares them).
import { sanitizeText } from './sanitize.js';
import { NAME_MAX, parseBirthDate } from './travelValidation.js';

// The schema's PetAnimal, in the order the form offers them
export const PET_ANIMALS = Object.freeze(['DOG', 'CAT', 'RABBIT', 'GUINEA_PIG', 'HAMSTER', 'FERRET', 'BIRD', 'HORSE', 'TORTOISE', 'OTHER']);
// Up to 5 a map, on every plan (the user's decision, 1 Jan 2027), counted with the map row locked
export const PETS_PER_MAP = 5;
export const BREED_MAX = 60;

// Every field PATCH /maps/:mapId/pets/:petId reads: a change naming none of them is refused
export const PET_CHANGE_FIELDS = Object.freeze(['name', 'animal', 'breed', 'birthDate', 'birthCountryCode', 'homeCountryCode', 'photo']);

/**
 * A pet's name, animal, breed and date of birth from a request body (a traveller's rules for the
 * name and the date). `partial` for PATCH: missing fields stay as they are; a breed or a date of
 * birth of null or "" clears it. -> `{ value }`, or `{ error }`: an EVENT_MESSAGES key
 */
export function parsePetFields(body, { partial = false, today = new Date() } = {}) {
  const out = {};
  if (!partial || body.name !== undefined) {
    const name = typeof body.name === 'string' ? sanitizeText(body.name, { maxLength: NAME_MAX }) : null;
    if (!name) return { error: 'invalidName' };
    out.name = name;
  }
  if (!partial || body.animal !== undefined) {
    if (!PET_ANIMALS.includes(body.animal)) return { error: 'invalidPetAnimal' };
    out.animal = body.animal;
  }
  if (body.breed !== undefined) {
    if (body.breed !== null && typeof body.breed !== 'string') return { error: 'invalidPetBreed' };
    out.breed = body.breed === null ? null : sanitizeText(body.breed, { maxLength: BREED_MAX });
  }
  const birthDate = parseBirthDate(body.birthDate, today);
  if (!birthDate.ok) return { error: 'invalidBirthDate' };
  if (birthDate.value !== undefined) out.birthDate = birthDate.value;
  return { value: out };
}
