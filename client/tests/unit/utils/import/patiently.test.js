// @vitest-environment node
// Waiting out the server's "slow down" (src/utils/import/patiently.js), shared by the
// Polarsteps import and the photo scan's uploads.
import { afterEach, describe, expect, it, vi } from 'vitest';
import { makePatient, sleep, statusOf, stopped, waitAsked } from '@/utils/import/patiently';

const failure = (status, headers = {}) => Object.assign(new Error('nope'), { response: { status, headers } });

afterEach(() => vi.useRealTimers());

describe('patiently', () => {
  it('reads the status and how long to wait', () => {
    expect(statusOf(failure(429))).toBe(429);
    expect(statusOf(new Error('offline'))).toBeNull();
    expect(waitAsked(failure(429, { 'retry-after': '30' }))).toBe(30000);
    expect(waitAsked(failure(429, { 'ratelimit-reset': '5' }))).toBe(5000);
    // Never more than 15 minutes; a minute when the server doesn't say
    expect(waitAsked(failure(429, { 'retry-after': '99999' }))).toBe(15 * 60 * 1000);
    expect(waitAsked(failure(429))).toBe(60000);
    expect(stopped()).toMatchObject({ name: 'AbortError' });
  });

  it('runs a job again after the wait, saying when the wait starts and ends', async () => {
    vi.useFakeTimers();
    const onWait = vi.fn();
    const job = vi.fn().mockRejectedValueOnce(failure(429, { 'retry-after': '2' })).mockResolvedValue('done');
    const running = makePatient({ onWait })(job);
    await vi.advanceTimersByTimeAsync(2000);
    expect(await running).toBe('done');
    expect(job).toHaveBeenCalledTimes(2);
    expect(onWait.mock.calls.map(([until]) => (until === null ? null : 'time'))).toEqual(['time', null]);
  });

  it('throws any other failure at once', async () => {
    const job = vi.fn().mockRejectedValue(failure(500));
    await expect(makePatient()(job)).rejects.toMatchObject({ response: { status: 500 } });
    expect(job).toHaveBeenCalledTimes(1);
  });

  it('stops a wait when asked', async () => {
    const controller = new AbortController();
    const waiting = sleep(60000, controller.signal);
    controller.abort();
    await expect(waiting).rejects.toMatchObject({ name: 'AbortError' });
    await expect(makePatient({ signal: controller.signal })(vi.fn())).rejects.toMatchObject({ name: 'AbortError' });
  });
});
