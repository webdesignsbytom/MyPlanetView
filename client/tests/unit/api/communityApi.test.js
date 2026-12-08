// The community counts (src/api/communityApi.js; docs/API.md "Community counts")
import { beforeEach, describe, expect, it } from 'vitest';
import { vi } from 'vitest';
import client from '@/api/client';
import { forgetCommunityCounts, getCommunityCounts } from '@/api/communityApi';

vi.mock('@/api/client', async () => {
  const { makeFakeClient } = await import('./fakeClient.js');
  return { default: makeFakeClient(), apiHost: '' };
});

beforeEach(() => {
  client.reset();
  forgetCommunityCounts();
});

describe('getCommunityCounts', () => {
  it('asks once a visit, without the session cookie, and shares the answer', async () => {
    client.answerWith({ countriesColouredIn: 48210 });
    const [a, b] = await Promise.all([getCommunityCounts(), getCommunityCounts()]);
    expect(a).toEqual({ countriesColouredIn: 48210 });
    expect(b).toBe(a);
    await getCommunityCounts();
    expect(client.get).toHaveBeenCalledTimes(1);
    expect(client.get).toHaveBeenCalledWith('/api/community', false);
  });

  it('forgets a failed request, so the next page asks again', async () => {
    client.get.mockRejectedValueOnce(new Error('offline'));
    await expect(getCommunityCounts()).rejects.toThrow('offline');
    client.answerWith({ countriesColouredIn: null });
    await expect(getCommunityCounts()).resolves.toEqual({ countriesColouredIn: null });
    expect(client.get).toHaveBeenCalledTimes(2);
  });
});
