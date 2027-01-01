// @vitest-environment node
import fs from 'node:fs';
import { describe, expect, it } from 'vitest';
import { publishedCountryContent } from '../../../../scripts/country-pages.mjs';
import { publishedMonthPages } from '../../../../scripts/month-pages.mjs';
import {
  DEFAULT_SHARE_PICTURE,
  DEFAULT_SHARE_PICTURE_ALT,
  SHARE_PICTURE_SIZE,
  countrySharePicture,
  countrySharePictureAlt,
  monthSharePicture,
  monthSharePictureAlt,
  sharePictureSize,
} from '@/utils/seo/sharePictures';
import { hasPoster } from '@/utils/map/posterData';

// Audit 2 (22 Dec 2026), E2: every published guide and month page shares a picture of its own,
// made by images/src/tools/guide-share-pictures.mjs. A guide checked since it last ran fails here:
// run `node images/src/tools/guide-share-pictures.mjs` from the repo root.
const BRAND = new URL('../../../../public/brand/', import.meta.url);
const fileFor = (url) => new URL(url.replace('https://myplanetview.me/brand/', ''), BRAND);

// A JPEG's size, from its start-of-frame marker
function jpegSize(bytes) {
  if (bytes[0] !== 0xff || bytes[1] !== 0xd8) return null;
  for (let at = 2; at < bytes.length; ) {
    const marker = bytes[at + 1];
    const length = bytes.readUInt16BE(at + 2);
    if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) {
      return { height: bytes.readUInt16BE(at + 5), width: bytes.readUInt16BE(at + 7) };
    }
    at += 2 + length;
  }
  return null;
}

const pictures = [
  ...publishedCountryContent()
    .filter((page) => hasPoster(page.code))
    .map((page) => ['countries', page.slug, countrySharePicture(page.slug, true)]),
  ...publishedMonthPages().map((page) => ['months', page.slug, monthSharePicture(page.slug)]),
];

describe('the guides’ share pictures', () => {
  it('has one for every published guide and month page', () => {
    expect(pictures.length).toBeGreaterThan(0);
    const missing = pictures.filter(([, , url]) => !fs.existsSync(fileFor(url))).map(([folder, slug]) => `${folder}/${slug}`);
    expect(missing).toEqual([]);
  });

  it.each(pictures)('%s/%s is a 1200 × 630 JPEG, small enough to share', (folder, slug, url) => {
    const bytes = fs.readFileSync(fileFor(url));
    expect(jpegSize(bytes)).toEqual({ width: 1200, height: 630 });
    expect(bytes.length).toBeLessThan(400 * 1024);
  });

  it('keeps none for a page no longer published', () => {
    for (const folder of ['countries', 'months']) {
      const published = new Set(pictures.filter(([kind]) => kind === folder).map(([, slug]) => `${slug}.jpg`));
      const files = fs.readdirSync(new URL(`${folder}/`, BRAND));
      expect(files.filter((file) => !published.has(file))).toEqual([]);
    }
  });

  it('gives each page its address on the site', () => {
    expect(countrySharePicture('france', true)).toBe('https://myplanetview.me/brand/countries/france.jpg');
    expect(monthSharePicture('may')).toBe('https://myplanetview.me/brand/months/may.jpg');
  });

  // The SEO review of 26 Dec 2026, section 2.2: the size each is sent with, and what it shows
  it('sends the default picture with its true size too', () => {
    expect(jpegSize(fs.readFileSync(fileFor(DEFAULT_SHARE_PICTURE)))).toEqual(SHARE_PICTURE_SIZE);
    expect(SHARE_PICTURE_SIZE).toEqual({ width: 1200, height: 630 });
  });

  it('claims that size only for the pictures in brand/, never for another', () => {
    expect(sharePictureSize(countrySharePicture('france', true))).toBe(SHARE_PICTURE_SIZE);
    expect(sharePictureSize(monthSharePicture('may'))).toBe(SHARE_PICTURE_SIZE);
    expect(sharePictureSize('https://myplanetview.me/pages/404-preview.webp')).toBeNull();
    expect(sharePictureSize('https://myplanetview.me/brand/logo.png')).toBeNull();
    expect(sharePictureSize('https://img.example/brand/og.jpg')).toBeNull();
  });

  it('says what each page’s own picture shows', () => {
    expect(countrySharePictureAlt('Japan', true)).toBe('Travel poster of Japan');
    expect(monthSharePictureAlt('May')).toBe('Travel posters of three countries at their best in May');
  });

  // 29 Dec 2026, the user: the posters "are only allowed to come from" the adventure-posters folder,
  // and "never ever use the old incorrect images": a guide whose country has none yet shares the
  // default picture, never one made from an old poster
  it('gives a guide whose country has no poster the default picture, and makes none of its own', () => {
    const aruba = publishedCountryContent().find((page) => page.code === 'AW');
    expect(aruba).toBeTruthy();
    expect(hasPoster('AW')).toBe(false);
    expect(countrySharePicture(aruba.slug, hasPoster('AW'))).toBe(DEFAULT_SHARE_PICTURE);
    expect(countrySharePictureAlt('Aruba', hasPoster('AW'))).toBe(DEFAULT_SHARE_PICTURE_ALT);
    expect(fs.existsSync(new URL(`countries/${aruba.slug}.jpg`, BRAND))).toBe(false);
  });
});
