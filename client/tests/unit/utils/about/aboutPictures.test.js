// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  ABOUT_BAND_PHOTOS,
  ABOUT_HERO_PHOTOS,
  PLANS_PHOTO,
  TRAVELLER_PHOTOS,
  aboutBandPictures,
  aboutHeroPictures,
  plansPicture,
  travellerPicture,
} from '@/utils/about/aboutPictures';
import { vsHeroPictures } from '@/utils/vs/vsHeroPictures';

// The page shows no credit line, so only photos that need none
const FREE = ['Public domain', 'CC0'];
// The hero and the banner to the plans may also have Pixabay's, whose licence asks for no credit either
const HERO_FREE = [...FREE, 'Pixabay Content License'];

describe('the About page’s photos', () => {
  // 20 Dec 2026, the user's wishes: the orange sunset and the mountain river in Neuschwanstein's
  // and Humayun's Tomb's places
  it('puts two prints in the hero, the sunset then the mountain river, each needing no credit', () => {
    expect(ABOUT_HERO_PHOTOS.map((photo) => photo.key)).toEqual(['friends-sunset', 'mountain-river']);
    for (const photo of ABOUT_HERO_PHOTOS) {
      expect(HERO_FREE, photo.key).toContain(photo.licence);
      expect(photo.title, photo.key).toBeTruthy();
      expect(photo.author, photo.key).toBeTruthy();
      expect(photo.source).toMatch(/^https:\/\/(commons\.wikimedia\.org\/wiki\/File:|pixabay\.com\/photos\/)/);
    }
    const pictures = aboutHeroPictures();
    expect(pictures.map((picture) => picture.key)).toEqual(['friends-sunset', 'mountain-river']);
    expect(pictures[0].webp).toMatch(/friends-sunset-640\.webp 640w, .*friends-sunset-1200\.webp 1200w$/);
    // Its files stay in assets/vs/, where Vs mode had them until its medals took its place (21 Dec 2026)
    expect(pictures[0].src).toMatch(/\/vs\/friends-sunset-1200\.webp$/);
    expect(vsHeroPictures().map((picture) => picture.key)).not.toContain('friends-sunset');
    expect(pictures[1].avif).toMatch(/mountain-river-640\.avif 640w, .*mountain-river-1200\.avif 1200w$/);
    expect(pictures[1].src).toContain('mountain-river-1200.webp');
  });

  // 20 Dec 2026, the user's wishes: every card's photo a Pexels download, whose licence asks for
  // no credit either, nor to say a photo was cut
  it('gives each kind of map a photo that needs no credit', () => {
    expect(Object.keys(TRAVELLER_PHOTOS)).toEqual(['solo', 'couple', 'family']);
    for (const id of ['solo', 'couple', 'family']) {
      expect(TRAVELLER_PHOTOS[id].licence, id).toBe('Pexels License');
      expect(TRAVELLER_PHOTOS[id].noCropNote, id).toBe(true);
    }
    for (const [id, photo] of Object.entries(TRAVELLER_PHOTOS)) {
      expect([...FREE, 'Pexels License'], id).toContain(photo.licence);
      expect(photo.source).toMatch(/^https:\/\/(commons\.wikimedia\.org\/wiki\/File:|www\.pexels\.com\/photo\/)/);
      expect(photo.title, id).toBeTruthy();
      expect(photo.author, id).toBeTruthy();
      const picture = travellerPicture(id);
      expect(picture.webp).toMatch(new RegExp(`traveller-${id}-480\\.webp 480w, .*traveller-${id}-960\\.webp 960w$`));
      expect(picture.src).toContain(`traveller-${id}-960.webp`);
    }
    expect(travellerPicture('nobody')).toBeNull();
  });

  // 20 Dec 2026, the user's wish: three prints under "How it works", the user's Pexels downloads
  it('gives the three prints under “How it works” photos that need no credit, at two widths', () => {
    expect(ABOUT_BAND_PHOTOS.map((photo) => photo.key)).toEqual(['train-backpack', 'beach-sunset', 'river-boat']);
    for (const photo of ABOUT_BAND_PHOTOS) {
      expect(photo.licence, photo.key).toBe('Pexels License');
      expect(photo.source).toMatch(/^https:\/\/www\.pexels\.com\/photo\/\d+\/$/);
      expect(photo.title, photo.key).toBeTruthy();
      expect(photo.author, photo.key).toBeTruthy();
    }
    const pictures = aboutBandPictures();
    expect(pictures.map((picture) => picture.key)).toEqual(['train-backpack', 'beach-sunset', 'river-boat']);
    for (const picture of pictures) {
      expect(picture.avif).toMatch(new RegExp(`band-${picture.key}-640\\.avif 640w, .*band-${picture.key}-1200\\.avif 1200w$`));
      expect(picture.src).toContain(`band-${picture.key}-1200.webp`);
    }
  });

  // 19 Dec 2026, the user's wish: a banner to the plans; since 20 Dec 2026 (the user's wish: "a
  // travelling image") a traveller at an airport's departure boards, Pixabay's
  it('gives the banner to the plans a photo that needs no credit, at two widths', () => {
    expect(HERO_FREE).toContain(PLANS_PHOTO.licence);
    expect(PLANS_PHOTO.source).toMatch(/^https:\/\/(commons\.wikimedia\.org\/wiki\/File:|pixabay\.com\/photos\/)/);
    expect(PLANS_PHOTO.title).toBeTruthy();
    expect(PLANS_PHOTO.author).toBeTruthy();
    const picture = plansPicture();
    expect(picture.avif).toMatch(/airport-departures-960\.avif 960w, .*airport-departures-1600\.avif 1600w$/);
    expect(picture.src).toContain('airport-departures-1600.webp');
  });
});
