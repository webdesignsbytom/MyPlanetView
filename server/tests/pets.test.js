// Pets on the passport (1 Jan 2027, the user's wish: "Add a pet to the passport";
// src/utils/pets.js): what a pet can be, the cap, and a pet's fields from a request. Pure.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { BREED_MAX, PETS_PER_MAP, PET_ANIMALS, PET_CHANGE_FIELDS, parsePetFields } from '../src/utils/pets.js';
import * as clientCopy from '../../client/src/utils/passport/pets.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const TODAY = new Date('2027-01-01T12:00:00Z');
const parse = (body, options = {}) => parsePetFields(body, { today: TODAY, ...options });

describe('the animals and the cap', () => {
  it('are the schema’s PetAnimal, in its order, and the client has the same copy', () => {
    const schema = fs.readFileSync(path.join(here, '../prisma/schema.prisma'), 'utf8');
    const block = /enum PetAnimal \{([^}]*)\}/.exec(schema)[1];
    expect(block.split(/\s+/).filter(Boolean)).toEqual(PET_ANIMALS);
    expect(clientCopy.PET_ANIMALS).toEqual(PET_ANIMALS);
    expect(clientCopy.PETS_PER_MAP).toBe(PETS_PER_MAP);
    expect(clientCopy.BREED_MAX).toBe(BREED_MAX);
  });

  it('is 5 pets a map, on every plan (the user’s decision)', () => {
    expect(PETS_PER_MAP).toBe(5);
  });

  it('names every field a change may send', () => {
    expect(PET_CHANGE_FIELDS).toEqual(['name', 'animal', 'breed', 'birthDate', 'birthCountryCode', 'homeCountryCode', 'photo']);
  });
});

describe('parsePetFields', () => {
  it('takes a new pet’s name, animal, breed and date of birth, cleaned', () => {
    expect(parse({ name: '  <b>Rex</b> ', animal: 'DOG', breed: ' Border collie ', birthDate: '2019-05-04' })).toEqual({
      value: { name: 'Rex', animal: 'DOG', breed: 'Border collie', birthDate: new Date(Date.UTC(2019, 4, 4)) },
    });
  });

  it('needs a new pet’s name and animal; its breed and date of birth may be left out', () => {
    expect(parse({ name: 'Tibbs', animal: 'CAT' })).toEqual({ value: { name: 'Tibbs', animal: 'CAT' } });
    expect(parse({ animal: 'CAT' })).toEqual({ error: 'invalidName' });
    expect(parse({ name: '   ', animal: 'CAT' })).toEqual({ error: 'invalidName' });
    expect(parse({ name: 42, animal: 'CAT' })).toEqual({ error: 'invalidName' });
    expect(parse({ name: 'Tibbs' })).toEqual({ error: 'invalidPetAnimal' });
  });

  it('refuses an animal the list doesn’t have, in any spelling', () => {
    for (const animal of ['dog', 'Dragon', 'GUINEA PIG', '', null, 3]) {
      expect(parse({ name: 'Rex', animal })).toEqual({ error: 'invalidPetAnimal' });
    }
    for (const animal of PET_ANIMALS) expect(parse({ name: 'Rex', animal }).value.animal).toBe(animal);
  });

  it('cuts a long name or breed to its length', () => {
    const { value } = parse({ name: 'N'.repeat(200), animal: 'HORSE', breed: 'B'.repeat(200) });
    expect(value.name).toHaveLength(80);
    expect(value.breed).toHaveLength(BREED_MAX);
  });

  it('clears a breed given as null or empty words; refuses one that isn’t words', () => {
    expect(parse({ breed: null }, { partial: true })).toEqual({ value: { breed: null } });
    expect(parse({ breed: '  ' }, { partial: true })).toEqual({ value: { breed: null } });
    expect(parse({ breed: 7 }, { partial: true })).toEqual({ error: 'invalidPetBreed' });
    expect(parse({ breed: ['Lab'] }, { partial: true })).toEqual({ error: 'invalidPetBreed' });
  });

  it('takes a date of birth from 1900 to today (a day ahead allowed), or null to clear it', () => {
    expect(parse({ birthDate: '1900-01-01' }, { partial: true }).value.birthDate).toEqual(new Date(Date.UTC(1900, 0, 1)));
    expect(parse({ birthDate: '2027-01-02' }, { partial: true }).value.birthDate).toEqual(new Date(Date.UTC(2027, 0, 2)));
    expect(parse({ birthDate: null }, { partial: true })).toEqual({ value: { birthDate: null } });
    expect(parse({ birthDate: '' }, { partial: true })).toEqual({ value: { birthDate: null } });
    for (const birthDate of ['1899-12-31', '2027-01-03', '2026-02-31', '4 May 2019', 20190504]) {
      expect(parse({ birthDate }, { partial: true })).toEqual({ error: 'invalidBirthDate' });
    }
  });

  it('keeps a change’s missing fields as they are', () => {
    expect(parse({}, { partial: true })).toEqual({ value: {} });
    expect(parse({ name: 'Biscuit' }, { partial: true })).toEqual({ value: { name: 'Biscuit' } });
    expect(parse({ animal: 'RABBIT' }, { partial: true })).toEqual({ value: { animal: 'RABBIT' } });
    expect(parse({ name: '' }, { partial: true })).toEqual({ error: 'invalidName' });
    expect(parse({ animal: null }, { partial: true })).toEqual({ error: 'invalidPetAnimal' });
  });
});
