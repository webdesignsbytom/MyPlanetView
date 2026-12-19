// The credits page's list (src/utils/credits/creditSections.js; 18 Dec 2026, the user's wish:
// "build the credits page with all the credits"): every photo the site shows, by where it shows,
// with who took it, its licence and where it's from.
import { describe, expect, it } from 'vitest';
import * as landmarkPhotos from '@/utils/map/landmarkPhotos';
import * as oneShotPhotos from '@/utils/oneShots/oneShotPhotos';
import { POSTCARD_PHOTOS } from '@/utils/postcards/postcardPhotos';
import festivals from 'virtual:country-festival-photos';
import { FESTIVAL_PHOTOS } from '@/content/countries/festivalPhotos.generated';
import { ONE_SHOTS } from '@/utils/oneShots/oneShotItems';
import { HOME_PLACES } from '@/utils/home/destinations';
import {
  CROPPED_WORDS,
  POSTCARD_WORDS,
  creditCount,
  creditCountWords,
  creditElementId,
  creditSections,
  filterCredits,
  nameFromSlug,
} from '@/utils/credits/creditSections';

// A few landmarks as the API lists them
const LANDMARKS = [
  { slug: 'eiffel-tower', name: 'Eiffel Tower', countryCode: 'FR' },
  { slug: 'angkor-wat', name: 'Angkor Wat', countryCode: 'KH' },
  { slug: 'palaces-of-ludwig-ii-neuschwanstein', name: 'Neuschwanstein Castle', countryCode: 'DE' },
];

const build = (overrides = {}) =>
  creditSections({ landmarkPhotos, oneShotPhotos, postcards: POSTCARD_PHOTOS, festivals, landmarks: LANDMARKS, ...overrides });

const sectionOf = (sections, id) => sections.find((section) => section.id === id);
const entriesOf = (section) => section.groups.flatMap((group) => group.entries);
const find = (sections, id) => sections.flatMap((section) => entriesOf(section)).find((item) => item.id === id);
const LANDMARK_COUNT = Object.keys(landmarkPhotos.LANDMARK_PHOTOS).length;

describe('creditSections', () => {
  const sections = build();

  it('has the home page, the pages, the landmarks, the festivals and Life’s One Shots, in that order', () => {
    expect(sections.map((section) => section.id)).toEqual(['home', 'pages', 'landmarks', 'festivals', 'one-shots']);
    for (const section of sections) {
      expect(section.title).toBeTruthy();
      expect(section.where).toBeTruthy();
    }
  });

  it('credits every landmark photo, every festival photo on the guides and every One Shot’s photo', () => {
    expect(entriesOf(sectionOf(sections, 'landmarks'))).toHaveLength(LANDMARK_COUNT);
    expect(LANDMARK_COUNT).toBeGreaterThan(1300);
    expect(entriesOf(sectionOf(sections, 'festivals'))).toHaveLength(festivals.length);
    expect(festivals.length).toBeGreaterThan(100);
    expect(entriesOf(sectionOf(sections, 'one-shots'))).toHaveLength(ONE_SHOTS.filter((item) => oneShotPhotos.ONE_SHOT_PHOTOS[item.key]).length);
    expect(creditCount(sections)).toBe(
      LANDMARK_COUNT + festivals.length + entriesOf(sectionOf(sections, 'one-shots')).length + HOME_PLACES.length + 1 + entriesOf(sectionOf(sections, 'pages')).length,
    );
  });

  it('gives every photo its author, licence and the page it came from, as under the photo itself', () => {
    for (const section of sections) {
      for (const item of entriesOf(section)) {
        expect(item.author, item.id).toBeTruthy();
        expect(item.licence, item.id).toBeTruthy();
        expect(item.source, item.id).toMatch(/^https:\/\//);
        if (/^CC /.test(item.licence)) expect(item.licenceUrl, item.id).toMatch(/^https:\/\/creativecommons\.org\//);
      }
    }
    const eiffel = find(sections, 'landmark:eiffel-tower');
    expect(eiffel.source).toMatch(/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/);
    expect(eiffel.picture.webp).toMatch(/landmarkPhotos\/eiffel-tower-\d+\.webp$/);
    expect(eiffel.word).toBe('Photo');
  });

  it('groups the landmarks by country, A to Z, named as the landmark list names them', () => {
    const groups = sectionOf(sections, 'landmarks').groups;
    expect(groups.find((group) => group.id === 'landmarks-fr').title).toBe('France');
    expect(groups.find((group) => group.id === 'landmarks-fr').entries.map((item) => item.name)).toEqual(['Eiffel Tower']);
    expect(find(sections, 'landmark:angkor-wat').name).toBe('Angkor Wat');
    // The ones this short list doesn't name come last, named from their slugs
    expect(groups.at(-1).title).toBe('Other landmarks');
    const titles = groups.slice(0, -1).map((group) => group.title);
    expect(titles).toEqual([...titles].sort((a, b) => a.localeCompare(b, 'en')));
  });

  it('names every landmark from its slug when the landmark list couldn’t load', () => {
    const groups = sectionOf(build({ landmarks: null }), 'landmarks').groups;
    expect(groups.map((group) => group.title)).toEqual(['Other landmarks']);
    expect(groups[0].entries.find((item) => item.id === 'landmark:angkor-wat').name).toBe('Angkor wat');
    expect(nameFromSlug('humayun-s-tomb')).toBe('Humayun s tomb');
  });

  it('says which landmark photos are also on postcard fronts, cropped', () => {
    const slug = Object.keys(POSTCARD_PHOTOS).find((key) => landmarkPhotos.LANDMARK_PHOTOS[key]);
    expect(find(sections, `landmark:${slug}`).note).toBe(POSTCARD_WORDS);
    const notOnPostcards = Object.keys(landmarkPhotos.LANDMARK_PHOTOS).find((key) => !POSTCARD_PHOTOS[key]);
    expect(find(sections, `landmark:${notOnPostcards}`).note).toBeNull();
  });

  it('groups the festivals by country, each linking to its guide', () => {
    const [first] = festivals;
    const item = find(sections, `festival:${first.key}`);
    expect(item.name).toBe(first.name);
    expect(item.link.to).toBe(`/countries/${first.slug}`);
    expect(item.link.label).toMatch(/ guide$/);
    expect(item.picture.webp).toContain(`festivalPhotos/${first.key}-`);
    expect(FESTIVAL_PHOTOS[first.key]).toBeTruthy();
  });

  it('lists Life’s One Shots by their three lists', () => {
    expect(sectionOf(sections, 'one-shots').groups.map((group) => group.title)).toEqual(['Wildlife', 'Nature’s wonders', 'Journeys and feats']);
    expect(find(sections, 'one-shot:giraffe').name).toBe('Giraffe');
  });

  it('credits the home page’s globe and its twenty photos', () => {
    const home = entriesOf(sectionOf(sections, 'home'));
    expect(home).toHaveLength(HOME_PLACES.length + 1);
    const globe = find(sections, 'home:globe');
    expect(globe).toMatchObject({ author: 'Solar System Scope', licence: 'CC BY 4.0', word: 'Picture', picture: null });
    expect(find(sections, 'home:392').name).toBe('Mount Fuji, Japan');
    expect(find(sections, 'home:392').picture.src).toBeTruthy();
  });

  it('credits the About, FAQ, Pricing, bucket list, challenges, Vs mode and passport pages’ photos, each cut to its shape', () => {
    const groups = sectionOf(sections, 'pages').groups;
    expect(groups.map((group) => [group.title, group.entries.length])).toEqual([
      ['About', 6],
      ['FAQ', 1],
      ['Pricing', 3],
      ['Bucket list', 2],
      ['Challenges', 3],
      ['Vs mode', 2],
      ['Passport', 3],
      ['Country guides', 4],
    ]);
    // The country guides' index (19 Dec 2026): the top's two prints and the banner
    expect(find(sections, 'countries:westminster-palace-and-abbey').place).toBe('At the top of the page');
    expect(find(sections, 'countries:nahanni-national-park')).toMatchObject({ place: 'The banner at the foot of the page', licence: 'Public domain' });
    expect(find(sections, 'countries:historic-city-of-ayutthaya').picture.src).toContain('ayutthaya-1200.webp');
    expect(find(sections, 'countries:paraty-and-ilha-grande')).toMatchObject({ place: 'At the top of the page', licence: 'Public domain' });
    // The challenges pages' top (19 Dec 2026)
    expect(find(sections, 'challenges:uluru-kata-tjuta-national-park').place).toBe('At the top of the challenges pages');
    expect(find(sections, 'challenges:okavango-delta').place).toBe('At the top of the challenges pages');
    for (const item of groups.flatMap((group) => group.entries)) {
      expect(['Public domain', 'CC0']).toContain(item.licence);
      // Vs mode's two keep their whole frame (both 3:2 already)
      expect(item.note).toBe(item.id.startsWith('vs:') ? null : CROPPED_WORDS);
      expect(item.place).toBeTruthy();
    }
    // Vs mode's top (19 Dec 2026)
    expect(find(sections, 'vs:friends-ridge')).toMatchObject({ place: 'At the top of the page', author: 'Matheus Ferrero', licence: 'CC0' });
    expect(find(sections, 'vs:friends-sunset').picture.src).toContain('friends-sunset-1200.webp');
    // The passport page's top (19 Dec 2026)
    expect(find(sections, 'passport:eiffel-tower').place).toBe('At the top of the passport page');
    expect(find(sections, 'passport:nubian-monuments-abu-simbel').picture.src).toContain('abu-simbel-1200.webp');
    expect(find(sections, 'about:palaces-of-ludwig-ii-neuschwanstein').name).toBe('Neuschwanstein Castle');
    expect(find(sections, 'about:couple')).toMatchObject({ author: 'Christopher Burns', licence: 'CC0', licenceUrl: 'https://creativecommons.org/publicdomain/zero/1.0/' });
    // About's banner to the plans (19 Dec 2026)
    expect(find(sections, 'about:plans')).toMatchObject({ place: 'The banner to the plans', author: 'Tim Bogdanov', licence: 'CC0' });
    expect(find(sections, 'about:plans').picture.src).toContain('silver-rock-sunrise-1600.webp');
    // About's banner to the plans (19 Dec 2026)
    expect(find(sections, 'about:plans')).toMatchObject({ place: 'The banner to the plans', author: 'Tim Bogdanov', licence: 'CC0' });
    expect(find(sections, 'about:plans').picture.src).toContain('silver-rock-sunrise-1600.webp');
    // The Pricing page's (19 Dec 2026): the top's two prints and the banner
    expect(find(sections, 'pricing-heroleft:fanjingshan')).toMatchObject({ place: 'The left print at the top of the page', licence: 'CC0' });
    expect(find(sections, 'pricing-heroright:trunk-bay').picture.src).toContain('hero-trunk-bay-1200.webp');
    expect(find(sections, 'pricing-banner:ha-long-bay').place).toBe('The banner at the foot of the page');
    // The FAQ's banner (19 Dec 2026: Cradle Mountain is never to be used on the site again)
    expect(find(sections, 'faq:papahanaumokuakea').picture.src).toContain('papahanaumokuakea-1200.webp');
  });
});

describe('filterCredits', () => {
  const sections = build();

  it('keeps everything with nothing to search for', () => {
    expect(filterCredits(sections, '   ')).toBe(sections);
  });

  it('finds a photo by its name, without caring for capitals or accents', () => {
    const found = filterCredits(sections, 'EIFFEL');
    // Its landmark photo, and the print of it at the top of the passport page (19 Dec 2026)
    expect(found.map((section) => section.id)).toEqual(['pages', 'landmarks']);
    expect(entriesOf(found[0]).map((item) => item.id)).toEqual(['passport:eiffel-tower']);
    expect(entriesOf(found[1]).map((item) => item.id)).toEqual(['landmark:eiffel-tower']);
    expect(creditCount(filterCredits(sections, 'chichen itza'))).toBe(creditCount(filterCredits(sections, 'Chichén Itzá')));
  });

  it('finds photos by their country or list, and by their photographer', () => {
    const france = filterCredits(sections, 'france');
    expect(entriesOf(sectionOf(france, 'landmarks')).map((item) => item.id)).toContain('landmark:eiffel-tower');
    const eiffel = find(sections, 'landmark:eiffel-tower');
    expect(creditCount(filterCredits(sections, eiffel.author))).toBeGreaterThan(0);
    expect(entriesOf(sectionOf(filterCredits(sections, 'wildlife giraffe'), 'one-shots')).map((item) => item.id)).toEqual(['one-shot:giraffe']);
  });

  it('leaves nothing when nothing matches', () => {
    expect(filterCredits(sections, 'zzzz-nothing')).toEqual([]);
  });
});

describe('the words and ids', () => {
  it('says how many photos show', () => {
    expect(creditCountWords(1753, 1753, '')).toBe('All 1,753 photos');
    expect(creditCountWords(3, 1753, 'eiffel')).toBe('3 of 1,753 photos');
    expect(creditCountWords(0, 1753, ' zzz ')).toBe('No photo matches “zzz”.');
  });

  it('makes an element id from a credit’s id', () => {
    expect(creditElementId('landmark:angkor-wat')).toBe('credit-landmark-angkor-wat');
    expect(creditElementId('festival:fr-fête de la musique')).toBe('credit-festival-fr-f-te-de-la-musique');
  });
});
