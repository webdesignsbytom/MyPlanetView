// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { CHALLENGES_HERO_SLUGS, CHALLENGES_OWN_PHOTOS, challengesHeroPictures } from '@/utils/challenges/challengePictures';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';
import { CHALLENGES_PAGE, CHANGE_CHALLENGE, START_CHALLENGE, VS_CARD } from '@/utils/challenges/challengeWords';

// 19 Dec 2026, the user's wish: the challenges pages' top like About's, which shows no credit line
describe('the challenges pages’ photos', () => {
  // A third the same day, the user's wish: "i want 3 photos"; the balloons over Cappadocia in the
  // Okavango's place (20 Dec 2026, the user's pick), the user's Pixabay download
  it('are three photos that need no credit, at two widths', () => {
    expect(CHALLENGES_HERO_SLUGS).toEqual(['great-wall-of-china-badaling', 'cappadocia-balloons', 'uluru-kata-tjuta-national-park']);
    for (const slug of CHALLENGES_HERO_SLUGS) {
      const own = CHALLENGES_OWN_PHOTOS[slug];
      const licence = own ? own.licence : LICENCES[LANDMARK_PHOTOS[slug]?.[3]]?.[0];
      expect(['Public domain', 'CC0', 'Pixabay Content License'], slug).toContain(licence);
    }
    expect(CHALLENGES_OWN_PHOTOS['cappadocia-balloons']).toMatchObject({ author: 'seminpaek', source: 'https://pixabay.com/photos/hot-air-balloon-7217175/' });
    const [wall, balloons, uluru] = challengesHeroPictures();
    expect(wall.avif).toMatch(/great-wall-640\.avif 640w, .*great-wall-1200\.avif 1200w$/);
    expect(balloons.webp).toMatch(/cappadocia-balloons-640\.webp 640w, .*cappadocia-balloons-1200\.webp 1200w$/);
    expect(uluru.src).toContain('uluru-1200.webp');
  });
});

describe('the challenges pages’ words', () => {
  it('say what a challenge counts, as the form offers it', () => {
    expect(CHALLENGES_PAGE.title).toBe('Challenges');
    expect(CHALLENGES_PAGE.intro).toContain('new countries, countries or landmarks');
    expect(CHALLENGES_PAGE.intro).toContain('never your map');
    expect(START_CHALLENGE.title).toBe('Start a challenge');
    expect(CHANGE_CHALLENGE.title).toBe('Edit the challenge');
    expect(VS_CARD.link).toBe('Open Vs mode');
  });
});
