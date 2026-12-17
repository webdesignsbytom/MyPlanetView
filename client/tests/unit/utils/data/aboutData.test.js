// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { ABOUT_NUMBERS, aboutCta, aboutFeatures, aboutGroups, aboutHero, aboutPrivacy, aboutSteps, aboutStory, aboutWhoRuns } from '@/utils/data/aboutData';
import { LANDMARKS } from '@/dev/mock/data/landmarks';
import { ONE_SHOTS } from '@/utils/oneShots/oneShotItems';
import { GROUP_TYPES } from '@/utils/map/saveMapSetup';
import { CUSTOM_CM_MAX, POSTER_SIZES } from '@/utils/poster/drawMapPoster';
import { CompanyName, OperatorName } from '@/utils/constants/constants';

// Every word the page shows, for the copy rules
const allWords = [
  ...Object.values(aboutHero),
  ...aboutStory.paragraphs,
  aboutFeatures.title,
  aboutFeatures.intro,
  ...aboutFeatures.items.flatMap((item) => [item.title, item.text]),
  aboutGroups.title,
  ...aboutGroups.items.flatMap((item) => [item.title, item.text]),
  ...aboutSteps.items.flatMap((item) => [item.title, item.text]),
  aboutPrivacy.title,
  aboutPrivacy.intro,
  ...aboutPrivacy.points,
  ...aboutWhoRuns.paragraphs,
  ...Object.values(aboutCta),
];

describe('the About page’s words', () => {
  // The SEO playbook's C8: the site's claims about itself match what it does
  it('counts the landmarks and World Heritage Sites the site has', () => {
    expect(LANDMARKS).toHaveLength(ABOUT_NUMBERS.landmarks);
    expect(LANDMARKS.filter((landmark) => landmark.isUnesco)).toHaveLength(ABOUT_NUMBERS.heritageSites);
    const passport = aboutFeatures.items.find((item) => item.id === 'passport');
    expect(passport.text).toContain('1,366 landmarks');
    expect(passport.text).toContain('all 1,273 UNESCO World Heritage Sites');
  });

  it('counts Life’s One Shots and the most people a family map takes', () => {
    expect(ONE_SHOTS).toHaveLength(ABOUT_NUMBERS.oneShots);
    expect(aboutFeatures.items.find((item) => item.id === 'collect').text).toContain(`Life’s One Shots: ${ONE_SHOTS.length} things`);
    const family = GROUP_TYPES.find((type) => type.value === 'FAMILY');
    expect(family.maxTravellers).toBe(ABOUT_NUMBERS.familyMax);
    expect(aboutGroups.items.find((item) => item.id === 'family').text).toContain(`Up to ${family.maxTravellers} people`);
  });

  it('gives the poster’s sizes as the poster maker has them', () => {
    expect(POSTER_SIZES[0].id).toBe('A4');
    expect(CUSTOM_CM_MAX).toBe(150);
    expect(aboutFeatures.items.find((item) => item.id === 'keepsakes').text).toContain('from A4 to your own size up to 150 cm a side');
  });

  it('gives each part, kind of map and step its own id, and names who runs the site', () => {
    for (const list of [aboutFeatures.items, aboutGroups.items, aboutSteps.items]) {
      const ids = list.map((item) => item.id);
      expect(new Set(ids).size).toBe(ids.length);
      for (const item of list) expect(item.title && item.text).toBeTruthy();
    }
    expect(aboutGroups.items.map((item) => item.id)).toEqual(['solo', 'couple', 'family']);
    expect(aboutStory.paragraphs[0]).toContain(CompanyName);
    expect(aboutWhoRuns.paragraphs[0]).toContain(OperatorName);
    // The studio's name only (17 Dec 2026, the user's wish: not where it is or what it is)
    expect(allWords.join(' ')).not.toMatch(/Tavistock|Devon|web studio/);
    expect(aboutCta.title).toBe('Start your map');
  });

  // 23 Nov 2026, the user's wish: say loudly that a shared map takes nothing to see
  it('says a share link needs no app and no account', () => {
    expect(aboutFeatures.items.find((item) => item.id === 'share').text).toContain('no app to download and no account to make');
    expect(aboutPrivacy.points.some((point) => point.includes('with no app and no account'))).toBe(true);
  });

  // The site is never called an app (docs/business/SELLING-POINTS.md, "What we never say"), and
  // a couple each have their own login (never a shared one, the user's decision)
  it('never calls the site an app, and gives a couple a login each', () => {
    for (const words of allWords) {
      for (const match of words.matchAll(/\bapps?\b/gi)) {
        expect(words.slice(Math.max(0, match.index - 3), match.index), words).toBe('no ');
      }
      expect(words, words).not.toMatch(/\b(first|only) (site|map|travel)/i);
    }
    expect(aboutGroups.items.find((item) => item.id === 'couple').text).toContain('your own login');
    expect(allWords.join(' ')).not.toMatch(/single login|shared login/i);
  });

  it('keeps to plain punctuation: no em or en dashes', () => {
    for (const words of allWords) expect(words, words).not.toMatch(/[–—]/);
  });
});
