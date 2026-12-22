// @vitest-environment node
// Vs mode's top (19 Dec 2026): four prints since 21 Dec 2026 (the user's wish: "make it 4 images in
// both"), the trophies in the medals' place, each file named for what it shows ("rename all the
// images something good for seo"), none needing a credit line
import { describe, expect, it } from 'vitest';
import { VS_GROUP_HERO_PHOTOS, VS_HERO_PHOTOS, vsGroupHeroPictures, vsHeroPictures } from '@/utils/vs/vsHeroPictures';

// Licences that ask for no credit beside the photo, and where each kind comes from
const NO_CREDIT_LINE = ['Public domain', 'CC0', 'Pixabay Content License', 'Pexels License', 'Unsplash License'];
const SOURCES = /^https:\/\/(commons\.wikimedia\.org\/wiki\/File:|pixabay\.com\/photos\/|www\.pexels\.com\/photo\/|unsplash\.com\/photos\/)/;

const checkPhotos = (photos) => {
  for (const [key, photo] of Object.entries(photos)) {
    expect(NO_CREDIT_LINE, key).toContain(photo.licence);
    expect(photo.title, key).toBeTruthy();
    expect(photo.author, key).toBeTruthy();
    expect(photo.source, key).toMatch(SOURCES);
  }
};

describe('Vs mode’s hero photos', () => {
  it('are four, the left side’s two then the right side’s, each needing no credit line, with its title and author for the credits page', () => {
    expect(Object.keys(VS_HERO_PHOTOS)).toEqual(['friends-laughing-mountain-ridge', 'friends-jumping-at-sunset', 'trophies-and-medals', 'friends-dancing-in-the-street']);
    checkPhotos(VS_HERO_PHOTOS);
    expect(VS_HERO_PHOTOS['trophies-and-medals']).toMatchObject({ author: 'Mick Haupt', licence: 'Unsplash License', source: 'https://unsplash.com/photos/6FZ3kl_ppBM' });
    expect(VS_HERO_PHOTOS['friends-jumping-at-sunset']).toMatchObject({ author: 'geralt', licence: 'Pixabay Content License' });
    expect(VS_HERO_PHOTOS['friends-dancing-in-the-street']).toMatchObject({ author: 'surprising_media', licence: 'Pixabay Content License' });
  });

  it('gives each print its copies, narrowest first, each file named for what it shows', () => {
    const pictures = vsHeroPictures();
    expect(pictures.map((picture) => picture.key)).toEqual(Object.keys(VS_HERO_PHOTOS));
    for (const picture of pictures) {
      expect(picture.avif).toMatch(new RegExp(`${picture.key}-640\\.avif 640w, .*${picture.key}-1200\\.avif 1200w$`));
      expect(picture.webp).toMatch(new RegExp(`${picture.key}-640\\.webp 640w, .*${picture.key}-1200\\.webp 1200w$`));
      expect(picture.src).toContain(`${picture.key}-1200.webp`);
    }
    // The medals are gone
    expect(pictures.some((picture) => /[/\\](medals|friends-ridge)-1200/.test(picture.src))).toBe(false);
  });
});

// A comparison's own page (21 Dec 2026, the user: "you cant use these images we already use them on
// pages"): four photos of its own
describe('a comparison’s hero photos', () => {
  it('are four of its own, the left side’s two then the right side’s, none of Vs mode’s', () => {
    expect(Object.keys(VS_GROUP_HERO_PHOTOS)).toEqual(['hikers-climbing-mountain-peak', 'friends-group-selfie', 'friends-hiking-together', 'friends-dancing-lake-sunset']);
    checkPhotos(VS_GROUP_HERO_PHOTOS);
    expect(VS_GROUP_HERO_PHOTOS['friends-group-selfie']).toMatchObject({ author: 'Vitaly Gariev', licence: 'Unsplash License', source: 'https://unsplash.com/photos/FFbz6BIRCV0' });
    expect(VS_GROUP_HERO_PHOTOS['friends-dancing-lake-sunset']).toMatchObject({ author: 'Vitaly Gariev', licence: 'Unsplash License', source: 'https://unsplash.com/photos/iqr2NaFrCKE' });
    const own = vsGroupHeroPictures();
    expect(own.map((picture) => picture.key)).toEqual(Object.keys(VS_GROUP_HERO_PHOTOS));
    for (const picture of own) expect(picture.avif).toMatch(new RegExp(`${picture.key}-640\\.avif 640w, .*${picture.key}-1200\\.avif 1200w$`));
    const vsPage = new Set(vsHeroPictures().map((picture) => picture.src));
    for (const picture of own) expect(vsPage.has(picture.src)).toBe(false);
  });
});
