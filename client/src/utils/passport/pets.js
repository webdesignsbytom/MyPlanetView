// Pets on the passport (1 Jan 2027, the user's wish: "Add a pet to the passport"; docs/API.md
// "Passport"): a copy of the server's animals and its cap (server/src/utils/pets.js, compared by
// server/tests/pets.test.js), with the words each animal shows as.

// The server's PetAnimal, in the order the form offers them
export const PET_ANIMALS = Object.freeze(['DOG', 'CAT', 'RABBIT', 'GUINEA_PIG', 'HAMSTER', 'FERRET', 'BIRD', 'HORSE', 'TORTOISE', 'OTHER']);
// Up to 5 a map, on every plan (the user's decision, 1 Jan 2027)
export const PETS_PER_MAP = 5;
export const BREED_MAX = 60;

const ANIMAL_NAMES = Object.freeze({
  DOG: 'Dog',
  CAT: 'Cat',
  RABBIT: 'Rabbit',
  GUINEA_PIG: 'Guinea pig',
  HAMSTER: 'Hamster',
  FERRET: 'Ferret',
  BIRD: 'Bird',
  HORSE: 'Horse',
  TORTOISE: 'Tortoise',
  OTHER: 'Other',
});

/** An animal in words ("Guinea pig"); "Other" for one the site doesn't know. */
export const animalName = (animal) => ANIMAL_NAMES[animal] ?? ANIMAL_NAMES.OTHER;

// The form's choices, in the server's order
export const ANIMAL_OPTIONS = Object.freeze(PET_ANIMALS.map((value) => ({ value, label: ANIMAL_NAMES[value] })));
