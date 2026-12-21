// @vitest-environment node
// The daily landmark's top (21 Dec 2026, the user's wish: "3 smaller images on each side of the
// text. with pictures of landmarks in them"): six landmark prints, none credited on the page
import { describe, expect, it } from 'vitest';
import { DAILY_HERO_SLUGS, DAILY_HERO_WORDS, dailyHeroPictures } from '@/utils/daily/dailyHeroPictures';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';
import { PASSPORT_HERO_SLUGS } from '@/utils/passport/passportHero';
import { COUNTRIES_HERO_SLUGS } from '@/utils/countries/countriesPictures';
import { CHALLENGES_HERO_SLUGS } from '@/utils/challenges/challengePictures';
import { PRICING_PHOTO_SLUGS } from '@/utils/pricing/pricingPictures';

describe('the daily landmark’s hero', () => {
  // The Sydney Opera House, the Taj Mahal, Angkor Wat and Itsukushima Shrine in Big Ben's, the Great
  // Wall's, the Alhambra's and the Citadelle Laferrière's places (21 Dec 2026, the user's wish), CC
  // BY-SA, credited on the credits page alone, as the guides' index's Giza and Paharpur
  it('shows six landmark photos, three a side, each with its own licence', () => {
    expect(DAILY_HERO_SLUGS).toEqual([
      'sydney-opera-house',
      'taj-mahal',
      'humayun-s-tomb',
      'angkor-wat',
      'uluru-kata-tjuta-national-park',
      'itsukushima-shrine',
    ]);
    const picked = {
      'sydney-opera-house': ['Roybb95', 'CC BY-SA 3.0'],
      'taj-mahal': [null, 'CC BY-SA 3.0'],
      'humayun-s-tomb': [null, 'CC0'],
      'angkor-wat': ['Fuzheado', 'CC BY-SA 2.0'],
      'uluru-kata-tjuta-national-park': [null, 'Public domain'],
      'itsukushima-shrine': ['JordyMeow', 'CC BY-SA 3.0'],
    };
    for (const slug of DAILY_HERO_SLUGS) {
      const photo = LANDMARK_PHOTOS[slug];
      expect(photo, slug).toBeTruthy();
      const [author, licence] = picked[slug];
      expect(LICENCES[photo[3]][0], slug).toBe(licence);
      if (author) expect(photo[2], slug).toBe(author);
    }
  });

  // The user's rule (21 Dec 2026): a page's photo is never another page's
  it('uses no landmark another page’s top already shows', () => {
    const elsewhere = new Set([...PASSPORT_HERO_SLUGS, ...COUNTRIES_HERO_SLUGS, ...CHALLENGES_HERO_SLUGS, ...Object.values(PRICING_PHOTO_SLUGS)]);
    for (const slug of DAILY_HERO_SLUGS) expect(elsewhere.has(slug), slug).toBe(false);
  });

  it('gives each print its two copies, narrowest first', () => {
    const pictures = dailyHeroPictures();
    expect(pictures.map((picture) => picture.key)).toEqual(DAILY_HERO_SLUGS);
    expect(pictures[0].avif).toMatch(/sydney-opera-house-480\.avif 480w, .*sydney-opera-house-800\.avif 800w$/);
    expect(pictures[3].webp).toMatch(/angkor-wat-480\.webp 480w, .*angkor-wat-800\.webp 800w$/);
    expect(pictures[5].src).toContain('itsukushima-shrine-800.webp');
  });

  it('calls it the daily landmark game and says what the game is', () => {
    // 21 Dec 2026, the user's wish: "the h1 needs to say the daily landmark game"
    expect(DAILY_HERO_WORDS.title).toBe('The daily landmark game');
    expect(DAILY_HERO_WORDS.lines.join(' ')).toBe(
      'One landmark a day, drawn as a little 3D model. Guess which country it’s in, in six tries, then share your squares with your friends.',
    );
  });
});
