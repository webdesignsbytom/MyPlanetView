// Is the database reachable? (src/services/system/databaseReady.js; 31 Dec 2026, the audit's
// LIVE-6): a few tries a few seconds apart before the daily clean-up gives up.
import { describe, expect, it, vi } from 'vitest';
import { DATABASE_RETRY_MS, DATABASE_TRIES, waitForDatabase } from '../src/services/system/databaseReady.js';

vi.spyOn(console, 'error').mockImplementation(() => {});

describe('waitForDatabase', () => {
  it('answers at once when the database does', async () => {
    const check = vi.fn().mockResolvedValue([{ ok: 1 }]);
    const wait = vi.fn();
    expect(await waitForDatabase({ check, wait })).toBe(true);
    expect(check).toHaveBeenCalledTimes(1);
    expect(wait).not.toHaveBeenCalled();
  });

  it('tries again a few seconds later, and goes on once it answers', async () => {
    const check = vi.fn().mockRejectedValueOnce(new Error('Can’t reach database server')).mockRejectedValueOnce(new Error('again')).mockResolvedValue([]);
    const wait = vi.fn().mockResolvedValue();
    expect(await waitForDatabase({ check, wait })).toBe(true);
    expect(check).toHaveBeenCalledTimes(3);
    expect(wait).toHaveBeenCalledTimes(2);
    expect(wait).toHaveBeenCalledWith(DATABASE_RETRY_MS);
  });

  it('gives up after its tries, well inside the 60 seconds Vercel allows a run', async () => {
    const check = vi.fn().mockRejectedValue(new Error('Can’t reach database server'));
    const wait = vi.fn().mockResolvedValue();
    expect(await waitForDatabase({ check, wait })).toBe(false);
    expect(check).toHaveBeenCalledTimes(DATABASE_TRIES);
    // No wait after the last try
    expect(wait).toHaveBeenCalledTimes(DATABASE_TRIES - 1);
    // Each try can take the pool's 5-second connect time-out, plus the waits between them
    expect(DATABASE_TRIES * 5000 + (DATABASE_TRIES - 1) * DATABASE_RETRY_MS).toBeLessThanOrEqual(40_000);
  });
});
