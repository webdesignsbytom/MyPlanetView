// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { HOME_SHOT_KEYS, homeShot } from '@/utils/home/homeShots';
import { homeCollect } from '@/utils/data/homeData';

// The home page's pictures of the site (21 Dec 2026): images/src/tools/home-pictures.mjs makes
// each at two widths in AVIF and WebP, listed in homeShotFiles.js
describe('the home page’s pictures', () => {
  it('has every picture the page names', () => {
    for (const key of ['album', 'country', 'share', 'slideshow', 'world', 'celebrate', 'trip', 'bucket', 'oneshots', 'timeline', 'passport', 'countrymap', 'flights', 'badges', 'stats', 'starry', 'poster', 'postcard']) {
      expect(HOME_SHOT_KEYS).toContain(key);
    }
  });

  it('gives each one as a print’s sources, AVIF and WebP at both widths', () => {
    for (const key of HOME_SHOT_KEYS) {
      const shot = homeShot(key);
      expect(shot.key).toBe(key);
      expect(shot.avif).toMatch(new RegExp(`${key}-640\\.avif 640w, .*${key}-1200\\.avif 1200w`));
      expect(shot.webp).toMatch(new RegExp(`${key}-640\\.webp 640w, .*${key}-1200\\.webp 1200w`));
      expect(shot.src).toMatch(new RegExp(`${key}-1200\\.webp$`));
    }
  });

  // 26 Dec 2026, the user's wish: the badges picture is the share card's look with the badges on
  // it, in one piece that fits the frame (a wide ticket, nothing cut off), not the badges panel
  it('says the badges picture is the Ten countries badge’s card', () => {
    const badges = homeCollect.shots.find((shot) => shot.key === 'badges');
    expect(badges.caption).toBe('Badges, goals and medals');
    expect(badges.alt).toBe('The Ten countries badge’s share card: a badge for each of the ten countries, and the map’s 20 countries, 5 continents and 25 landmarks on its stub');
  });

  // 26 Dec 2026, the user's wishes, "swap these two around": the numbers before the badges, then
  // before the airport stamps
  it('shows the collecting pictures in the user’s order', () => {
    expect(homeCollect.shots.map((shot) => shot.key)).toEqual(['passport', 'countrymap', 'stats', 'flights', 'badges', 'starry']);
  });

  it('gives nothing for a picture it hasn’t', () => {
    expect(homeShot('nowhere')).toBeNull();
  });
});
