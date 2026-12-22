// @vitest-environment node
import fs from 'node:fs';
import { describe, expect, it } from 'vitest';
import { publishedCountryContent } from '../../../../scripts/country-pages.mjs';
import { publishedMonthPages } from '../../../../scripts/month-pages.mjs';
import { countrySharePicture, monthSharePicture } from '@/utils/seo/sharePictures';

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
  ...publishedCountryContent().map((page) => ['countries', page.slug, countrySharePicture(page.slug)]),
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
    expect(countrySharePicture('france')).toBe('https://myplanetview.me/brand/countries/france.jpg');
    expect(monthSharePicture('may')).toBe('https://myplanetview.me/brand/months/may.jpg');
  });
});
