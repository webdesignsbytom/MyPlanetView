// @vitest-environment node
// The home page draft's background pictures to try (utils/homeDraft/backgroundChoices.js; 27 Nov
// 2026, the user's wish), and the tool that makes them (images/src/tools/home-backgrounds.mjs)
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { BACKGROUND_CHOICES, FIRST_BACKGROUND, backgroundChoice, stepBackground } from '@/utils/homeDraft/backgroundChoices';
import { HERO_BACKGROUNDS } from '@/utils/homeDraft/heroBackgrounds';
import { LEAVE_OUT, pictureName } from '../../../../../images/src/tools/home-backgrounds.mjs';

const FOLDER = fileURLToPath(new URL('../../../../src/assets/homeDraft/backgrounds', import.meta.url));
const SRC = fileURLToPath(new URL('../../../../src/', import.meta.url));

describe('the background choices', () => {
  it('are every picture made, each with a picture and a thumbnail, the first to start with', () => {
    expect(BACKGROUND_CHOICES).toEqual(HERO_BACKGROUNDS);
    expect(HERO_BACKGROUNDS).toHaveLength(21);
    expect(FIRST_BACKGROUND).toBe('picture-01');
    expect(new Set(BACKGROUND_CHOICES.map((choice) => choice.id)).size).toBe(BACKGROUND_CHOICES.length);
    for (const choice of HERO_BACKGROUNDS) {
      expect(choice.picture).toMatch(/picture-\d\d\.webp$/);
      expect(choice.thumb).toMatch(/picture-\d\d-thumb\.webp$/);
      expect(choice.name.trim()).toBe(choice.name);
    }
  });

  it('list every file the tool wrote, and nothing else', () => {
    const files = readdirSync(FOLDER).sort();
    expect(files).toEqual(HERO_BACKGROUNDS.flatMap(({ id }) => [`${id}-thumb.webp`, `${id}.webp`]).sort());
  });

  it('step on and back, round from the end to the start', () => {
    const last = BACKGROUND_CHOICES.at(-1).id;
    expect(stepBackground(FIRST_BACKGROUND, 1)).toBe('picture-02');
    expect(stepBackground('picture-02', -1)).toBe(FIRST_BACKGROUND);
    expect(stepBackground(FIRST_BACKGROUND, -1)).toBe(last);
    expect(stepBackground(last, 1)).toBe(FIRST_BACKGROUND);
    // An id no longer in the list starts from the first
    expect(stepBackground('picture-99', 1)).toBe('picture-02');
    expect(stepBackground('original', 1)).toBe('picture-02');
  });

  it('find a choice by its id, else the first', () => {
    expect(backgroundChoice('picture-03').name).toBe('Blue horizons: Penang, Swiss rails, Thai sea');
    expect(backgroundChoice('gone').id).toBe(FIRST_BACKGROUND);
  });

  // 27 Nov 2026, the user's wish: "remove 1 but dont delete the image"
  it('leave out the design’s own explorer’s desk, whose picture stays under the hero', () => {
    expect(BACKGROUND_CHOICES.some((choice) => choice.id === 'original' || /explorer/.test(choice.thumb))).toBe(false);
    expect(existsSync(`${SRC}assets/homeDraft/explorer.webp`)).toBe(true);
    expect(readFileSync(`${SRC}styles/homeDraft.css`, 'utf8')).toContain("url('../assets/homeDraft/explorer.webp')");
  });
});

// 27 Nov 2026, the user's wishes: "delete 5, 15, 18, 24", then "delete 17", "delete 19" (from their
// folder too), then ten more "but keep the picture" (left in their folder)
it('leave out the sixteen pictures the user took off the list', () => {
  expect(LEAVE_OUT.size).toBe(16);
  const names = HERO_BACKGROUNDS.map((choice) => choice.name);
  for (const file of LEAVE_OUT) expect(names).not.toContain(pictureName(file));
  expect([...LEAVE_OUT].map(pictureName)).toContain('Travelers Above a Turquoise Fjord');
  expect([...LEAVE_OUT].map(pictureName)).toContain('Torn-paper journeys with a smiling traveler');
  expect([...LEAVE_OUT].map(pictureName)).toContain('Traveler’s collage: Morocco, dunes, and Norway');
  expect([...LEAVE_OUT].map(pictureName)).toContain('Travellers Board a Red Mountain Train');
});

describe('the tool’s names', () => {
  it('turn a file’s name back into the picture’s title', () => {
    expect(pictureName('Blue horizons_ Penang, Swiss rails, Thai sea-3.png')).toBe('Blue horizons: Penang, Swiss rails, Thai sea');
    expect(pictureName('Dusty blue travel collage with paper keepsakes.png')).toBe('Dusty blue travel collage with paper keepsakes');
    expect(pictureName('Traveler’s collage_ Morocco, dunes, and Norway-6.jpg')).toBe('Traveler’s collage: Morocco, dunes, and Norway');
  });
});
