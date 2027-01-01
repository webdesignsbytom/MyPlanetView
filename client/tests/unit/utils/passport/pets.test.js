// Pets on the passport (utils/passport/pets.js; 1 Jan 2027, the user's wish: "Add a pet to the
// passport"): the animals in words. The list and the cap are compared with the server's by
// server/tests/pets.test.js.
import { describe, expect, it } from 'vitest';
import { ANIMAL_OPTIONS, PETS_PER_MAP, PET_ANIMALS, animalName } from '@/utils/passport/pets';

describe('pets', () => {
  it('names every animal in words, "Other" for one it doesn’t know', () => {
    expect(PET_ANIMALS.map(animalName)).toEqual(['Dog', 'Cat', 'Rabbit', 'Guinea pig', 'Hamster', 'Ferret', 'Bird', 'Horse', 'Tortoise', 'Other']);
    expect(animalName('DRAGON')).toBe('Other');
    expect(animalName(undefined)).toBe('Other');
  });

  it('offers every animal in the server’s order, and room for 5 a map (the user’s decision)', () => {
    expect(ANIMAL_OPTIONS.map((option) => option.value)).toEqual(PET_ANIMALS);
    expect(ANIMAL_OPTIONS[3]).toEqual({ value: 'GUINEA_PIG', label: 'Guinea pig' });
    expect(PETS_PER_MAP).toBe(5);
  });
});
