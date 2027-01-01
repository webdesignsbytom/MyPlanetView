// @vitest-environment node
// The pre-render asks the API once per address (2 Jan 2027: a build's burst of calls set off
// Vercel's firewall, which then answered 403 to everything from the user's connection)
import { describe, expect, it, vi } from 'vitest';
import { apiAnswers } from '../../../scripts/lib/prerenderApiAnswers.mjs';

const OFFERS = 'https://api.example.com/api/offers';
const COMMUNITY = 'https://api.example.com/api/community';

const reply = (status) => ({ status, headers: {}, body: Buffer.from('{}') });

describe('the pre-render’s API answers', () => {
  it('fetches an address once and gives every later page the same answer', async () => {
    const answer = apiAnswers();
    const load = vi.fn(async () => reply(200));
    const answers = [];
    for (let i = 0; i < 250; i += 1) answers.push(await answer('GET', OFFERS, load));
    expect(load).toHaveBeenCalledTimes(1);
    expect(new Set(answers).size).toBe(1);
  });

  it('fetches each address once on its own', async () => {
    const answer = apiAnswers();
    const load = vi.fn(async () => reply(200));
    await answer('GET', OFFERS, load);
    await answer('GET', COMMUNITY, load);
    await answer('GET', `${OFFERS}?country=FR`, load);
    await answer('GET', COMMUNITY, load);
    expect(load).toHaveBeenCalledTimes(3);
  });

  it('shares the call still on its way with a page that asks meanwhile', async () => {
    const answer = apiAnswers();
    let finish;
    const load = vi.fn(() => new Promise((resolve) => (finish = resolve)));
    const first = answer('GET', OFFERS, load);
    const second = answer('GET', OFFERS, load);
    finish(reply(200));
    expect(await first).toBe(await second);
    expect(load).toHaveBeenCalledTimes(1);
  });

  it('keeps a refusal too, so a build never repeats a call the API turned down', async () => {
    const answer = apiAnswers();
    const load = vi.fn(async () => reply(403));
    await answer('GET', OFFERS, load);
    expect((await answer('GET', OFFERS, load)).status).toBe(403);
    expect(load).toHaveBeenCalledTimes(1);
  });

  it('forgets a call that never got an answer, so the next page tries again', async () => {
    const answer = apiAnswers();
    const load = vi.fn().mockRejectedValueOnce(new Error('socket hang up')).mockResolvedValue(reply(200));
    await expect(answer('GET', OFFERS, load)).rejects.toThrow('socket hang up');
    expect((await answer('GET', OFFERS, load)).status).toBe(200);
    expect(load).toHaveBeenCalledTimes(2);
  });

  it('sends anything but a GET through every time', async () => {
    const answer = apiAnswers();
    const load = vi.fn(async () => reply(200));
    await answer('POST', `${OFFERS}/seen`, load);
    await answer('POST', `${OFFERS}/seen`, load);
    expect(load).toHaveBeenCalledTimes(2);
  });
});
