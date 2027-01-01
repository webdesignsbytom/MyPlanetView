// The credits page's list (src/utils/credits/creditSections.js; 18 Dec 2026, the user's wish:
// "build the credits page with all the credits"): every photo the site shows, by where it shows,
// with who took it, its licence and where it's from.
import { describe, expect, it } from 'vitest';
import * as landmarkPhotos from '@/utils/map/landmarkPhotos';
import * as oneShotPhotos from '@/utils/oneShots/oneShotPhotos';
import { POSTCARD_PHOTOS } from '@/utils/postcards/postcardPhotos';
import festivals from 'virtual:country-festival-photos';
import { countryPagePath } from '@/utils/countries/countryPages';
import { FESTIVAL_PHOTOS } from '@/content/countries/festivalPhotos.generated';
import { ONE_SHOTS } from '@/utils/oneShots/oneShotItems';
import { HOME_HERO_PHOTOS, HOME_PAGE_PHOTOS, HOME_PLACES, HOME_ROW_PHOTOS, HOME_TITLE_PHOTOS } from '@/utils/home/destinations';
import {
  CREDITS_SEARCH_LIMIT,
  CREDIT_SECTIONS,
  CROPPED_WORDS,
  OTHER_PLACE,
  POSTCARD_WORDS,
  creditCount,
  creditCountWords,
  creditElementId,
  creditSections,
  filterCredits,
  limitCredits,
  nameFromSlug,
  placeTitle,
  withCovers,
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
    // Short enough for the contents at the top of the page, the pages named in its words instead
    // (the long list as its title until 25 Dec 2026)
    const pages = sectionOf(sections, 'pages');
    expect(pages.title).toBe('The other pages');
    expect(pages.where).toContain('About, FAQ, Pricing, bucket list, challenges, Vs mode, passport, daily landmark and country guides pages');
  });

  it('credits every landmark photo, every festival photo on the guides and every One Shot’s photo', () => {
    expect(entriesOf(sectionOf(sections, 'landmarks'))).toHaveLength(LANDMARK_COUNT);
    expect(LANDMARK_COUNT).toBeGreaterThan(1300);
    expect(entriesOf(sectionOf(sections, 'festivals'))).toHaveLength(festivals.length);
    expect(festivals.length).toBeGreaterThan(100);
    expect(entriesOf(sectionOf(sections, 'one-shots'))).toHaveLength(ONE_SHOTS.filter((item) => oneShotPhotos.ONE_SHOT_PHOTOS[item.key]).length);
    expect(creditCount(sections)).toBe(
      LANDMARK_COUNT + festivals.length + entriesOf(sectionOf(sections, 'one-shots')).length + HOME_PAGE_PHOTOS.length + entriesOf(sectionOf(sections, 'pages')).length,
    );
  });

  it('gives every photo its author, licence and the page it came from, as under the photo itself', () => {
    for (const section of sections) {
      for (const item of entriesOf(section)) {
        expect(item.author, item.id).toBeTruthy();
        expect(item.licence, item.id).toBeTruthy();
        // The user's own pictures are never listed (25 Dec 2026, the user's wish)
        expect(item.licence, item.id).not.toBe('All rights reserved');
        expect(item.author, item.id).not.toBe('My Planet View');
        expect(item.source, item.id).toMatch(/^https:\/\//);
        if (/^CC /.test(item.licence)) expect(item.licenceUrl, item.id).toMatch(/^https:\/\/creativecommons\.org\//);
      }
    }
    const eiffel = find(sections, 'landmark:eiffel-tower');
    expect(eiffel.source).toMatch(/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/);
    expect(eiffel.picture.webp).toMatch(/landmarkPhotos\/eiffel-tower-\d+\.webp$/);
    // Its own size, so the full-screen view draws it at most twice that
    const [width, height] = landmarkPhotos.LANDMARK_PHOTOS['eiffel-tower'];
    expect(eiffel.picture).toMatchObject({ width, height });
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

  it('gives each country its key for its own page’s address, and the landmarks and festivals pages by country', () => {
    const groups = sectionOf(sections, 'landmarks').groups;
    expect(groups.find((group) => group.id === 'landmarks-fr').key).toBe('france');
    expect(groups.find((group) => group.id === 'landmarks-kh').key).toBe('cambodia');
    expect(groups.at(-1).key).toBe(OTHER_PLACE.key);
    // Every key is its own, and names its country back
    for (const id of ['landmarks', 'festivals']) {
      const keys = sectionOf(sections, id).groups.map((group) => group.key);
      expect(new Set(keys).size).toBe(keys.length);
      for (const group of sectionOf(sections, id).groups) expect(placeTitle(group.key)).toBe(group.title);
    }
    expect(CREDIT_SECTIONS.filter((section) => section.byCountry).map((section) => section.id)).toEqual(['landmarks', 'festivals']);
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
    expect(item.link.to).toBe(countryPagePath(first.slug));
    expect(item.link.to).toMatch(/^\/travel\/[a-z-]+\/[a-z-]+$/);
    expect(item.link.label).toMatch(/ guide$/);
    expect(item.picture.webp).toContain(`festivalPhotos/${first.key}-`);
    expect(FESTIVAL_PHOTOS[first.key]).toBeTruthy();
  });

  it('lists Life’s One Shots by their three lists', () => {
    expect(sectionOf(sections, 'one-shots').groups.map((group) => group.title)).toEqual(['Wildlife', 'Nature’s wonders', 'Journeys and feats']);
    expect(find(sections, 'one-shot:giraffe').name).toBe('Giraffe');
  });

  // 24 Dec 2026: the three on the home page's top; the globe's picture of the Earth and its twenty
  // cards' photos before
  it('credits the home page’s travel photos, its top’s three, the title’s two and the row’s four, and no globe', () => {
    const home = entriesOf(sectionOf(sections, 'home'));
    expect(home.map((item) => item.id)).toEqual(HOME_PAGE_PHOTOS.map((id) => `home:${id}`));
    expect(HOME_HERO_PHOTOS).toEqual(['392', '604', '764']);
    // and the row of four further down (24 Dec 2026), none of them the top's
    expect(HOME_ROW_PHOTOS).toEqual(['152', '356', '036', '242']);
    // and the two beside the title on phones and tablets (25 Dec 2026), Bangkok at Chinese New Year
    // and the Iguaçu Falls (the user, the same day: "replace the two images you just added with
    // these two", for Giza and Mont-Saint-Michel, now on the home page no more, then "replace the
    // first image with this one", for Shark Bay)
    expect(HOME_TITLE_PHOTOS).toEqual(['bangkok', '076']);
    expect(HOME_PAGE_PHOTOS).toEqual(['392', '604', '764', 'bangkok', '076', '152', '356', '036', '242']);
    expect(new Set(HOME_PAGE_PHOTOS).size).toBe(9);
    expect(find(sections, 'home:bangkok')).toMatchObject({ name: 'Wat Mangkon Kamalawat, Thailand', author: 'K.Phothiwijit', licence: 'CC BY-SA 3.0' });
    expect(find(sections, 'home:bangkok').picture.src).toMatch(/bangkok\.jpg$/);
    expect(find(sections, 'home:shark-bay')).toBeUndefined();
    expect(find(sections, 'home:076')).toMatchObject({ name: 'Iguaçu Falls, Brazil', author: 'Mariordo (Mario Roberto Durán Ortiz)', licence: 'CC BY-SA 4.0' });
    expect(find(sections, 'home:818')).toBeUndefined();
    expect(find(sections, 'home:250')).toBeUndefined();
    expect(find(sections, 'home:globe')).toBeUndefined();
    const fuji = find(sections, 'home:392');
    expect(fuji).toMatchObject({ name: 'Mount Fuji, Japan', author: 'Suicasmo', licence: 'CC BY-SA 4.0' });
    // The photo beside the credit and full screen
    expect(fuji.picture.src).toMatch(/392\.jpg$/);
    expect(fuji.picture.full).toMatch(/392\.jpg$/);
    expect(HOME_PLACES.filter((place) => HOME_HERO_PHOTOS.includes(place.id))).toHaveLength(3);
  });

  it('credits the About, FAQ, Pricing, bucket list, challenges, Vs mode and passport pages’ photos, each cut to its shape', () => {
    const groups = sectionOf(sections, 'pages').groups;
    expect(groups.map((group) => [group.title, group.entries.length])).toEqual([
      // The hero's two, the three cards, the banner to the plans, and the three under "How it
      // works" (20 Dec 2026)
      ['About', 9],
      // The banners back to the map's pictures are the user's own: not listed (25 Dec 2026)
      ['Pricing', 6],
      ['Bucket list', 3],
      // The top's balloons and zipline (its two rally photos are the user's own), and the two
      // above "How challenges work" (21 Dec 2026)
      ['Challenges', 4],
      // The top's four, and a comparison's own page's four (21 Dec 2026, the user's wish: "make it
      // 4 images in both")
      ['Vs mode', 8],
      ['Passport', 3],
      // The daily landmark's top (21 Dec 2026, the user's wish): three either side of its words
      ['Daily landmark', 6],
      ['Country guides', 3],
    ]);
    expect(find(sections, 'daily:humayun-s-tomb')).toMatchObject({ place: 'At the top of the page', licence: 'CC0' });
    expect(find(sections, 'daily:humayun-s-tomb').picture.src).toContain('humayun-s-tomb-800.webp');
    // Angkor Wat in the Alhambra's place (21 Dec 2026, the user's wish), CC BY-SA, credited here alone
    expect(find(sections, 'daily:angkor-wat')).toMatchObject({ place: 'At the top of the page', author: 'Fuzheado', licence: 'CC BY-SA 2.0' });
    expect(find(sections, 'daily:angkor-wat').picture.src).toContain('angkor-wat-800.webp');
    expect(find(sections, 'daily:alhambra')).toBeFalsy();
    // The country guides' index (19 Dec 2026): the top's three prints
    // Giza in Big Ben's place (20 Dec 2026, the user's wish): the home page's globe card's photo, CC BY-SA
    expect(find(sections, 'countries:pyramids-of-giza')).toMatchObject({ place: 'At the top of the page', author: 'KennyOMG', licence: 'CC BY-SA 4.0' });
    expect(find(sections, 'countries:pyramids-of-giza').picture.src).toContain('giza-1200.webp');
    // Tokyo at night in Ayutthaya's place (20 Dec 2026, the user's wish): the user's Pixabay
    // download, whole, with its own credit
    expect(find(sections, 'countries:tokyo-taxi')).toMatchObject({
      name: 'A taxi in Tokyo at night',
      place: 'At the top of the page',
      author: 'jlb1988',
      licence: 'Pixabay Content License',
      licenceUrl: 'https://pixabay.com/service/license-summary/',
      source: 'https://pixabay.com/photos/tokyo-1849173/',
      note: null,
    });
    expect(find(sections, 'countries:tokyo-taxi').picture.src).toContain('tokyo-taxi-1200.webp');
    // Paharpur in Paraty's place (20 Dec 2026, the user's wish), CC BY-SA
    expect(find(sections, 'countries:paharpur-buddhist-vihara')).toMatchObject({ place: 'At the top of the page', author: 'Abdulmominbd', licence: 'CC BY-SA 4.0' });
    // The bucket list's top (20 Dec 2026, the user's wish: the user's Pixabay downloads), each with its own credit
    expect(find(sections, 'bucket:tiger-in-snow')).toMatchObject({
      name: 'A tiger in the snow',
      place: 'At the top of the page',
      author: 'pixel-mixer',
      licence: 'Pixabay Content License',
      source: 'https://pixabay.com/photos/tiger-1975790/',
    });
    // Machu Picchu in the dolphins' place (20 Dec 2026, the user's wish), CC BY-SA, credited here only
    expect(find(sections, 'bucket:machu-picchu')).toMatchObject({
      name: 'Machu Picchu',
      place: 'At the top of the page',
      author: 'Draceane',
      licence: 'CC BY-SA 4.0',
      licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      source: 'https://commons.wikimedia.org/wiki/File:Machu_Picchu,_2023_(012).jpg',
      note: null,
    });
    expect(find(sections, 'bucket:machu-picchu').picture.src).toContain('machu-picchu-1200.webp');
    expect(find(sections, 'bucket:dolphins')).toBeFalsy();
    expect(find(sections, 'bucket:tandem-skydive').picture.src).toContain('tandem-skydive-1200.webp');
    expect(find(sections, 'bucket:alhambra')).toBeFalsy();
    // The challenges pages' top (19 Dec 2026): the user's own Mongol Rally photos in the Great
    // Wall's and Uluru's places (20 Dec 2026), left off the list (25 Dec 2026)
    expect(find(sections, 'challenges:great-wall-of-china-badaling')).toBeFalsy();
    expect(find(sections, 'challenges:uluru-kata-tjuta-national-park')).toBeFalsy();
    expect(find(sections, 'challenges:mongol-rally-cars')).toBeFalsy();
    expect(find(sections, 'challenges:mongol-rally-statue')).toBeFalsy();
    // A fourth, the zipline (20 Dec 2026, the user's wish: "i need a 4th image in the row"), with its own
    expect(find(sections, 'challenges:jungle-zipline')).toMatchObject({
      name: 'A zipline over the jungle',
      author: 'jcarlospt',
      licence: 'Pexels License',
      licenceUrl: 'https://www.pexels.com/license/',
      source: 'https://www.pexels.com/photo/23696872/',
      note: null,
    });
    // The balloons over Cappadocia in the Okavango's place (20 Dec 2026, the user's pick), with their own credit
    expect(find(sections, 'challenges:cappadocia-balloons')).toMatchObject({
      name: 'Hot air balloons over Cappadocia',
      place: 'At the top of the challenges pages',
      author: 'seminpaek',
      licence: 'Pixabay Content License',
      source: 'https://pixabay.com/photos/hot-air-balloon-7217175/',
      note: null,
    });
    expect(find(sections, 'challenges:okavango-delta')).toBeFalsy();
    for (const item of groups.flatMap((group) => group.entries)) {
      // The pages' photos need no credit beside them, but Giza's and Paharpur's on the guides' index
      // and Machu Picchu on the bucket list (the user's picks), credited here, and the daily
      // landmark's four CC BY-SA prints (21 Dec 2026, the user's picks)
      const creditedHere = [
        'countries:pyramids-of-giza',
        'countries:paharpur-buddhist-vihara',
        'bucket:machu-picchu',
        'daily:sydney-opera-house',
        'daily:taj-mahal',
        'daily:angkor-wat',
        'daily:itsukushima-shrine',
      ];
      if (!creditedHere.includes(item.id)) {
        expect(['Public domain', 'CC0', 'Pixabay Content License', 'Pexels License', 'Unsplash License']).toContain(item.licence);
      }
      // Vs mode's four keep their whole frame (3:2 already), and so do About's top two and its
      // solo traveller, Tokyo and the bucket list's three
      expect(item.note).toBe(
        item.id.startsWith('vs:') ||
          // A comparison's own four (21 Dec 2026): CC0 whole, or Unsplash's cut to 3:2, which its
          // licence doesn't ask to say
          item.id.startsWith('vs-group:') ||
          // The challenges page's two above its questions (21 Dec 2026): CC0, nearly whole, nothing to say
          item.id.startsWith('challenges-band:') ||
          // About's couple, family and three prints under "How it works", some cut to 3:2, but
          // Pexels' licence doesn't ask to say so
          ['about:friends-sunset', 'about:mountain-river', 'about:solo', 'about:couple', 'about:family', 'about:train-backpack', 'about:beach-sunset', 'about:river-boat', 'countries:tokyo-taxi', 'bucket:tandem-skydive', 'bucket:tiger-in-snow', 'bucket:machu-picchu', 'challenges:cappadocia-balloons'].includes(item.id) ||
          // The zipline: cut to 3:2, but Pexels' licence doesn't ask to say so
          item.id === 'challenges:jungle-zipline'
          ? null
          : CROPPED_WORDS,
      );
      expect(item.place).toBeTruthy();
    }
    // The challenges page's two above its questions (21 Dec 2026): its own, the marathon CC0 from
    // Commons and the snowboarder Pixabay's (in the iceberg's place, the same day), with their own
    // credits
    expect(find(sections, 'challenges-band:brussels-marathon')).toMatchObject({ place: 'Above “How challenges work”', author: 'Martins Zemlickis', licence: 'CC0' });
    expect(find(sections, 'challenges-band:mountain-snowboarder')).toMatchObject({ place: 'Above “How challenges work”', author: 'mzarkova', licence: 'Pixabay Content License' });
    expect(find(sections, 'challenges-band:mountain-snowboarder').picture.src).toContain('mountain-snowboarder-1200.webp');
    expect(find(sections, 'challenges-band:iceberg-zodiac')).toBeFalsy();
    expect(find(sections, 'challenges-band:friends-ridge')).toBeFalsy();
    // Vs mode's top (19 Dec 2026), four prints since 21 Dec 2026 (the user's wish: "make it 4
    // images in both"), each file named for what it shows
    expect(find(sections, 'vs:friends-laughing-mountain-ridge')).toMatchObject({ place: 'At the top of the page', author: 'Matheus Ferrero', licence: 'CC0' });
    // The trophies in the medals' place (the same day), Unsplash's, with its licence's page
    expect(find(sections, 'vs:trophies-and-medals')).toMatchObject({
      place: 'At the top of the page',
      author: 'Mick Haupt',
      licence: 'Unsplash License',
      licenceUrl: 'https://unsplash.com/license',
      note: null,
    });
    expect(find(sections, 'vs:trophies-and-medals').picture.src).toContain('trophies-and-medals-1200.webp');
    expect(find(sections, 'vs:friends-jumping-at-sunset')).toMatchObject({ author: 'geralt', licence: 'Pixabay Content License' });
    expect(find(sections, 'vs:friends-dancing-in-the-street')).toMatchObject({ author: 'surprising_media', licence: 'Pixabay Content License' });
    expect(find(sections, 'vs:medals')).toBeFalsy();
    expect(find(sections, 'vs:friends-sunset')).toBeFalsy();
    // A comparison's own page's four (21 Dec 2026, the user: "you cant use these images we already
    // use them on pages")
    expect(find(sections, 'vs-group:hikers-climbing-mountain-peak')).toMatchObject({ place: 'At the top of a comparison’s page', author: 'Mathias Jensen', licence: 'CC0' });
    expect(find(sections, 'vs-group:friends-hiking-together')).toMatchObject({ place: 'At the top of a comparison’s page', author: 'Altitonantis', licence: 'CC0' });
    expect(find(sections, 'vs-group:friends-hiking-together').picture.src).toContain('friends-hiking-together-1200.webp');
    expect(find(sections, 'vs-group:friends-group-selfie')).toMatchObject({ author: 'Vitaly Gariev', licence: 'Unsplash License', note: null });
    expect(find(sections, 'vs-group:friends-dancing-lake-sunset')).toMatchObject({ author: 'Vitaly Gariev', licence: 'Unsplash License', note: null });
    // The passport page's top (19 Dec 2026)
    expect(find(sections, 'passport:eiffel-tower').place).toBe('At the top of the passport page');
    expect(find(sections, 'passport:nubian-monuments-abu-simbel').picture.src).toContain('abu-simbel-1200.webp');
    // About's top (20 Dec 2026, the user's wishes: the sunset and the mountain river in
    // Neuschwanstein's and Humayun's Tomb's places), each with its own credit
    expect(find(sections, 'about:friends-sunset')).toMatchObject({ name: 'Orange sunset celebration', place: 'At the top of the page', author: 'Levi Guzman', licence: 'CC0' });
    expect(find(sections, 'about:friends-sunset').picture.src).toContain('friends-sunset-1200.webp');
    expect(find(sections, 'about:mountain-river')).toMatchObject({
      name: 'Traveller above a mountain river',
      place: 'At the top of the page',
      author: 'SOFCOR',
      licence: 'Pixabay Content License',
      licenceUrl: 'https://pixabay.com/service/license-summary/',
      source: 'https://pixabay.com/photos/nature-outdoors-travel-exploration-2990060/',
    });
    expect(find(sections, 'about:mountain-river').picture.src).toContain('mountain-river-1200.webp');
    expect(find(sections, 'about:palaces-of-ludwig-ii-neuschwanstein')).toBeFalsy();
    expect(find(sections, 'about:humayun-s-tomb')).toBeFalsy();
    // The couple card's (20 Dec 2026, the user's wish, in Christopher Burns' "Tranquility" place)
    expect(find(sections, 'about:couple')).toMatchObject({
      name: 'A couple watching the sunset over Cappadocia',
      author: 'freestockpro',
      licence: 'Pexels License',
      licenceUrl: 'https://www.pexels.com/license/',
      source: 'https://www.pexels.com/photo/12932905/',
    });
    // The solo card's photo (20 Dec 2026, the user's wish, in the Yellowstone hiker's place)
    expect(find(sections, 'about:solo')).toMatchObject({
      name: 'A traveller photographing the Lower Manhattan skyline',
      place: '“Who it is for”',
      author: 'Sasha Zilov',
      licence: 'Pexels License',
      licenceUrl: 'https://www.pexels.com/license/',
      source: 'https://www.pexels.com/photo/40551537/',
    });
    expect(find(sections, 'about:solo').picture.src).toContain('traveller-solo-960.webp');
    // The family card's (20 Dec 2026, the user's wish, in the Valle Grande family's place)
    expect(find(sections, 'about:family')).toMatchObject({
      name: 'A family in a red jeep in the forest',
      author: 'sofamuzaqi',
      licence: 'Pexels License',
      licenceUrl: 'https://www.pexels.com/license/',
      source: 'https://www.pexels.com/photo/14444007/',
    });
    expect(find(sections, 'about:family').picture.src).toContain('traveller-family-960.webp');
    // The three prints under "How it works" (20 Dec 2026, the user's wish)
    for (const [key, author] of [['train-backpack', 'Ketut Subiyanto'], ['beach-sunset', 'asadphoto'], ['river-boat', 'helen1']]) {
      expect(find(sections, `about:${key}`)).toMatchObject({ place: 'Under “How it works”', author, licence: 'Pexels License', licenceUrl: 'https://www.pexels.com/license/' });
      expect(find(sections, `about:${key}`).picture.src).toContain(`band-${key}-1200.webp`);
    }
    // About's banner to the plans (19 Dec 2026; the airport since 20 Dec 2026, the user's wish)
    expect(find(sections, 'about:plans')).toMatchObject({
      place: 'The banner to the plans',
      author: 'JESHOOTS-com',
      licence: 'Pixabay Content License',
      licenceUrl: 'https://pixabay.com/service/license-summary/',
      source: 'https://pixabay.com/photos/airport-woman-flight-boarding-2373727/',
    });
    expect(find(sections, 'about:plans').picture.src).toContain('airport-departures-1600.webp');
    // The Pricing page's (19 Dec 2026): the top's two prints and the banner
    expect(find(sections, 'pricing-heroleft:fanjingshan')).toMatchObject({ place: 'The left print at the top of the page', licence: 'CC0' });
    expect(find(sections, 'pricing-heroright:trunk-bay').picture.src).toContain('hero-trunk-bay-1200.webp');
    expect(find(sections, 'pricing-banner:ha-long-bay').place).toBe('The banner at the foot of the page');
    // The three under the gifts (20 Dec 2026, the user's wish)
    expect(find(sections, 'pricing-bandmiddle:las-medulas')).toMatchObject({ place: 'The middle print under the gifts', licence: 'Public domain' });
    expect(find(sections, 'pricing-bandleft:old-town-of-regensburg').picture.src).toContain('band-regensburg-1200.webp');
    expect(find(sections, 'pricing-bandright:k-gari-fraser-island').place).toBe('The right print under the gifts');
    // The banners back to the map's pictures (the world map, the United States' map) are the
    // user's own: not listed (25 Dec 2026, the user's wish)
    expect(find(sections, 'banners:world-map')).toBeFalsy();
    expect(find(sections, 'banners:united-states-landmarks-map')).toBeFalsy();
    expect(find(sections, 'faq:papahanaumokuakea')).toBeFalsy();
    expect(find(sections, 'countries:nahanni-national-park')).toBeFalsy();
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

describe('the cards’ random photos', () => {
  const sections = build();

  it('puts one of its photos on each section and each of its groups, picked at random', () => {
    const first = withCovers(sections, () => 0);
    const last = withCovers(sections, () => 0.999999);
    const landmarks = sectionOf(first, 'landmarks');
    const france = landmarks.groups.find((group) => group.id === 'landmarks-fr');
    expect(france.cover.id).toBe('landmark:eiffel-tower');
    expect(landmarks.cover.id).toBe(entriesOf(landmarks)[0].id);
    expect(sectionOf(last, 'landmarks').cover.id).toBe(entriesOf(landmarks).at(-1).id);
    // The photos and their order are left as they were
    expect(creditCount(first)).toBe(creditCount(sections));
    expect(entriesOf(landmarks)).toEqual(entriesOf(sectionOf(sections, 'landmarks')));
  });

  it('picks only a photo there is a copy of to show, else none', () => {
    const section = {
      id: 'home',
      groups: [
        { id: 'a', entries: [{ id: 'globe', picture: null }] },
        { id: 'b', entries: [{ id: 'globe-2', picture: null }, { id: 'fuji', picture: { src: '/fuji.jpg' } }] },
      ],
    };
    const [covered] = withCovers([section], () => 0);
    expect(covered.cover.id).toBe('fuji');
    expect(covered.groups.map((group) => group.cover?.id ?? null)).toEqual([null, 'fuji']);
  });
});

describe('limitCredits', () => {
  const sections = build();

  it('keeps the first photos, in order, up to the limit', () => {
    const found = filterCredits(sections, 'a');
    expect(creditCount(found)).toBeGreaterThan(CREDITS_SEARCH_LIMIT);
    const shown = limitCredits(found);
    expect(creditCount(shown)).toBe(CREDITS_SEARCH_LIMIT);
    const ids = shown.flatMap((section) => entriesOf(section).map((item) => item.id));
    expect(ids).toEqual(found.flatMap((section) => entriesOf(section).map((item) => item.id)).slice(0, CREDITS_SEARCH_LIMIT));
    // No group or section left empty
    expect(shown.every((section) => section.groups.length && section.groups.every((group) => group.entries.length))).toBe(true);
  });

  it('keeps everything under the limit', () => {
    const found = filterCredits(sections, 'eiffel');
    expect(limitCredits(found)).toEqual(found);
  });
});

describe('the words and ids', () => {
  it('says how many photos show', () => {
    expect(creditCountWords(1753, 1753, '')).toBe('All 1,753 photos');
    expect(creditCountWords(3, 1753, 'eiffel')).toBe('3 of 1,753 photos');
    expect(creditCountWords(0, 1753, ' zzz ')).toBe('No photo matches “zzz”.');
  });

  it('names a country from its key, its slug in the country list', () => {
    expect(placeTitle('japan')).toBe('Japan');
    expect(placeTitle('cote-d-ivoire')).toBe("Côte d'Ivoire");
    expect(placeTitle('united-kingdom')).toBe('United Kingdom');
    expect(placeTitle(OTHER_PLACE.key)).toBe('Other landmarks');
    expect(placeTitle('narnia')).toBe('');
  });

  it('makes an element id from a credit’s id', () => {
    expect(creditElementId('landmark:angkor-wat')).toBe('credit-landmark-angkor-wat');
    expect(creditElementId('festival:fr-fête de la musique')).toBe('credit-festival-fr-f-te-de-la-musique');
  });
});
