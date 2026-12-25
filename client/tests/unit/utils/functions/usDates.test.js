import { afterEach, describe, expect, it, vi } from 'vitest';

import { isUsTimeZone } from '@/utils/functions/usDates';

// usesUsDates reads the browser's zone once, so each case loads the module afresh
async function usesUsDatesIn(timeZone) {
  vi.resetModules();
  vi.spyOn(Intl, 'DateTimeFormat').mockImplementation(() => ({ resolvedOptions: () => ({ timeZone }) }));
  const { usesUsDates } = await import('@/utils/functions/usDates');
  return usesUsDates();
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe('isUsTimeZone', () => {
  it('knows the 50 states’ zones', () => {
    for (const zone of [
      'America/New_York',
      'America/Chicago',
      'America/Denver',
      'America/Phoenix',
      'America/Los_Angeles',
      'America/Anchorage',
      'Pacific/Honolulu',
      'America/Indiana/Indianapolis',
      'America/Kentucky/Louisville',
      'America/North_Dakota/Center',
      'America/Boise',
      'US/Eastern',
      'US/Pacific',
    ]) {
      expect(isUsTimeZone(zone), zone).toBe(true);
    }
  });

  it('leaves out everywhere else, Canada and Mexico too', () => {
    for (const zone of ['Europe/London', 'Asia/Singapore', 'UTC', 'America/Toronto', 'America/Vancouver', 'America/Mexico_City', 'America/Puerto_Rico', 'Australia/Sydney', '', null, undefined]) {
      expect(isUsTimeZone(zone), String(zone)).toBe(false);
    }
  });
});

describe('usesUsDates', () => {
  it('is true in an American zone and false elsewhere', async () => {
    expect(await usesUsDatesIn('America/Chicago')).toBe(true);
    expect(await usesUsDatesIn('Europe/London')).toBe(false);
  });

  it('reads the zone only once', async () => {
    vi.resetModules();
    const spy = vi.spyOn(Intl, 'DateTimeFormat').mockImplementation(() => ({ resolvedOptions: () => ({ timeZone: 'America/Denver' }) }));
    const { usesUsDates } = await import('@/utils/functions/usDates');
    expect([usesUsDates(), usesUsDates()]).toEqual([true, true]);
    expect(spy).toHaveBeenCalledTimes(1);
  });

  it('is false when the zone can’t be read', async () => {
    vi.resetModules();
    vi.spyOn(Intl, 'DateTimeFormat').mockImplementation(() => {
      throw new Error('no Intl');
    });
    const { usesUsDates } = await import('@/utils/functions/usDates');
    expect(usesUsDates()).toBe(false);
  });

  it('writes the day month first for an American, by default', async () => {
    vi.resetModules();
    vi.doMock('@/utils/functions/usDates', () => ({ usesUsDates: () => true }));
    const { formatDay, formatTime } = await import('@/utils/functions/dates');
    expect(formatDay('2026-11-14')).toBe('11/14/2026');
    expect(formatTime('2026-11-14T21:05:00Z')).toBe('9:05 PM');
    vi.doUnmock('@/utils/functions/usDates');
  });
});
