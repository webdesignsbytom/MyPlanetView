// The map's welcome (19 Dec 2026, the user's wish: "a welcome panel that shows up after the map
// loads for the first time for new people"): the client shows it once per account, keeping that
// it has in the account's map settings (`welcomeShown`), as "Where have you been?" does.
import { afterAll, describe, expect, it } from 'vitest';
import { cleanUp, data, signUp } from './helpers.js';

afterAll(cleanUp);

describe('the welcome’s setting', () => {
  it('starts unset on a new account, then is kept once the map has shown it', async () => {
    // Not verified yet: a new account opens its map before its address is
    const { agent } = await signUp('WelcomeNew', { verified: false });
    expect(data(await agent.get('/api/users/map-settings')).mapSettings).toBeNull();

    const saved = await agent.put('/api/users/map-settings').send({ mapSettings: { welcomeShown: true, countriesAsked: true } });
    expect(saved.status).toBe(200);
    expect(data(saved).mapSettings).toEqual({ welcomeShown: true, countriesAsked: true });
    expect(data(await agent.get('/api/users/map-settings')).mapSettings).toEqual({ welcomeShown: true, countriesAsked: true });
  });

  it('refuses a value that isn’t true or false', async () => {
    const { agent } = await signUp('WelcomeOdd');
    expect((await agent.put('/api/users/map-settings').send({ mapSettings: { welcomeShown: 'yes' } })).status).toBe(400);
    expect(data(await agent.get('/api/users/map-settings')).mapSettings).toBeNull();
  });
});
