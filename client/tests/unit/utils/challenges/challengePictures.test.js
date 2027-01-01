// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  CHALLENGES_BAND_PHOTOS,
  CHALLENGES_HERO_SLUGS,
  CHALLENGES_OWN_PHOTOS,
  OUR_LICENCE,
  challengesBandPictures,
  challengesHeroPictures,
} from '@/utils/challenges/challengePictures';
import { vsHeroPictures } from '@/utils/vs/vsHeroPictures';
import { heroPictures } from '@/utils/bucketList/bucketHero';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';
import { CompanyName } from '@/utils/constants/constants';
import { CHALLENGES_PAGE, CHANGE_CHALLENGE, START_CHALLENGE, VS_CARD } from '@/utils/challenges/challengeWords';

// 19 Dec 2026, the user's wish: the challenges pages' top like About's, which shows no credit line
describe('the challenges pages’ photos', () => {
  // A third the same day, the user's wish: "i want 3 photos"; the balloons over Cappadocia in the
  // Okavango's place (20 Dec 2026, the user's pick), the user's Pixabay download; the user's own
  // Mongol Rally photos in the Great Wall's and Uluru's places, and a fourth, a zipline over the
  // jungle, the user's Pexels download (20 Dec 2026, the user's wishes)
  it('are four photos that need no credit, at two widths', () => {
    expect(CHALLENGES_HERO_SLUGS).toEqual(['mongol-rally-cars', 'cappadocia-balloons', 'mongol-rally-statue', 'jungle-zipline']);
    for (const slug of CHALLENGES_HERO_SLUGS) {
      const own = CHALLENGES_OWN_PHOTOS[slug];
      // The user's own, credited to the site, all rights reserved, with no link
      if (own?.ours) {
        expect(own, slug).toMatchObject({ author: CompanyName, licence: OUR_LICENCE });
        expect(own.source, slug).toBeUndefined();
        continue;
      }
      const licence = own ? own.licence : LICENCES[LANDMARK_PHOTOS[slug]?.[3]]?.[0];
      expect(['Public domain', 'CC0', 'Pixabay Content License', 'Pexels License'], slug).toContain(licence);
    }
    expect(OUR_LICENCE).toBe('All rights reserved');
    expect(CHALLENGES_OWN_PHOTOS['mongol-rally-cars'].ours).toBe(true);
    expect(CHALLENGES_OWN_PHOTOS['mongol-rally-statue'].ours).toBe(true);
    expect(CHALLENGES_OWN_PHOTOS['cappadocia-balloons']).toMatchObject({ author: 'seminpaek', source: 'https://pixabay.com/photos/hot-air-balloon-7217175/' });
    expect(CHALLENGES_OWN_PHOTOS['jungle-zipline']).toMatchObject({ author: 'jcarlospt', licence: 'Pexels License', source: 'https://www.pexels.com/photo/23696872/' });
    const [cars, balloons, statue, zipline] = challengesHeroPictures();
    expect(cars.avif).toMatch(/mongol-rally-cars-640\.avif 640w, .*mongol-rally-cars-1200\.avif 1200w$/);
    expect(balloons.webp).toMatch(/cappadocia-balloons-640\.webp 640w, .*cappadocia-balloons-1200\.webp 1200w$/);
    expect(statue.src).toContain('mongol-rally-statue-1200.webp');
    expect(zipline.webp).toMatch(/jungle-zipline-640\.webp 640w, .*jungle-zipline-1200\.webp 1200w$/);
  });

  // 21 Dec 2026, the user's wish: "two images just like the about page hero, with the stamps. above
  // the questions on the challenges page"
  // The same day, the user's word: "cant use these 2 images on the challenges page cos we already use
  // them on other pages" (Vs mode's friends and the bucket list's skydive were here)
  // The snowboarder in the iceberg's place (21 Dec 2026, the user's wish), their Pixabay download
  it('above the questions are the page’s own marathon and snowboarder, needing no credit, used on no other page', () => {
    expect(CHALLENGES_BAND_PHOTOS.map((photo) => photo.key)).toEqual(['brussels-marathon', 'mountain-snowboarder']);
    const [runners, snowboarder] = CHALLENGES_BAND_PHOTOS;
    expect(runners).toMatchObject({ licence: 'CC0', author: 'Martins Zemlickis' });
    expect(runners.source).toMatch(/^https:\/\/commons\.wikimedia\.org\/wiki\/File:.*_\(Unsplash\)\.jpg$/);
    expect(snowboarder).toMatchObject({ licence: 'Pixabay Content License', author: 'mzarkova', source: 'https://pixabay.com/photos/woman-2982387/' });
    // What the credits page shows of each
    for (const photo of CHALLENGES_BAND_PHOTOS) expect(photo.title && photo.author, photo.key).toBeTruthy();
    const [marathon, snow] = challengesBandPictures();
    expect(marathon.avif).toMatch(/challenges\/brussels-marathon-640\.avif 640w, .*challenges\/brussels-marathon-1200\.avif 1200w$/);
    expect(snow.webp).toMatch(/challenges\/mountain-snowboarder-640\.webp 640w, .*challenges\/mountain-snowboarder-1200\.webp 1200w$/);
    // Neither is another page's photo
    const elsewhere = [...vsHeroPictures(), ...heroPictures()].map((picture) => picture.src);
    for (const picture of [marathon, snow]) expect(elsewhere).not.toContain(picture.src);
  });
});

describe('the challenges pages’ words', () => {
  it('say what a challenge counts, as the form offers it', () => {
    expect(CHALLENGES_PAGE.title).toBe('Challenges');
    // 20 Dec 2026 (docs/history/HISTORY.md job 23), the user: "It can be anything"
    expect(CHALLENGES_PAGE.tagline).toBe('Challenge your friends to anything.');
    expect(CHALLENGES_PAGE.intro).toContain('the Mongol Rally');
    expect(CHALLENGES_PAGE.intro).toContain('never your map');
    expect(START_CHALLENGE.title).toBe('Start a challenge');
    expect(CHANGE_CHALLENGE.title).toBe('Edit the challenge');
    expect(VS_CARD.link).toBe('Open Vs mode');
  });
});
