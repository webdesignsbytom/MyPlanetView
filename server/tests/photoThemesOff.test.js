// The monthly photo themes switched off (14 Dec 2026, the user's wish: src/utils/constants/features.js):
// no theme badges, no new challenge counting theme photos, and every theme route a 404. The
// files that test the themes themselves turn the switch on (badges.test.js and the rest).
import { describe, expect, it, vi } from 'vitest';
import { PHOTO_THEMES_ON } from '../src/utils/constants/features.js';
import { BADGES, BADGE_KEYS, badgeProgress, isShownBadgeKey } from '../src/utils/badges.js';
import { storyBadge } from '../src/utils/badgeStories.js';
import { CHALLENGE_MEASURES, NEW_CHALLENGE_MEASURES, parseChallengeInput } from '../src/utils/challenges.js';
import { photoThemesOnly } from '../src/middleware/photoThemes.js';

describe('the monthly photo themes, switched off', () => {
  it('are off', () => {
    expect(PHOTO_THEMES_ON).toBe(false);
  });

  it('have no badges listed, counted or with a story, and an earned one is no longer shown', () => {
    expect(BADGES.some((badge) => badge.group === 'themes')).toBe(false);
    expect(BADGE_KEYS.filter((key) => key.startsWith('themes-'))).toEqual([]);
    expect(badgeProgress({ themes: 12 }).some((badge) => badge.key.startsWith('themes-'))).toBe(false);
    expect(storyBadge('themes-3')).toBeNull();
    expect(isShownBadgeKey('themes-12')).toBe(false);
    expect(isShownBadgeKey('countries-5')).toBe(true);
    expect(isShownBadgeKey('collect-FR-gold')).toBe(true);
  });

  it('can’t be what a new challenge counts, though one made before keeps its measure', () => {
    expect(CHALLENGE_MEASURES).toContain('THEME_PHOTOS');
    expect(NEW_CHALLENGE_MEASURES).toEqual(['NEW_COUNTRIES', 'COUNTRIES', 'LANDMARKS']);
    const body = { title: 'Theme photos', measure: 'THEME_PHOTOS', startsOn: '2027-01-01', endsOn: '2027-12-31', target: null };
    expect(parseChallengeInput(body)).toEqual({ ok: false, message: 'challengeInvalid' });
    expect(parseChallengeInput({ ...body, measure: 'LANDMARKS' }).ok).toBe(true);
    const existing = { measure: 'THEME_PHOTOS', startsOn: '2027-01-01', endsOn: '2027-12-31' };
    expect(parseChallengeInput({ title: 'Renamed' }, { existing })).toEqual({ ok: true, data: { title: 'Renamed' } });
  });

  it('answer every theme route with a 404, never going on', () => {
    const res = { status: vi.fn(() => res), json: vi.fn(() => res) };
    const next = vi.fn();
    photoThemesOnly({}, res, next);
    expect(next).not.toHaveBeenCalled();
    expect(res.status).toHaveBeenCalledWith(404);
    expect(res.json).toHaveBeenCalledWith(expect.objectContaining({ message: '404 Not Found' }));
  });
});
