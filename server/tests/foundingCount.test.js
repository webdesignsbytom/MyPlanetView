// The founding members' places left, as the public pages show them: counted, then kept a minute
// (26 Dec 2026, the user: it was kept an hour, so places taken or given back showed late)
import { beforeEach, describe, expect, it, vi } from 'vitest';

const db = vi.hoisted(() => ({ countTakenPlaces: vi.fn() }));
vi.mock('../src/domain/foundingPlaces.js', () => ({
  countTakenPlaces: db.countTakenPlaces,
  claimFoundingPlaceInDB: vi.fn(),
  applyFoundingChangeInDB: vi.fn(),
  findFoundingPlace: vi.fn(),
}));
vi.mock('../src/services/billing/stripe.js', () => ({ foundingPricesSet: () => true, priceKind: () => null }));

const { forgetPlacesLeft, keptPlacesLeft } = await import('../src/services/billing/founding.js');
const { FOUNDING_COUNT_KEPT_SECONDS } = await import('../src/utils/foundingPlaces.js');
const { FOUNDING_PLACES } = await import('../src/utils/constants/plans.js');

beforeEach(() => {
  db.countTakenPlaces.mockReset();
  forgetPlacesLeft();
});

describe('keptPlacesLeft', () => {
  it('is kept a minute, then counted again', async () => {
    expect(FOUNDING_COUNT_KEPT_SECONDS).toBe(60);
    const start = new Date('2027-01-10T12:00:00Z');
    db.countTakenPlaces.mockResolvedValueOnce(10).mockResolvedValueOnce(FOUNDING_PLACES);
    expect(await keptPlacesLeft(start)).toBe(FOUNDING_PLACES - 10);
    // Within the minute: the same count, not asked again
    expect(await keptPlacesLeft(new Date(start.getTime() + 59_000))).toBe(FOUNDING_PLACES - 10);
    expect(db.countTakenPlaces).toHaveBeenCalledTimes(1);
    // A minute on: counted afresh, so the last places gone show
    expect(await keptPlacesLeft(new Date(start.getTime() + 60_000))).toBe(0);
    expect(db.countTakenPlaces).toHaveBeenCalledTimes(2);
  });

  it('counts again at once when the instance was told a place changed', async () => {
    const now = new Date('2027-01-10T12:00:00Z');
    db.countTakenPlaces.mockResolvedValueOnce(3).mockResolvedValueOnce(4);
    expect(await keptPlacesLeft(now)).toBe(FOUNDING_PLACES - 3);
    forgetPlacesLeft();
    expect(await keptPlacesLeft(now)).toBe(FOUNDING_PLACES - 4);
  });
});
