// The default map's traveller takes the account's name as a first and a last name (2 Jan 2027, the
// browser test run's finding 5: "Riley Morgan" was all first name on /welcome;
// utils/travellerNames.js, services/travel/maps.js ensureDefaultMap).
import { afterAll, describe, expect, it } from 'vitest';
import { cleanUp, data, signUp } from './helpers.js';

afterAll(cleanUp);

const travellerOf = async (agent) => {
  const [map] = data(await agent.get('/api/maps')).maps;
  return data(await agent.get(`/api/maps/${map.id}`)).map.travellers[0];
};

describe('the default map’s traveller', () => {
  it('puts the first word in the first name and the rest in the last name', async () => {
    const riley = await signUp('Riley  Anne Morgan');
    expect(await travellerOf(riley.agent)).toMatchObject({ name: 'Riley', lastName: 'Anne Morgan', userId: riley.user.id });
  });

  it('a one-word name is a first name only', async () => {
    const ada = await signUp('Ada');
    expect(await travellerOf(ada.agent)).toMatchObject({ name: 'Ada', lastName: null });
  });
});
